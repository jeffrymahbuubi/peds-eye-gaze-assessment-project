# Architecture

## Layering

```
┌─────────────────────────────────────────────┐
│ Presentation (PySide6)  src/ui/, src/app.py  │  <- gui extra only
└───────────────┬───────────────┬──────────────┘
                │               │
        ┌───────┴──────┐  ┌─────┴──────────────┐
        │ Task Engine  │  │ Input Manager      │
        │ src/tasks/   │◄─┤ EyeInput / Switch  │
        │ src/engine/  │  │ src/inputs/        │
        └───────┬──────┘  └────────────────────┘
                │
        ┌───────┴──────────┐   ┌──────────────┐
        │ Data Recorder    │──►│ sessions/... │
        │ src/data/        │   │ CSV + JSON   │
        └──────────────────┘   └──────────────┘
```

## Key design rule: GUI-free core

Everything below the presentation layer works **without Qt** (the one exception,
`src/inputs/mouse_gaze.py`, reads the OS cursor through Qt when a Mouse test runs). This is what makes
the whole pipeline testable and lets most development happen with no eye
tracker. Concretely:

- `src/inputs/` — gaze parsing, replay, dwell logic, switch latch.
- `src/tasks/` — per-frame trial state machine, five tasks.
- `src/engine/` — config, feedback interface, calibration, task runner, and the
  per-subject store (test list, saved configurations, run folders).
- `src/data/` — schema (dataclasses), streaming recorder, exporter, report metrics.

The screens are in `src/ui/` and `src/app.py`. Their tests run on Qt's offscreen
platform, with no display or tracker. `src/ui/dashboard_window.py` is the main
window; it embeds the run view of `src/app.py` for each test.

## Time model

All timestamps are nanoseconds in the `time.time_ns()` domain. The headless
pipeline advances a **virtual clock** (frame × 1/fps) and asks
`ReplayGazeSource.sample_at(elapsed_s)` for the gaze active at that instant — no
wall clock, no threads → fully reproducible runs and tests.

The live GUI uses a `QTimer` at the tracker's own rate (150 Hz, or 60 on USB 2;
`app.target_fps` overrides it) and real `time.time_ns()`, while the
`GazepointClient` reads the socket on a background thread and hands the newest
sample to the main thread under a lock.

## Frame loop (both headless and GUI)

```
t_ns = clock()
pointer = eye.poll(t_ns)          # smoothed gaze position; a Switch test adds the press here (app.py)
recorder.record_gaze(sample)
result = task.update(t_ns, pointer)   # dwell/hit-test, trial state machine
canvas.set_frame(result...)       # GUI only
```

`BaseTask.update` owns the trial state machine
(`SHOW_TARGET → WAIT_INPUT → HIT/MISS/TIMEOUT → ITI → NEXT`) and, in eye mode,
feeds on-target hit-tests to a `DwellSelector`.

## Dwell selection

`DwellSelector` (`src/inputs/eye_input.py`) is a pure temporal accumulator:

- accumulate while on-target; trigger at `threshold_ms`;
- `refractory_ms` window blocks immediate re-trigger;
- `hold_grace_ms` tolerates brief drop-outs (child gaze is noisy);
- spatial jitter tolerance is applied by the task by widening the hitbox
  (`jitter_tolerance_px`).

## Extending

- **New task**: subclass `BaseTask`, implement `build_targets()` (and
  `target_position()` if it moves), register it in
  `engine/task_runner.py:TASK_REGISTRY`, add a `configs/tasks/<id>.yaml`,
  and its name in `engine/task_info.py`. Then the tables keyed by task id:
  - always: `_TEMPLATES` and `_SWITCH_STEPS` in `ui/task_instructions.py` (the Start page
    fails without the first), `TASK_SENTENCES` in `ui/report_format.py` (a missing one is silently blank),
    and `applies_to` / `excludes` in `ui/settings_registry.py`;
  - when it applies: `_SIZE_BLOCK_BY_TASK` in `engine/target_size.py` (size not under `target`),
    `TASKS_WITHOUT_SELECTION` / `TASKS_WITH_GLOW` in `engine/input_choice.py`, `scene_spec()` and the
    canvas drawing in `ui/canvas*.py`, the per-task branches in `data/report_config.py`,
    `data/report_cache.py` and `data/report_metrics.py`, new columns in `data/schema.py`, and a replay
    fixture in `tools/make_replay_fixture.py`.

  To find any other branch, search `src/` for an existing id such as `"scanning"`. Add tests, and update
  `README.md` and `DATA_SCHEMA.md`. The Add New Test dialog lists registered tasks by itself.
- **New input**: implement something with `latest() -> GazeSample | None` (gaze)
  or feed `SwitchInput.press()` (switch); no engine change needed.
- **New tracker**: `latest()` with coordinates normalized (0–1) is enough for `EyeInput`. The
  GUI also calls `connect`, `start_streaming`, `stop`, `is_connected`, `is_live`, `device_info`,
  `drain_raw` and `clear_raw`, and calibration speaks Gazepoint's own protocol; see
  `inputs/gazepoint_client.py`, and `inputs/no_tracker.py` for a minimal stand-in.
