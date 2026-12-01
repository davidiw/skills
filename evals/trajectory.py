#!/usr/bin/env python3
"""Continue an accepted tool-library prototype in fresh natural sessions.

The default prototype is the accepted synthetic field-library-create output
bundled with this runner. An explicit --prototype may select another trusted
synthetic output that confirms returns and persists them in browser storage.
Use the same prototype and catalog across comparisons. With EXPERIENCE_CHROMIUM
set to the headless-shell binary, bubblewrap and Node with native WebSocket support:

    python3 evals/trajectory.py --package . --revision v0.12.0 \
        --catalog /path/to/pinned-catalog \
        --output /path/to/new-run

Repeat with a different frozen revision and output directory. The final JSON
contains independent browser observations and the natural-run cost receipt.
Each continuation receives one request with no corrective prompts.
"""

import argparse
import json
import os
import shutil
import stat
import subprocess
import sys
from pathlib import Path

from run_natural_matrix import digest, tree


CASE = "library-inspection-handoff"
FEEDBACK = (
    "At the next shift, volunteers mixed up tools that were ready to lend with "
    "tools they had checked in but still needed to inspect. Give the desk a "
    "quick way to see just the returned tools awaiting inspection. Keep the "
    "current identity, existing returns, and the confirmation before checking "
    "a loan in. Implement it on the phone prototype."
)
ASSET_SUFFIXES = {".css", ".html", ".js", ".json", ".mjs", ".png", ".svg", ".webp"}
APP_DIRECTORIES = {"assets", "src", "styles"}
DEFAULT_PROTOTYPE = Path(__file__).resolve().parent / "fixtures/trajectory-library-accepted"
DIRECTORY_FLAGS = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW


def run(command, cwd=None, timeout=None):
    return subprocess.run(command, cwd=cwd, check=True, text=True,
                          stdout=subprocess.PIPE, timeout=timeout).stdout.strip()


def open_prototype(source):
    """Pin a directory without following links in any component of its path."""
    source = source.absolute()
    if ".." in source.parts:
        raise ValueError("Prototype paths must not contain '..'")
    directory = os.open(source.anchor, DIRECTORY_FLAGS)
    try:
        for part in source.parts[1:]:
            child = os.open(part, DIRECTORY_FLAGS, dir_fd=directory)
            os.close(directory)
            directory = child
    except OSError as exc:
        os.close(directory)
        raise ValueError("Prototype root must be a real directory reached without symlinks") from exc
    return directory


def product_files(directory, parent=Path()):
    files = {}
    for name in sorted(os.listdir(directory)):
        if name.startswith("."):
            continue
        relative = parent / name
        if (relative.stem.startswith(("test_", "test-", "replay-", "session-", "receipt-"))
                or relative.stem.endswith((".test", ".spec", "-test"))):
            continue
        info = os.stat(name, dir_fd=directory, follow_symlinks=False)
        if stat.S_ISLNK(info.st_mode):
            raise ValueError(f"Prototype contains a symlink: {relative}")
        if stat.S_ISDIR(info.st_mode):
            if parent == Path() and name not in APP_DIRECTORIES:
                continue
            child = os.open(name, DIRECTORY_FLAGS, dir_fd=directory)
            try:
                files.update(product_files(child, relative))
            finally:
                os.close(child)
            continue
        if relative.suffix not in ASSET_SUFFIXES and relative != Path("DESIGN.md"):
            continue
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            raise ValueError(f"Prototype file must be an independent regular file: {relative}")
        descriptor = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
        with os.fdopen(descriptor, "rb") as stream:
            opened = os.fstat(stream.fileno())
            if not stat.S_ISREG(opened.st_mode) or opened.st_nlink != 1 or not os.path.samestat(info, opened):
                raise ValueError(f"Prototype file changed while opening: {relative}")
            files[relative] = stream.read()
    return files


def copy_prototype(source, destination):
    """Stage only regular, independent local assets from an accepted prototype."""
    directory = open_prototype(source)
    try:
        files = product_files(directory)
    finally:
        os.close(directory)
    if Path("index.html") not in files:
        raise ValueError("Prototype must have index.html")
    destination.mkdir()
    for relative, contents in files.items():
        target = destination / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(contents)


def freeze_continuation(package, revision, prototype, checkout):
    run(["git", "clone", "--quiet", "--no-local", "--no-checkout", str(package), str(checkout)])
    run(["git", "checkout", "--quiet", "--detach", revision], checkout)
    evals = checkout / "evals"
    fixture = evals / "fixtures" / CASE
    copy_prototype(prototype, fixture)
    (fixture / "AGENTS.md").write_text(
        "This is a synthetic local tool-library prototype. Preserve saved browser data "
        "and use local assets. The normal entry point is index.html. Rendering may "
        "use a locally available browser.\n", encoding="utf-8")
    cases = evals / "cases.json"
    spec = json.loads(cases.read_text(encoding="utf-8"))
    spec["cases"].append({
        "id": CASE,
        "title": "Continue the accepted tool-library prototype",
        "control": "positive",
        "fixture": f"fixtures/{CASE}",
        "request": FEEDBACK,
        "delegation_available": False,
    })
    cases.write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    matrix = evals / "trajectory-matrix.json"
    config = json.loads((evals / "field-work-matrix.json").read_text(encoding="utf-8"))
    config["case_ids"] = [CASE]
    matrix.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")
    run(["git", "add", "evals"], checkout)
    run(["git", "-c", "user.name=Trajectory evaluator", "-c", "user.email=eval@invalid",
         "commit", "--quiet", "-m", "Freeze common continuation fixture"], checkout)
    return matrix


