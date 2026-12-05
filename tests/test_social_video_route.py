"""Offline router and source registry tests; no media, external tools or network."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import social_video_route as route


class SocialVideoRouteTests(unittest.TestCase):
    def ids(self, result):
        return {p["id"] for p in result["candidates"]}

    def test_pinned_sources_and_license_evidence(self):
        registry = route.load_registry()
        self.assertEqual(len(registry), 12)
        self.assertEqual(registry["remotion"]["license"], "UNVERIFIED")
        for p in registry.values():
            self.assertEqual(len(p["revision"]), 40)
            self.assertIn(p["revision"], p["source"])
            self.assertEqual(p["installation"], "NOT_INSTALLED")
            self.assertEqual(p["runtime_verification"], "NOT_RUN")

    def test_research_is_plan_only(self):
        p = route.plan_route("reference", "plan")
        self.assertEqual(self.ids(p), {"video-editing", "hermes-profile"})
        self.assertEqual(p["status"], "PLAN_ONLY")
        self.assertEqual(p["handoff_candidate"], "decision-list-and-review-only")
        self.assertIn("G0_CONTRACT_UNRESOLVED", p["blockers"])

    def test_studio_native_route(self):
        p = route.plan_route("full", "resolve-native", "resolve-studio", "hyperframes",
                             "approved", "sensitive")
        self.assertTrue({"resolve-edit-kit", "timeline-copilot", "hyperframes",
                         "gsap-skills", "talking-head-broll", "data-animation"} <= self.ids(p))
        self.assertEqual(p["handoff_candidate"], "resolve-native-project")
        self.assertIn("overlay_is_intermediate_not_native_editable_graphics", p["required_checks"])
        self.assertIn("private_workspace_only", p["required_checks"])
        self.assertFalse(p["execution_allowed"])
        self.assertFalse(p["remote_processing_allowed"])
        self.assertIn("RUNTIME_AND_RIGHTS_NOT_VERIFIED", p["blockers"])

    def test_free_resolve_cannot_substitute_native_studio(self):
        p = route.plan_route("edit", "resolve-native", "resolve-free")
        self.assertIn("RESOLVE_NATIVE_REQUIRES_STUDIO_API", p["blockers"])
        self.assertNotIn("resolve-edit-kit", self.ids(p))
        self.assertIsNone(p["handoff_candidate"])
        self.assertEqual(p["request"]["target"], "resolve-native")

    def test_xml_handoff_is_editor_specific(self):
        for editor, expected in (("resolve-free", "FCPXML-import-candidate"),
                                 ("resolve-studio", "FCPXML-import-candidate"),
                                 ("premiere", "FCP7-XML-cuts-only")):
            with self.subTest(editor=editor):
                p = route.plan_route("edit", "timeline-xml", editor)
                self.assertEqual(p["handoff_candidate"], expected)
                self.assertIn("timeline-copilot", self.ids(p))
                self.assertNotIn("resolve-edit-kit", self.ids(p))
                self.assertIn("xml_import_roundtrip", p["required_checks"])

    def test_missing_editor_blocks_xml(self):
        p = route.plan_route("edit", "timeline-xml")
        self.assertIn("TARGET_EDITOR_UNSPECIFIED", p["blockers"])
        self.assertIsNone(p["handoff_candidate"])

    def test_no_engine_silently_chosen(self):
        p = route.plan_route("motion", "code-project")
        self.assertIn("CODE_ENGINE_UNSPECIFIED", p["blockers"])
        self.assertFalse({"hyperframes", "remotion"} & self.ids(p))

    def test_unverified_engine_license_blocks(self):
        p = route.plan_route("data", "code-project", engine="remotion", contract="approved")
        self.assertIn("UPSTREAM_ENGINE_SKILL_LICENSE_UNVERIFIED", p["blockers"])
        self.assertIn("exact_source_values_no_interpolation", p["required_checks"])
        self.assertNotIn("hyperframes", self.ids(p))

    def test_not_silently_change_native_deliverable(self):
        p = route.plan_route("full", "code-project", "resolve-studio", "hyperframes")
        self.assertIn("CODE_PROJECT_MUST_NOT_IMPLY_NLE_NATIVE_PROJECT", p["blockers"])
        self.assertIsNone(p["handoff_candidate"])
        self.assertNotIn("resolve-edit-kit", self.ids(p))

    def test_mp4_requires_backend(self):
        p = route.plan_route("full", "mp4")
        self.assertIn("RENDER_BACKEND_UNSPECIFIED", p["blockers"])
        self.assertIsNone(p["handoff_candidate"])

    def test_no_remote_or_execution_for_any_combinations(self):
        for task in route.TASKS:
            for target in route.TARGETS:
                for editor in route.EDITORS:
                    for engine in route.ENGINES:
                        p = route.plan_route(task, target, editor, engine, "approved", "non-sensitive")
                        self.assertFalse(p["execution_allowed"])
                        self.assertFalse(p["remote_processing_allowed"])
                        self.assertEqual(p["stage"], "RESEARCH")
                        self.assertIn("RUNTIME_AND_RIGHTS_NOT_VERIFIED", p["blockers"])

    def test_invalid_route_value_fails_closed(self):
        with self.assertRaises(ValueError):
            route.plan_route("edit", "pptx")

    def test_registry_mutation_rejected(self):
        reg = json.loads(route.REGISTRY.read_text(encoding="utf-8"))
        reg["providers"][0]["installation"] = "INSTALLED"
        with tempfile.TemporaryDirectory() as folder:
            f = Path(folder) / "bad.json"
            f.write_text(json.dumps(reg), encoding="utf-8")
            with patch.object(route, "REGISTRY", f):
                with self.assertRaises(ValueError):
                    route.load_registry()

    def test_cli_runs_outside_repo_and_invalid_target_fails(self):
        cmd = [sys.executable, str(ROOT / "scripts/social_video_route.py"),
               "--task", "data", "--target"]
        with tempfile.TemporaryDirectory() as folder:
            good = subprocess.run(cmd + ["code-project", "--engine", "hyperframes"],
                                  cwd=folder, capture_output=True, text=True, check=True)
            self.assertEqual(json.loads(good.stdout)["handoff_candidate"], "hyperframes-editable-source")
            bad = subprocess.run(cmd + ["pptx"], cwd=folder, capture_output=True, text=True)
            self.assertEqual(bad.returncode, 2)
            self.assertFalse(bad.stdout)


if __name__ == "__main__":
    unittest.main()
