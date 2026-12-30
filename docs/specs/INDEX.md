# SPEC index

Each SPEC records one piece of work at the time it was done: diagnosis, decisions,
implementation log. "Implemented" in a SPEC does not mean every part is still true.
This page says what still holds. Where a SPEC and the code disagree, the code is right.

**Current**: describes today's app. **Partly replaced**: read with the newer SPEC named.
**History**: explains why; the screens or rules it describes are gone or were never built.

## Current

| SPEC | About |
|---|---|
| [compass-task-flow](SPEC-compass-task-flow.md) | **The main one.** Test List, Configure, Preview / Practice, Run, Report. Its Follow & Click parts are replaced by input-selection-and-follow |
| [input-selection-and-follow](SPEC-input-selection-and-follow.md) | Pointer (Gaze / Mouse), Selection (Dwell / Switch), Follow the Target |
| [subject-data-layout](SPEC-subject-data-layout.md) | One folder per child |
| [app-drawn-calibration](SPEC-app-drawn-calibration.md) | Calibration drawn by the app; revision 4.9 is the latest |
| [calibration-result-timeout](SPEC-calibration-result-timeout.md) | Why a calibration result could be lost, and the fix |
| [gaze-stability-and-positioning](SPEC-gaze-stability-and-positioning.md) | Gaze signal, smoothing, head-position widget. The best smoothing default is still to be compared on the device |
| [gaze-cursor-redesign](SPEC-gaze-cursor-redesign.md) | Cursor look; frozen while the gaze is lost |
| [display-scaling-cursor-accuracy](SPEC-display-scaling-cursor-accuracy.md) | Cursor accuracy at 125 / 150 % scaling (§8 is the decision) |
| [display-standard-check](SPEC-display-standard-check.md) | Setup's 1920x1080 at 100 % check |
| [target-size-and-motion-paths](SPEC-target-size-and-motion-paths.md) | Small / Medium / Large in degrees; paths of the moving target |
| [target-visual-fixes](SPEC-target-visual-fixes.md), [grid-cell-gap](SPEC-grid-cell-gap.md) | Target drawing; gap between Grid Click cells |
| [scanning-search-cues](SPEC-scanning-search-cues.md) | Scanning Search: Match the sample, start dot |
| [scene-cause-effect-task](SPEC-scene-cause-effect-task.md) | Choice-making (the park scene) |
| [preview-gaze-pointer](SPEC-preview-gaze-pointer.md) | Preview uses the test's own pointer |
| [gazepoint-analysis-export-parity](SPEC-gazepoint-analysis-export-parity.md) | `all_gaze.csv`, `fixations.csv`, `eye_geometry.csv` |
| [design-system-phase1](SPEC-design-system-phase1.md), [phase2](SPEC-design-system-phase2.md), [phase4](SPEC-design-system-phase4.md) | Colours, type, components, report look |
| [audit-fixes](SPEC-audit-fixes.md) | Nine defects found by an audit, and their fixes |
| [compiled-release](SPEC-compiled-release.md) | Windows executable (tag `v1.0.0` is from before the redesign) |

## Partly replaced

| SPEC | Still true | Replaced |
|---|---|---|
| [live-settings-panel](SPEC-live-settings-panel.md) | The settings themselves and their saving (§10) | The side panel used during a run: compass-task-flow |
| [ui-setup-task-selection](SPEC-ui-setup-task-selection.md) | The Setup page's origin, device information, frame rate | The Tasks tab and the old layout: compass-task-flow, design-system-phase2 |
| [result-logic](SPEC-result-logic.md) | Session metrics, calibration data | The Results tab: compass-task-flow |
| [scanning-task-design-port](SPEC-scanning-task-design-port.md) | How each task describes its scene to the canvas | Scanning Search details: scanning-search-cues |
| [gui-audit-2026-09-10](SPEC-gui-audit-2026-09-10.md) | Calibration completion rule, monitor / canvas geometry | The side panel; where calibrations are saved: subject-data-layout |

## On hold

| SPEC | State |
|---|---|
| [test-list-visual-identity](SPEC-test-list-visual-identity.md) | Three alternative looks of the Test List, on the branches `testlist-a`, `-b`, `-c`; not in `main` |

## History

| SPEC | Why it is here |
|---|---|
| [follow-moving-selection](SPEC-follow-moving-selection.md) | Follow & Click's selection window; removed, Follow the Target selects nothing (input-selection-and-follow) |
| [hud-hide-toggle](SPEC-hud-hide-toggle.md) | Hiding the side panel; the panel itself is gone |
| [design-system-phase3](SPEC-design-system-phase3.md) | Dropped, never merged |
| [diki-design-audit](SPEC-diki-design-audit.md) | Audit of another lab codebase that shaped the task designs |
| [grid3-calibration-parklife-feasibility](SPEC-grid3-calibration-parklife-feasibility.md) | Study behind app-drawn-calibration and Choice-making |
| [gp3hd-hardware-integration](SPEC-gp3hd-hardware-integration.md) | First validation with the real tracker |
| [2026-09-02](SPEC-2026-09-02.md) | First clinician feedback |
