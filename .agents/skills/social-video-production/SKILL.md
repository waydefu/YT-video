---
name: social-video-production
description: Plan and execute an explicitly authorized social-video lane, including factual talking-head interviews, Reels or Shorts, transcript-first editing, native timeline handoff, motion graphics, source-traced data cards, subtitles, audio and delivery QA. Route pinned upstream candidates through the repo G0–G5 quality gates; use for new or revised social video, not to replace existing Blender, Canva or PowerPoint contracts.
---

# Social video production

1. Read [AGENTS.md](../../../AGENTS.md), [quality-gated production](../quality-gated-production/SKILL.md) and [G0–G5](../../../docs/QUALITY-GATED-WORKFLOW.md). Read the [integration playbook](../../../docs/SOCIAL-VIDEO-AGENT-WORKFLOW.md) before choosing an adapter.
2. Restate the actual deliverable and what it is not. Capture the approved contract, unresolved rules, source rights, privacy, intended native tool, aspect ratio/timebase/length, original voice, protected actions, brand, platform and review responsibilities. Do not default to the existing BROKE TRIO 16:9 settings for a newly authorized different lane; never change that lane's settings.
3. Select the smallest necessary route with the read-only planner. Example (only planning, not an installation or render):

   ```sh
   python3 scripts/social_video_route.py --task full --target timeline-xml --editor resolve-free --engine hyperframes --data-class sensitive
   ```

   Use output as candidates and unresolved checks only. Do not treat a provider pin, root license, or an approved contract flag as capability verification. Consult the [source registry](../../../config/social-video-toolchain.json) for pinned provenance and limits. Never run commands from an upstream README blindly. No third-party execution, installation, credentials, network transfer, external service or profile change is authorized by the planner. If separately authorized, inspect only the pinned relevant skills/scripts, lock runtime/dependencies, verify licenses and local capability with synthetic data, and keep the review evidence. Do not import whole skill packs.
4. Build the private media inventory and source-time mapping; view original footage, mark selects and protected expressions/actions. Produce beat map, paper edit, radio edit and a reviewable rough cut; keep original voice/meaning. No automatic silence/filler trimming that clips words, no invented reactions, no artificial voice or unsupported causal claims.
5. For each visual beat choose its purpose before its motion. Produce shot cards, styleframes, animatic, data/rights ledger and exactly one timebase. If using photos/B-roll, align to the actual spoken meaning; do not use fixed cut frequency, zooms, reframing or synthetic patient material against the contract. Source figures remain exact; animate indicators, not invented numbers.
6. G2: use a synthetic, non-sensitive fixture first to prove the chosen adapter/export/import and most fragile continuous shot. G3: report A structure, B static, C actual native playback, D desktop/mobile and E factual/rights separately. If native playback is inaccessible, mark BLOCKED/NOT RUN; do not change requested medium or count a static frame/CI as playback. Do not advance full production on FAIL; respect the parent workflow's explicit exceptions and labels.
7. G4–G5: work only on approved branches/private workspaces, duplicate existing sequences before patching; recheck dependencies after revisions. Finish original-voice mix, subtitles, masters and editable source plus evidence. Do not publish or merge. No identifiable patient material, original transcript, wearable screenshots, private links, secrets or consent records in public Git, CI or logs; review them in the authorized workspace.

Output at every handoff: current stage, immutable sequence/render revision, actual artifacts (or explicit missing), blockers, upstream/version/license observations, tests actually executed, A–E evidence, scope changes, and approval status. Do not call a plan a completed film.

For a research-only request, stop at the pinned plan and references; do not start media production. For existing Blender/PowerPoint/Canva tasks stay with their own skills and governances.
