# Pediatric Eye-Gaze Assessment Tool

兒童眼控電腦操作能力評估工具

A Windows tool for assessing how well children operate a computer with their
eyes, designed to reduce the Compass floor effect for young beginners. It reads
a Gazepoint GP3 HD eye tracker, runs game-like tests with audiovisual feedback,
keeps a test list and report for each child, and exports structured data for
reliability/validity analysis.

## What it does

- **Compass-style workflow in one window:** Setup → Test List → Configure →
  Start / Practice → Run → Report. See
  [Run the dashboard](#run-the-dashboard-needs-the-gui-extra).
- **Five tests:**

  | Test | Task id | What the child does |
  |---|---|---|
  | Static Click | `click_static` | Selects one still target on an empty field |
  | Grid Click | `click_grid` | Selects the cell that lights up on a visible board |
  | Follow the Target | `follow_moving` | Follows a moving target; nothing is selected |
  | Scanning Search | `scanning` | Finds the cued shape among others (Pop-out or Match the sample) |
  | Choice-making | `choice_making` | Hears or reads a prompt and picks one of 8 buttons; the object in the park scene comes alive |

  A new child's Test List starts empty; tests are added with **Add New Test**.
- **Calibration drawn by the app** (or by Gazepoint Control): 5 or 9 points with
  a picture the child looks at, choice of speed, size, picture and background,
  then an accuracy view.
- **Runs with no eye tracker.** A test can be driven by the mouse, and a
  deterministic *replay mode* runs a task headless from a gaze fixture.
- **GUI-free core.** Inputs, dwell logic, the task state machine and data
  recording do not depend on Qt.

## Install

Requires **Python >= 3.11** (see `pyproject.toml`); developed and tested on
**3.12** (pinned in `.python-version`).

```bash
# core (headless pipeline + tests) — no Qt needed
pip install -e ".[dev]"

# full GUI (Windows target)
pip install -e ".[gui,dev]"
```

### With `uv` (recommended — matches the dev environment exactly)

```bash
# uv reads .python-version automatically, so this creates a 3.12 venv
uv venv

# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate

# core (headless pipeline + tests)
uv pip install -e ".[dev]"

# full GUI (Windows target)
uv pip install -e ".[gui,dev]"
```

If a specific machine doesn't have Python 3.12 installed, `uv venv --python 3.12`
will fetch and use it automatically without touching the system Python.

## Run the dashboard (needs the `gui` extra)

```bash
python -m src.main --dashboard
```

This is the main way to use the tool, and what the compiled exe opens. It is one
window with two tabs, **Setup** and **Tests**; the tracker connection and
calibration are reused across every test in the session.

The screenshots below were made with a simulated tracker and a made-up subject
(`P001`); no child's data is shown.

1. **Setup.** Enter the Subject ID, connect to the tracker (Gazepoint Control
   must be running) and calibrate once; **Continue to Tests** opens the Tests
   tab. The Display card warns when the screen is not 1920x1080 at 100 % scale,
   the standard for data collection. A head-position widget shows whether the
   child sits where the tracker can see both eyes.

   ![Setup page: subject, tracker connection](docs/screenshots/setup.png)

   **Do Calibration** shows a picture that glides from point to point, then a score
   for each point:

   | The child looks at the picture | Result per point |
   |---|---|
   | ![Calibration picture at one point](docs/screenshots/calibration.png) | ![Calibration scores, all points good](docs/screenshots/calibration-result.png) |

2. **Tests.** Each subject has their own Test List, saved on disk
   (`sessions/<subject folder>/tests/`), so it is still there after a restart and
   whenever the same Subject ID is typed again. **Add New Test** (a task, 1-10
   copies), **Configure Test**, **Run Test**, **View Report**, **Copy Test**
   (an unrun copy with a new random target order) and **Delete Test**. A test
   is *Not done*, *Done* with its date, or *Ended early*; once it has run it is
   locked.

   ![Test List with finished and unfinished tests](docs/screenshots/test-list.png)

3. **Configure.** A full page for the test's settings (task layout, target
   size, dwell, pacing, feedback). Settings are saved as named configurations
   (*Standard* is the task's own defaults, or any name you save, kept per
   subject and task). **Preview Test** plays a few trials and
   records nothing (a Gaze test uses the real gaze when the tracker is connected
   and calibrated, otherwise the mouse); **Save & Continue** returns to the list.

   ![Configuration page of a Grid Click test](docs/screenshots/configure.png)

