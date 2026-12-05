"""Plan-only social-video adapter router. No downloads, process launches or media access."""
import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "config/social-video-toolchain.json"

TASKS = ("reference", "edit", "broll", "data", "motion", "qa", "full")
TARGETS = ("plan", "resolve-native", "timeline-xml", "code-project", "mp4")
EDITORS = ("none", "resolve-free", "resolve-studio", "premiere")
ENGINES = ("none", "hyperframes", "remotion")
CONTRACTS = ("unresolved", "approved")
DATA_CLASSES = ("unknown", "sensitive", "non-sensitive")
SHA = re.compile(r"[0-9a-f]{40}")
ID = re.compile(r"[a-z0-9-]+")
REPO = re.compile(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+")


def load_registry():
    """Read only the repository-owned, pinned reference registry; fail closed."""
    registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
    if registry.get("schema_version") != 1 or registry.get("status") != "REFERENCE_CANDIDATES_ONLY":
        raise ValueError("unsupported or active registry")
    providers = {}
    for entry in registry["providers"]:
        ident, repo, revision = entry["id"], entry["repository"], entry["revision"]
        if (not ID.fullmatch(ident) or ident in providers or not REPO.fullmatch(repo)
                or not SHA.fullmatch(revision) or not SHA.fullmatch(entry["reviewed_readme_blob"])):
            raise ValueError("invalid registry identity, pin or duplicate")
        prefix = f"https://github.com/{repo}/blob/{revision}/"
        if entry["source"] != prefix + "README.md":
            raise ValueError("source is not pinned")
        if entry["license"] not in ("MIT", "Apache-2.0", "UNVERIFIED"):
            raise ValueError("unknown license status")
        if entry["license"] == "UNVERIFIED":
            if entry["license_blob"] is not None or entry["license_source"] is not None:
                raise ValueError("inconsistent license evidence")
        elif (not SHA.fullmatch(entry["license_blob"] or "")
              or entry["license_source"] != prefix + "LICENSE"):
            raise ValueError("license evidence is not pinned")
        if entry["installation"] != "NOT_INSTALLED" or entry["runtime_verification"] != "NOT_RUN":
            raise ValueError("registry cannot assert installation or runtime verification")
        if entry["kind"] not in ("reference", "adapter", "engine") or not entry["capabilities"] or not entry["limits"]:
            raise ValueError("incomplete provider metadata")
        providers[ident] = entry
    return providers


def plan_route(task, target, editor="none", engine="none",
               contract="unresolved", data_class="unknown"):
    """Return candidate-only planning decisions; never authorize execution."""
    for value, choices in ((task, TASKS), (target, TARGETS), (editor, EDITORS),
                           (engine, ENGINES), (contract, CONTRACTS), (data_class, DATA_CLASSES)):
        if value not in choices:
            raise ValueError(f"invalid route value: {value!r}")
    providers = load_registry()
    selected, blockers, checks = [], [], []

    def add(ident):
        if ident not in selected:
            selected.append(ident)

    def block(reason):
        if reason not in blockers:
            blockers.append(reason)

    if contract != "approved":
        block("G0_CONTRACT_UNRESOLVED")
    if data_class == "unknown":
        block("G1_DATA_CLASSIFICATION_REQUIRED")
    # No remote route, even when non-sensitive. An adapter cannot obtain authority here.
    if task in ("reference", "qa") and target != "plan":
        block("ANALYSIS_ONLY_TASK_REQUIRES_PLAN")
    if target == "resolve-native" and editor != "resolve-studio":
        block("RESOLVE_NATIVE_REQUIRES_STUDIO_API")
    if target == "timeline-xml" and editor == "none":
        block("TARGET_EDITOR_UNSPECIFIED")
    if target == "code-project" and engine == "none":
        block("CODE_ENGINE_UNSPECIFIED")
    if target == "mp4" and editor == "none" and engine == "none":
        block("RENDER_BACKEND_UNSPECIFIED")
    if target == "plan" and (editor != "none" or engine != "none"):
        block("PLAN_TARGET_MUST_NOT_SELECT_EXECUTION_BACKEND")

    # Editorial/reference roles. Declared source is not an installed adapter.
    if task in ("reference", "qa", "broll", "full"):
        add("video-editing")
    if task in ("edit", "full", "broll"):
        add("timeline-copilot")
        checks.extend(["source_to_timeline_map", "original_voice_and_semantic_review",
                       "protected_action_intervals"])
    if task in ("broll", "data", "motion", "full"):
        add("lottiefiles-motion")
        add("motion-production")
        add("iart-motion")
        checks.extend(["styleframe", "animatic", "native_playback", "mobile_readability"])
    if task in ("broll", "full"):
        add("talking-head-broll")
    if task in ("data", "full"):
        add("data-animation")
        checks.append("exact_source_values_no_interpolation")
    if task == "reference":
        add("hermes-profile")
        checks.extend(["reference_provenance", "observed_vs_inferred_style"])
    if task == "qa":
        checks.extend(["G3_A_B_C_D_E", "revision_bound_evidence", "native_playback", "mobile_readability"])

    if target != "plan":
        if target == "resolve-native" and editor == "resolve-studio":
            add("resolve-edit-kit")
            checks.append("native_resolve_project_and_api_probe")
        elif target == "timeline-xml" and editor != "none":
            add("timeline-copilot")
            checks.append("xml_import_roundtrip")
        elif target == "mp4":
            if editor == "resolve-studio":
                add("resolve-edit-kit")
                checks.append("native_resolve_project_and_api_probe")
            elif editor in ("resolve-free", "premiere"):
                add("timeline-copilot")
                checks.append("xml_import_roundtrip")
        # A native NLE target can use code overlays as intermediates only.
        if engine != "none":
            add(engine)
            if engine == "hyperframes":
                add("gsap-skills")
            checks.append("code_engine_local_probe")
            if providers[engine]["license"] == "UNVERIFIED":
                block("UPSTREAM_ENGINE_SKILL_LICENSE_UNVERIFIED")
            if target in ("resolve-native", "timeline-xml"):
                checks.append("overlay_is_intermediate_not_native_editable_graphics")
        if target == "code-project" and editor != "none":
            block("CODE_PROJECT_MUST_NOT_IMPLY_NLE_NATIVE_PROJECT")
        if task in ("data", "motion", "broll") and engine == "none":
            checks.append("choose_and_prove_graphics_implementation_in_target")
        checks.extend(["runtime_versions_and_license_review", "G2_minimum_proof",
                       "G3_A_B_C_D_E", "G5_user_review"])

    handoff = {
        "plan": "decision-list-and-review-only",
        "resolve-native": "resolve-native-project" if editor == "resolve-studio" else None,
        "timeline-xml": {"premiere": "FCP7-XML-cuts-only",
                         "resolve-free": "FCPXML-import-candidate",
                         "resolve-studio": "FCPXML-import-candidate"}.get(editor),
        "code-project": f"{engine}-editable-source" if engine != "none" and editor == "none" else None,
        "mp4": "MP4-plus-authoring-source" if editor != "none" or engine != "none" else None,
    }[target]
    if data_class != "non-sensitive":
        checks.extend(["private_workspace_only", "no_cloud_or_external_transfer"])
    checks.append("verify_source_and_asset_rights")
    # Even an approved input contract is not evidence the toolchain works.
    block("RUNTIME_AND_RIGHTS_NOT_VERIFIED")
    return {
        "status": "PLAN_ONLY",
        "stage": "RESEARCH",
        "execution_allowed": False,
        "remote_processing_allowed": False,
        "scope": "social-video",
        "handoff_candidate": handoff,
        "request": {"task": task, "target": target, "editor": editor,
                    "engine": engine, "contract": contract, "data_class": data_class},
        "candidates": [{k: providers[i][k] for k in
                        ("id", "kind", "revision", "source", "license", "license_source",
                         "limits", "installation", "runtime_verification")}
                       for i in selected],
        "blockers": blockers,
        "required_checks": list(dict.fromkeys(checks)),
        "next": "Review the contract and pinned candidates; authorize and verify the runtime separately.",
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task", choices=TASKS, required=True)
    parser.add_argument("--target", choices=TARGETS, required=True)
    parser.add_argument("--editor", choices=EDITORS, default="none")
    parser.add_argument("--engine", choices=ENGINES, default="none")
    parser.add_argument("--contract", choices=CONTRACTS, default="unresolved")
    parser.add_argument("--data-class", choices=DATA_CLASSES, default="unknown")
    args = parser.parse_args(argv)
    try:
        result = plan_route(**vars(args))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(2, f"Invalid route registry: {exc}\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
