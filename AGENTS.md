# Guide for AI agents (and new developers)

Read this first, then `README.md` (what the app does, with screenshots).

## What this is

A Windows desktop app (Python 3.11+, PySide6) that assesses how well children
operate a computer with their eyes, using a Gazepoint GP3 HD eye tracker. A
clinician runs it. The main entry point is the dashboard:
Setup → Test List → Configure → Start / Practice → Run → Report.

## Reading order

1. `README.md`: features, screens, commands.
2. `docs/ARCHITECTURE.md`: layers, frame loop, how to add a task or tracker.
3. `docs/DATA_SCHEMA.md`: every recorded file and column.
4. `docs/specs/INDEX.md`: which design document is current. **Do not treat an
   older SPEC as a description of today's app; the code and the three files
   above win.**

Vendor manuals (`docs/gazepoints/`, `docs/compass/`) and `docs/grid3/`,
`docs/calibration-video/`, `docs/design/` are background; open them only when
the task needs them.

## Where things are

| Path | Holds |
|---|---|
| `src/main.py` | Command line: `--dashboard`, `--task X --gui`, `--task X --replay file` |
| `src/app.py` | `AssessmentApp`: one run of one task (the per-frame `_tick`) |
| `src/inputs/` | Tracker client, gaze signal and smoothing, dwell, switch, mouse |
| `src/tasks/` | One class per task on top of `base_task.py` (trial state machine, hit test) |
| `src/engine/` | Config loading, calibration, task registry, per-subject store |
| `src/data/` | Recorder, `trials.csv` schema, report calculations |
| `src/ui/` | All screens; `dashboard_window.py` is the main window |
| `configs/` | Defaults (`default.yaml`), one YAML per task, themes, pictures and sounds |

## From the tracker to `trials.csv`

1. `inputs/gazepoint_client.py`: a reader thread parses each `<REC>` and keeps the latest sample.
2. `app.py` `_tick`: `EyeInput.poll` (`inputs/eye_input.py`) returns the smoothed pointer. In a
   Switch test `_tick` adds the press.
3. `tasks/base_task.py` `update`: the task's `hit_test`, then `DwellSelector.update`; when the dwell
   completes the trial is a hit.
4. `_finish_trial` → `data/recorder.py` `record_trial`; `trials.csv` is written when the run ends.

"On target" means: the pointer is valid **and** inside the target's radius plus
`dwell.jitter_tolerance_px` (40 px). Grid Click also requires the target's own cell.
A headless `--replay` run applies no smoothing.

## Traps

- **"Reaction time" has two meanings.** The report's *Reaction Time* is target onset
  to the first gaze entry, which is `time_to_first_fixation_ms` in `trials.csv`. The CSV's
  `reaction_time_ms` is onset to **selection**, which the report calls *Trial Time* for a selected
  target. `analysis/analyze_session.py` uses `reaction_time_ms`. Details: `docs/DATA_SCHEMA.md`,
  "Reaction time: two definitions".
- **Follow the Target selects nothing.** `is_hit` there means "followed" (on target for
  at least 50 % of the valid time).
- **Two coordinate systems.** Gaze `x`, `y` are normalized to the monitor; targets and
  `pointer_x`, `pointer_y` are normalized to the canvas.
- **The tracker address** in `configs/default.yaml` (`gazepoint.host`) is the original lab's PC.
  Change it for `--task X --gui`. The dashboard ignores it: type the address in Setup.
- **Recorded sessions are personal data.** `sessions/` is gitignored; never commit it.

## Run it without a tracker

```bash
uv venv && uv pip install -e ".[gui,dev]"      # or: pip install -e ".[gui,dev]"
python -m src.main --task click_static --replay tests/fixtures/gaze_replay_click_static.jsonl
python tools/fake_gazepoint_server.py           # terminal 1: a simulated tracker
python -m src.main --dashboard                  # terminal 2: connect to 127.0.0.1, port 4242
```

## Tests

```bash
pytest          # no device or display needed; one process takes well over 10 minutes
```

**Known failures in a fresh copy (not bugs, do not "fix" the app for them):** 5 tests
in `test_config_flow.py` / `test_task_config_page.py` expect the lab PC's smoothing alpha 0.22;
`configs/default.yaml` ships 0.35. See `README.md`, "Tests & lint", for one more that depends on
the PC. `ruff check .` also reports some existing findings.

## Conventions

- Code below `src/ui/` and `src/app.py` must work without Qt.
- Source comments cite the design decision they follow, e.g. `SPEC-audit-fixes.md H4`: look for `H4`
  in that file under `docs/specs/`.
- SPECs also cite commits, branches, `resources/`, and "memory" notes that are not part of a zip copy.
- New `trials.csv` / `metadata.json` fields are added, never renamed, and documented in
  `docs/DATA_SCHEMA.md`.