4. **Start / Practice.** **Run Test** opens the Start page: the instructions to
   read aloud, the tracker state, and the reason if Start is disabled.
   **Practice** is a short throwaway round (up to 3 trials, nothing written,
   repeatable); **Start** runs and records the test.

   ![Start page: instructions, head position, Start and Practice](docs/screenshots/start.png)

5. **Run.** The canvas with the run bar's **Pause**, **Skip trial** and
   **Quit**. Quitting a recorded run asks first. The small ring is the gaze
   cursor; the green arc around a target fills while the child keeps looking.

   | Static Click | Grid Click |
   |---|---|
   | ![Static Click](docs/screenshots/run-static-click.png) | ![Grid Click](docs/screenshots/run-grid-click.png) |

   | Follow the Target | Scanning Search |
   |---|---|
   | ![Follow the Target](docs/screenshots/run-follow-the-target.png) | ![Scanning Search](docs/screenshots/run-scanning-search.png) |

   Choice-making, with the prompt as text:

   ![Choice-making in the park scene](docs/screenshots/run-choice-making.png)

6. **Test Complete.** **Save**, **Save and View Report**, or **Discard
   Results** (deletes the run). A run ended early offers **Save partial
   results** or **Discard results**.
7. **Report.** Summary and Detailed views (summary of results, target map with
   a symbol legend, fixation scanpath and heat map, eye metrics, trial-by-trial
   table whose selected trial shows the gaze path smoothed like the on-screen
   cursor). Times read in seconds. **Print Report** writes an A4 portrait PDF, by
   default into the subject's `reports/` folder as `<date>_<test name>.pdf`. The
   Test Name, Evaluator and Notes are edited here.

   | Summary | Details of one trial |
   |---|---|
   | ![Summary report with the target map](docs/screenshots/report-summary.png) | ![Detailed report with one trial's gaze path](docs/screenshots/report-detailed.png) |

**One folder per child.** Everything about one child sits in that child's folder
under `sessions/` (see `docs/DATA_SCHEMA.md` for the full tree):

```
sessions/
  _system/                 diagnostics logs and headless replays (no child in them)
  P001/                    named after the Subject ID
    subject.json  calibrations/  settings/  tests/  reports/
    runs/click_grid/2026-10-07_1432/     one folder per recorded run
```

A repeat of the same task by the same child is never overwritten (two runs in
the same minute get `_2`); a discarded run leaves no folder. The Tests tab's
**Open Subject Folder** button opens the child's folder in Explorer. The folder
is always named after the Subject ID and the files inside hold it too, so the
Setup page asks for a study code, not the child's name. Keep the program folder
near the drive root: a run whose longest path would pass 240 characters is
refused on the Start page.

Data folders recorded by v1.0.0 use an older layout. They are not read and not
migrated.

The Control Address field remembers the last host that connected
successfully on this machine (`configs/local_state.json`, gitignored — a
fresh machine defaults to `127.0.0.1`). `--task X --gui` does not use it: it
connects to `gazepoint.host` in `configs/default.yaml`, the original lab's PC.

## Test input and scoring

- **Pointer and Selection per test** (`docs/specs/SPEC-input-selection-and-follow.md`):
  the pointer is the child's **Gaze** or the **Mouse**; a target is selected by **Dwell** or
  by a **Switch**. The switch is a left mouse press on the canvas (the USB switch the lab uses
  sends exactly that) or Space / Enter, counted on button down and judged where the gaze is
  (a Click error off the target; a blink uses the last valid gaze within 150 ms; presses
  between trials are ignored; a press within the refractory period of the last counted one is
  debounced). With gaze and a switch the OS cursor is parked on the canvas and
  hidden. A Mouse test needs no tracker or calibration (Setup's Continue to Tests is allowed
  without them; gaze tests are held back on their own Start page). It writes `pointer_stream.csv`, and
  records gaze alongside when the tracker is connected and calibrated (`gaze_recorded` in
  `metadata.json` says which). `trials.csv` gains `clicks` and `click_errors`.
- **Follow the Target** (task id `follow_moving`): nothing is
  selected. Every trial lasts exactly the **Trial duration** (default 10 s, 3 to 30 s) and
  the child just keeps looking at the moving target; it glows while the pointer is on it.
  A trial is **followed** when the pointer was on the target at least 50 % of its valid time
  (`is_hit` in `trials.csv`; the hit sound plays only then, never a miss sound). Time on
  target, mean distance and valid time are counted live from the smoothed pointer
  (`trials.csv`: `valid_ms`, `on_target_ms`, `time_on_target_pct`, `mean_dist_px`). The
  report's `follow` block (`src/data/report_follow.py`) adds the smooth-pursuit gain and the
  catch-up saccades per second from the device-rate gaze; a Mouse run with no tracker has
  the first set only.
- **The per-test report follows the test's input** (page and PDF): a Switch test adds **Clicks**
  and **Click errors** columns to the Summary of Results and the trial table; Follow the Target
  has a Metric / Value summary and its own trial columns, and its selected-trial map draws the
  pointer path dark on the target and light off it; a test with no gaze recorded says "not
  recorded" in its eye cells. The Configuration table's Input row reads like "Gaze (GP3HD,
  150 Hz) · Switch" or "Mouse · Dwell 0.8 s".

## Run a single task without the dashboard (needs the `gui` extra)

For development and scripted launches. It does not use the Test List.

```bash
# with a paced replay (simulated tracker)
python -m src.main --task click_static --gui --replay tests/fixtures/gaze_replay_click_static.jsonl

# with a real GP3 HD (Gazepoint Control running at gazepoint.host in configs/default.yaml)
python -m src.main --task click_static --gui
```

A **task settings dialog** appears first, letting you adjust that task's
structural layout (grid size, target size, icon count, trial count, ...)
before it starts — "Start task" with nothing changed reproduces the task's
YAML defaults exactly. Pass `--skip-task-settings` to skip straight to the
task (useful for scripted/automated launches).

The run screen is the task canvas with one thin **run bar** under it: a status
line (trial number, tracker state) and **Pause** (Alt-P), **Skip trial** and
**Quit** (Alt-Q; Esc does the same, and asks first). There is no operator side
panel and nothing changes mid-task: every setting is fixed before the run
starts (the dialog above) and recorded in the session's `metadata.json`
(`settings`, see `docs/DATA_SCHEMA.md`).

## Run the headless replay demo (no hardware)

```bash
# regenerate a fixture (optional — one per task is committed already)
python tools/make_replay_fixture.py --task click_static     # -> tests/fixtures/gaze_replay_click_static.jsonl
python tools/make_replay_fixture.py --task click_grid        # -> tests/fixtures/gaze_replay_click_grid.jsonl
python tools/make_replay_fixture.py --task scanning           # -> tests/fixtures/gaze_replay_scanning.jsonl
python tools/make_replay_fixture.py --task follow_moving      # -> tests/fixtures/gaze_replay_follow_moving.jsonl

# run a whole task against the fixture and export its data (no calibration in a replay)
python -m src.main --task click_static --replay tests/fixtures/gaze_replay_click_static.jsonl

# → sessions/_system/replay/replay_click_static_REPLAY/{trials.csv, gaze_stream.csv, ...}
```

`click_static`, `click_grid`, `follow_moving` and `scanning` each have a fixture
(Choice-making has none, so a replay of it only times out). Use
that task's own fixture (`gaze_replay_<task>.jsonl`) so the simulated gaze
actually lines up with that task's target layout. They are generated
from the real task classes' own layout, not a hand-duplicated copy, so they
can never drift out of sync with `configs/tasks/*.yaml`.

**If a replay run shows only timeouts:** check that `input.mode` in
`configs/default.yaml` is `eye`. The switch modes need a press to select, which
a fixture never sends.

## Testing `--calibration-file` without a device

`--calibration-file PATH` skips a fresh calibration and reuses a previously
saved `calibration.json` (auto-written to `<run folder>/calibration.json`
whenever a real calibration actually runs).
There are two things to test here, and only one needs a stand-in for the
device:

**Reusing a file (no device or fake server needed at all)** — `--replay`
never opens a socket, so a hand-written calibration file works directly:

```bash
python -m src.main --task click_static --gui \
  --replay tests/fixtures/gaze_replay_click_static.jsonl \
  --subject DEMO01 \
  --calibration-file path/to/calibration.json
```

`calibration.json`'s `subject_id` must match `--subject` exactly, or the app
hard-errors before opening any window. A minimal valid file:

```json
{"subject_id": "DEMO01", "n_points": 5, "mean_error_px": 8.0, "valid": true, "calibrated_at": "2026-01-01T00:00:00+00:00"}
```

**Auto-save from a real calibration** only happens when a live socket
actually completes a calibration handshake — `--replay` can never trigger
it. `tools/fake_gazepoint_server.py` stands in for Gazepoint Control just
well enough to exercise this:

```bash
# terminal 1
python tools/fake_gazepoint_server.py

# terminal 2 — temporarily point gazepoint.host at 127.0.0.1 first (see the
# skip-worktree section below), then run WITHOUT --replay:
python -m src.main --task click_static --gui --subject DEMO01
# → sessions/DEMO01/runs/click_static/<date_time>/calibration.json should now exist

# reuse it on a later launch:
python -m src.main --task click_static --gui --subject DEMO01 \
  --calibration-file sessions/DEMO01/runs/click_static/<date_time>/calibration.json
```

Point `gazepoint.host` back at the real device's address when done. The fake
server also streams gaze that steps through fixed points on the screen, so it
can drive a whole dashboard session (enter `127.0.0.1` as the Control Address).
It is not a recorded gaze trace: no noise, blinks or smooth pursuit.

## Editing a config file locally without it showing up in `git status`

During experimentation you'll often want to hand-edit a tracked config file
(`configs/default.yaml`, a task file under `configs/tasks/`, a theme, ...) to
try different settings, without every tweak becoming a pending change to
commit or accidentally get pushed. Git's `skip-worktree` flag does this: the
file stays fully tracked (so a fresh clone still gets it with real content),
but local edits are hidden from `git status`/`git diff`/`git add -A` until
you explicitly turn tracking back on.

```bash
# Start freely editing a file locally — its future edits won't show up in git status
git update-index --skip-worktree configs/default.yaml

# Confirm which files currently have it set (look for a leading "S")
git ls-files -v | grep '^S'

# When you DO want a change in this file to actually ship, turn tracking back
# on first, otherwise `git add`/`git commit` will silently ignore your edits
git update-index --no-skip-worktree configs/default.yaml
```

Works the same way for any other tracked config (`configs/tasks/click_static.yaml`,
`configs/themes/forest.yaml`, etc.) — just substitute the path.

**Caveats:**
- This is a **local, per-clone git setting** — it is not committed or shared.
  Set it again on any other machine (e.g. the other laptop) where you want
  the same free-editing behavior.
- It's easy to forget it's on. If you make a config change you *do* want to
  ship and `git status` doesn't show it, check `git ls-files -v | grep '^S'`
  first — the file is probably still marked skip-worktree.

## Adjusting target speed and pacing

In the dashboard, use **Configure Test**: target speed, time between trials,
trial time limit, dwell time and target size are all there, and can be saved as
a named configuration for the child.

To change a task's own defaults (its *Standard* configuration), edit
`configs/tasks/<task>.yaml`:

| Key | Effect |
|---|---|
| `motion.speed_frac_per_s` | Follow the Target only: fraction of the screen width crossed per second; lower is slower |
| `inter_trial_interval_ms` | Pause between one target and the next |
| `timeout_ms` | Time limit of a trial; for Follow the Target, how long every trial lasts |

## Architecture

```
Presentation (PySide6)         src/ui/, src/app.py         [gui extra only]
        │
Task Engine ── Input Manager   src/tasks/, src/engine/, src/inputs/
        │
Data Recorder ── Storage       src/data/  → sessions/<subject>/runs/<task>/<date_time>/
```

Full detail in [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) and the data
contract in [`docs/DATA_SCHEMA.md`](docs/DATA_SCHEMA.md).

## Tests & lint

```bash
pytest
ruff check .
```

All tests run without a device (offscreen Qt); the `gui` extra is needed for the
UI tests. A few tests read settings of the PC they run on:

- In a fresh clone, 5 tests in `test_config_flow` / `test_task_config_page` fail:
  they expect the lab PC's local `dwell.smoothing.alpha` (0.22), while the
  committed `configs/default.yaml` has 0.35.
- `test_every_change_is_saved_per_pc_and_read_back_by_the_next_page` fails when
  this PC's saved calibration settings (`configs/local_state.json`) already hold
  a value the test picks, such as a Large target or a Black background.

## Building the Windows executable

A one-folder, windowed PyInstaller build (`tools/pyinstaller/`), published to
`compiled/PedsEyeGaze-<version>/` plus a `.zip` next to it:

```bash
uv pip install --python .venv/Scripts/python.exe "pyinstaller>=6.10"   # once
python tools/pyinstaller/build_exe.py                                   # ~2 min, ~140 MB
```

What you get: `PedsEyeGaze.exe` (double-click → the dashboard; the `--gui`
and `--replay` modes still work as command-line flags), `configs/` next to
the exe (therapist-editable, the frozen app reads it from there — not from
`_internal/`), `sessions/` and `logs/` created beside the exe on first run
(a windowed exe has no console, so stdout/stderr and Qt messages go to
`logs/app-<timestamp>.log`), and `BUILD_INFO.txt` with the version, git
commit and dirty flag. Set `viewing_distance_mm` / `screen_physical_*_mm`
in the shipped `configs/default.yaml` per clinic PC if degrees-of-visual-angle
matter.

`tools/pyinstaller/auto-py-to-exe.json` is the same configuration for
`auto-py-to-exe` (Settings → Configuration → Import, launched from the repo
root); it cannot run the post-build copy of `configs/`, so do that by hand.
`compiled/` and `build/` are gitignored; the release tag is the record of what
was built. The only tag so far, `v1.0.0`, is the version **before** the
Compass-style redesign.

## Analysis

`analysis/analyze_session.py` reads a session's `trials.csv`/`gaze_stream.csv`
and prints an RT summary + writes a gaze heatmap (see `docs/DATA_SCHEMA.md`).
Its reaction time is `reaction_time_ms`, onset to **selection**; the report's
Reaction Time is onset to the **first gaze entry**. See "Reaction time: two
definitions" in `docs/DATA_SCHEMA.md` before comparing them.

## Documentation

| Where | What |
|---|---|
| [`AGENTS.md`](AGENTS.md) | Start here if you are an AI agent or a new developer: map, data path, traps |
| [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) | Layers, frame loop, how to add a task or tracker |
| [`docs/DATA_SCHEMA.md`](docs/DATA_SCHEMA.md) | Every recorded file and field |
| [`docs/CLINICAL_DATA_REFERENCE.md`](docs/CLINICAL_DATA_REFERENCE.md) | What each measure means clinically |
| [`docs/hardware/DRIVER_SETUP.md`](docs/hardware/DRIVER_SETUP.md) | Installing the Gazepoint software |
| [`docs/gazepoints/`](docs/gazepoints/INDEX.md), [`docs/compass/`](docs/compass/INDEX.md) | Vendor manuals of the tracker and of Compass, as reference |
| [`docs/specs/`](docs/specs/INDEX.md), [`docs/wireframes/`](docs/wireframes/) | Design decisions and screen designs; the SPEC index says which are current |

## Status

`main` holds the Compass-style version, in use while the final look of the Test
List is being decided. Three alternative looks are kept, unmerged, on the
branches `testlist-a` (Ledger), `testlist-b` (Record cards) and `testlist-c`
(Signal); see
[`SPEC-test-list-visual-identity.md`](docs/specs/SPEC-test-list-visual-identity.md).
