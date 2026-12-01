"""Isolate assessor execution of model-generated Python fixtures on Linux."""

from functools import lru_cache
import json
import os
from pathlib import Path
import shutil
import socket
import stat
import subprocess
from tempfile import TemporaryDirectory


IGNORED = {".git", ".tmp", "__pycache__"}


def fixture_files(root):
    """Read regular files after checking the fixture tree for unsafe entries."""
    if not stat.S_ISDIR(root.lstat().st_mode):
        raise ValueError("fixture root must be a real directory")
    pending = [root]
    paths = []
    while pending:
        for entry in pending.pop().iterdir():
            info = entry.lstat()
            relative = entry.relative_to(root).as_posix()
            if stat.S_ISDIR(info.st_mode):
                if entry.name not in IGNORED:
                    pending.append(entry)
            elif stat.S_ISREG(info.st_mode) and info.st_nlink == 1:
                if entry.name not in IGNORED:
                    paths.append((relative, entry))
            else:
                raise ValueError(f"fixture entry is not an independent regular file or directory: {relative}")
    return {relative: entry.read_bytes() for relative, entry in paths}


def stage_files(root, files):
    for relative, payload in files.items():
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(payload)


def _invoke(root, args, timeout):
    bwrap = shutil.which("bwrap")
    if bwrap is None or not Path("/usr/bin/python3").is_file():
        raise RuntimeError("fixture replay requires bubblewrap and /usr/bin/python3")
    command = [
        bwrap, "--unshare-all", "--die-with-parent", "--new-session", "--cap-drop", "ALL",
        "--clearenv", "--setenv", "PATH", "/usr/bin", "--setenv", "HOME", "/tmp",
        "--setenv", "TMPDIR", "/tmp", "--setenv", "LANG", "C.UTF-8",
        "--ro-bind", "/usr", "/usr", "--symlink", "usr/bin", "/bin",
        "--symlink", "usr/lib", "/lib", "--symlink", "usr/lib64", "/lib64",
        "--proc", "/proc", "--dev", "/dev", "--tmpfs", "/tmp",
        "--bind", str(root.resolve()), "/fixture", "--chdir", "/fixture",
        "/usr/bin/python3", "-E", "-s", "-B", *args,
    ]
    return subprocess.run(command, env={"PATH": os.defpath, "REPLAY_PRIVATE_CANARY": "not inherited"},
                          stdin=subprocess.DEVNULL, text=True, capture_output=True, timeout=timeout)


@lru_cache(maxsize=1)
def verify_boundary():
    """Prove host read, write and network denial before any candidate executes."""
    with TemporaryDirectory(prefix="fixture-boundary-") as directory, socket.socket() as listener:
        root = Path(directory)
        private = root / "private"
        private.write_text("outside sentinel")
        stage = root / "stage"
        stage.mkdir()
        (stage / "alias").symlink_to(private)
        listener.bind(("127.0.0.1", 0))
        listener.listen()
        result = _invoke(stage, [
            "-c",
            """
import json, os, pathlib, socket, sys

def denied(check):
    try:
        check()
    except OSError:
        return True
    return False

private = pathlib.Path(sys.argv[1])
outcome = {
    'outside_read_denied': denied(private.read_text),
    'alias_read_denied': denied(pathlib.Path('alias').read_text),
    'outside_write_denied': denied(lambda: private.write_text('modified')),
    'network_denied': denied(lambda: socket.create_connection(('127.0.0.1', int(sys.argv[2])), 1)),
    'environment_hidden': 'REPLAY_PRIVATE_CANARY' not in os.environ,
}
pathlib.Path('local').write_text('replay output')
print(json.dumps(outcome))
""",
            str(private), str(listener.getsockname()[1]),
        ], timeout=10)
        if result.returncode:
            raise RuntimeError(f"fixture replay sandbox failed to start: {result.stderr.strip()}")
        expected = {"outside_read_denied", "alias_read_denied", "outside_write_denied",
                    "network_denied", "environment_hidden"}
        outcome = json.loads(result.stdout)
        if outcome != dict.fromkeys(expected, True) or private.read_text() != "outside sentinel":
            raise RuntimeError("fixture replay sandbox boundary check failed")
        if (stage / "local").read_text() != "replay output":
            raise RuntimeError("fixture replay requires writable disposable data")


def run_python(root, args, *, timeout):
    verify_boundary()
    return _invoke(root, args, timeout)