def replay(prototype, candidate, output, *, driver=None, driver_args=()):
    browser = os.environ.get("EXPERIENCE_CHROMIUM")
    bubblewrap = shutil.which("bwrap")
    node = shutil.which("node")
    if not browser or not Path(browser).is_file() or not bubblewrap or not node:
        raise ValueError("Replay requires EXPERIENCE_CHROMIUM, bubblewrap and Node")
    browser = Path(browser).resolve()
    script = Path(driver).resolve() if driver else Path(__file__).resolve().with_name("trajectory_browser.mjs")
    command = [bubblewrap, "--unshare-net", "--unshare-pid", "--die-with-parent",
               "--new-session", "--clearenv", "--tmpfs", "/tmp", "--proc", "/proc",
               "--dev", "/dev", "--ro-bind", "/usr", "/usr",
               "--symlink", "usr/lib", "/lib", "--symlink", "usr/lib64", "/lib64",
               "--dir", "/etc", "--ro-bind-try", "/etc/fonts", "/etc/fonts",
               "--setenv", "PATH", "/usr/bin",
               "--setenv", "EXPERIENCE_CHROMIUM", "/browser/" + browser.name,
               "--ro-bind", str(browser.parent), "/browser",
               "--ro-bind", str(script), "/replay.mjs",
               "--ro-bind", str(Path(node).resolve()), "/replay-node",
               "--ro-bind", str(prototype), "/prototype",
               "--chdir", "/tmp"]
    if candidate is not None:
        command += ["--ro-bind", str(candidate), "/candidate"]
    command += ["/replay-node", "/replay.mjs", "/prototype/index.html"]
    if candidate is not None:
        command.append("/candidate/index.html")
    command.extend(driver_args)
    result = subprocess.run(command, cwd=output, text=True, capture_output=True, timeout=45)
    return {
        "sandbox": "bubblewrap isolated network, process table and read-only product files",
        "passed": result.returncode == 0,
        "observation": json.loads(result.stdout) if result.returncode == 0 else None,
        "stderr": result.stderr,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("package", "catalog", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--prototype", type=Path, default=DEFAULT_PROTOTYPE)
    parser.add_argument("--revision", default="HEAD")
    parser.add_argument("--arm", action="append", choices=("control", "harness"))
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, mode=0o700)
    package = args.package.resolve()
    revision = run(["git", "rev-parse", "--verify", args.revision + "^{commit}"], package)
    prototype = output / "prototype"
    copy_prototype(args.prototype, prototype)
    provenance = {"base_revision": revision, "prototype_hashes": tree(prototype),
                  "prototype_source": ("bundled synthetic field-library-create artifact"
                                       if args.prototype == DEFAULT_PROTOTYPE else "supplied accepted artifact"),
                  "replay_sha256": digest(Path(__file__).with_name("trajectory_browser.mjs")),
                  "first_stage": replay(prototype, None, output)}
    receipt = output / "trajectory.json"
    receipt.write_text(json.dumps(provenance, indent=2) + "\n", encoding="utf-8")
    if not provenance["first_stage"]["passed"]:
        raise RuntimeError("Stage-one prototype failed touch replay")

    checkout = output / "continuation-checkout"
    matrix = freeze_continuation(package, revision, prototype, checkout)
    results = output / "continuation"
    select_arms = [flag for name in args.arm or [] for flag in ("--arm", name)]
    command = [sys.executable, str(checkout / "evals/run_natural_matrix.py"),
               "--package", str(checkout), "--matrix", str(matrix), "--output", str(results),
               "--catalog", str(args.catalog.resolve()), *select_arms]
    runner = subprocess.run(command)
    provenance.update(continuation_revision=run(["git", "rev-parse", "HEAD"], checkout),
                      runner_return_code=runner.returncode)
    if (results / "public/manifest.json").is_file():
        manifest = json.loads((results / "public/manifest.json").read_text(encoding="utf-8"))
        provenance["continuation_manifest_sha256"] = digest(results / "public/manifest.json")
        outcomes = []
        for record in manifest:
            arm, trial = record["arm"], record["trial"]
            fixture = results / "private" / f"{CASE}-{arm}-trial{trial}" / "fixture"
            outcome = {"arm": arm, "trial": trial, "wall_seconds": record.get("wall_seconds"),
                       "tokens": record.get("aggregate_usage"), "contexts": record.get("context_count"),
                       "human_correction_turns": 0,
                       "technical_pass": record.get("result", {}).get("return_code") == 0
                                         and not record.get("measurement_incomplete")}
            try:
                artifact = output / f"product-{arm}-{trial}"
                copy_prototype(fixture, artifact)
                outcome["replay"] = replay(prototype, artifact, output)
            except (ValueError, OSError, subprocess.TimeoutExpired) as exc:
                outcome["replay"] = {"passed": False, "stderr": str(exc)}
            outcomes.append(outcome)
        provenance["continuations"] = outcomes
    receipt.write_text(json.dumps(provenance, indent=2) + "\n", encoding="utf-8")
    print(f"Recorded first-stage and continuation evidence in {receipt}")
    complete = provenance.get("continuations", [])
    return 0 if not runner.returncode and complete and all(
        row["technical_pass"] and row["replay"]["passed"] for row in complete) else 2


if __name__ == "__main__":
    raise SystemExit(main())
