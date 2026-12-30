"""Build the compiled Windows app into ``compiled/PedsEyeGaze-<version>/``.

Usage (from the repo root, with the app venv active or via its python)::

    python tools/pyinstaller/build_exe.py            # build + zip
    python tools/pyinstaller/build_exe.py --no-zip

What it does, in order:

1. ``PyInstaller tools/pyinstaller/peds_eye_gaze.spec`` (one-folder,
   windowed) into ``build/pyinstaller/``.
2. Copies ``configs/`` next to the exe -- minus ``local_state.json`` (a
   per-machine file), ``__pycache__`` and any ``reference/`` folder (raw art
   and sound sources, e.g. ``assets/scenes/park/reference/``, 14 MB, never read
   by the app) -- because ``src/engine/config.py``
   resolves ``CONFIG_ROOT`` to ``<exe folder>/configs`` when frozen.
3. Writes ``BUILD_INFO.txt`` (version, git commit, dirty flag, build time,
   Python/PySide6/PyInstaller versions) so an exe is traceable to a commit.
4. Moves the folder to ``compiled/PedsEyeGaze-<version>/`` (replacing any
   previous build of the same version) and zips it as
   ``compiled/PedsEyeGaze-<version>-win64.zip``.

``compiled/`` and ``build/`` are gitignored: the exe is an artifact, the
tag is the record.

Demo builds of an unmerged branch (e.g. the Test List variations)::

    python tools/pyinstaller/build_exe.py --no-zip \\
        --source .claude/worktrees/testlist-b --label "Demo B Record cards"

``--source`` compiles another checkout/worktree (its ``src/`` and
``configs/``) with this spec and launcher; ``--label`` writes
``DEMO_LABEL.txt`` beside the exe (``launcher.py`` appends it to the window
title) and publishes to ``compiled/demo/PedsEyeGaze-<version>-<label>/``.
"""

from __future__ import annotations

import argparse
import os
import platform
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[1]
SPEC = HERE / "peds_eye_gaze.spec"
APP_NAME = "PedsEyeGaze"
BUILD_ROOT = REPO_ROOT / "build" / "pyinstaller"
COMPILED_ROOT = REPO_ROOT / "compiled"
DEMO_LABEL_FILE = "DEMO_LABEL.txt"  # read by launcher.py in a frozen build


def read_version(source_root: Path) -> str:
    init = source_root / "src" / "__init__.py"
    match = re.search(r"^__version__\s*=\s*[\"']([^\"']+)[\"']", init.read_text(encoding="utf-8"), re.M)
    if not match:
        raise SystemExit(f"no __version__ in {init}")
    return match.group(1)


def _git(source_root: Path, *args: str) -> str:
    try:
        return subprocess.run(
            ["git", *args], cwd=source_root, capture_output=True, text=True, check=True
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def run_pyinstaller(source_root: Path) -> Path:
    if BUILD_ROOT.exists():
        shutil.rmtree(BUILD_ROOT)
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--noconfirm", "--clean",
        "--distpath", str(BUILD_ROOT / "dist"),
        "--workpath", str(BUILD_ROOT / "work"),
        str(SPEC),
    ]
    print("+", " ".join(cmd), flush=True)
    # The spec compiles the src/ of PEDS_SOURCE_ROOT (default: this checkout).
    env = {**os.environ, "PEDS_SOURCE_ROOT": str(source_root)}
    subprocess.run(cmd, cwd=source_root, env=env, check=True)
    out = BUILD_ROOT / "dist" / APP_NAME
    if not (out / f"{APP_NAME}.exe").exists():
        raise SystemExit(f"PyInstaller produced no exe at {out}")
    return out


# What the exe's configs/ leaves out (matched by name at any depth).
CONFIG_IGNORE = shutil.ignore_patterns("local_state.json", "__pycache__", "*.pyc", "reference")


def copy_configs(app_dir: Path, source_root: Path) -> None:
    src = source_root / "configs"
    dst = app_dir / "configs"
    shutil.copytree(src, dst, ignore=CONFIG_IGNORE)
    print(f"+ copied {src} -> configs/", flush=True)


def write_build_info(app_dir: Path, source_root: Path, version: str, label: str | None) -> None:
    import PyInstaller
    import PySide6

    dirty = _git(source_root, "status", "--porcelain", "--untracked-files=no")
    lines = [
        f"app: {APP_NAME}",
        f"version: {version}",
        f"git_commit: {_git(source_root, 'rev-parse', 'HEAD')}",
        f"git_describe: {_git(source_root, 'describe', '--tags', '--always')}",
        f"git_dirty: {'yes' if dirty else 'no'}",
        f"git_branch: {_git(source_root, 'rev-parse', '--abbrev-ref', 'HEAD')}",
        f"demo_label: {label or '-'}",
        f"built_at: {datetime.now().astimezone().isoformat(timespec='seconds')}",
        f"python: {platform.python_version()}",
        f"pyside6: {PySide6.__version__}",
        f"pyinstaller: {PyInstaller.__version__}",
        f"platform: {platform.platform()}",
        "",
        "Run: PedsEyeGaze.exe (opens the dashboard). Command-line modes:",
        "  PedsEyeGaze.exe --task click_static --gui",
        "  PedsEyeGaze.exe --task click_static --replay <fixture.jsonl>",
        "Data: sessions/ next to the exe, one folder per subject (sessions/<subject>/runs/<task>/<date_time>/,",
        "  plus calibrations/, settings/, tests/, reports/); sessions/_system/ holds diagnostics and replays.",
        "  Do not point a v1.0.0 exe at a data folder made by this version (the layout changed).",
        "Logs: logs/. Config: configs/*.yaml.",
    ]
    (app_dir / "BUILD_INFO.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    if label:
        (app_dir / DEMO_LABEL_FILE).write_text(label + "\n", encoding="utf-8")
    print("+ BUILD_INFO.txt:", " | ".join(lines[1:7]), flush=True)


def publish(app_dir: Path, version: str, label: str | None, zip_it: bool) -> Path:
    out_root = COMPILED_ROOT / "demo" if label else COMPILED_ROOT
    name = f"{APP_NAME}-{version}"
    if label:
        name += "-" + re.sub(r"[^A-Za-z0-9]+", "-", label).strip("-")
    out_root.mkdir(parents=True, exist_ok=True)
    target = out_root / name
    if target.exists():
        shutil.rmtree(target)
    shutil.move(str(app_dir), str(target))
    print(f"+ published -> {target.relative_to(REPO_ROOT)}", flush=True)
    if zip_it:
        archive = shutil.make_archive(
            str(out_root / f"{name}-win64"), "zip",
            root_dir=out_root, base_dir=target.name,
        )
        print(f"+ zipped -> {Path(archive).relative_to(REPO_ROOT)}", flush=True)
    return target


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--no-zip", action="store_true", help="Skip the .zip archive.")
    parser.add_argument(
        "--source", type=Path, default=REPO_ROOT,
        help="Checkout/worktree whose src/ and configs/ to compile (default: this one).",
    )
    parser.add_argument(
        "--label", help="Demo label appended to the window title; publishes to compiled/demo/.",
    )
    args = parser.parse_args()
    source_root = args.source.resolve()
    version = read_version(source_root)
    app_dir = run_pyinstaller(source_root)
    copy_configs(app_dir, source_root)
    write_build_info(app_dir, source_root, version, args.label)
    target = publish(app_dir, version, args.label, zip_it=not args.no_zip)
    size_mb = sum(p.stat().st_size for p in target.rglob("*") if p.is_file()) / 1e6
    print(f"done: {target} ({size_mb:.0f} MB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
