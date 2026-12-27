"""Freeze a first-turn comparison checkout, without changing client trust."""
import argparse
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
RUNTIME = "plugins/engineering-harness"
PREVIOUS = "6836e87"
ARMS = ("release", "previous", "candidate", "short", "router-only", "hook-only")


def prepare(arm, dest):
    if arm not in ARMS or dest.exists() or dest.resolve().is_relative_to(ROOT):
        raise ValueError("choose a known arm and new directory outside the source checkout")
    if subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT):
        raise ValueError("commit source inputs before freezing the experiment")
    subprocess.run(["git", "clone", "-q", "--no-hardlinks", "--single-branch", ROOT, dest], check=True)

    def git(*args):
        subprocess.run(["git", *args], cwd=dest, check=True)

    if arm in {"release", "previous"}:
        git("restore", "--source=" + ("v0.15.0" if arm == "release" else PREVIOUS), "--", RUNTIME)
    elif arm == "router-only":
        git("restore", "--source=" + PREVIOUS, "--", RUNTIME + "/hooks")
    elif arm == "hook-only":
        git("restore", "--source=" + PREVIOUS, "--", RUNTIME + "/skills", RUNTIME + "/references")
    if arm in {"short", "router-only"}:
        shutil.copyfile(ROOT / "evals/results/first-turn/short.txt",
                        dest / RUNTIME / "skills/using-engineering-harness/SKILL.md")
    for path in (dest / "evals/fixtures").glob("carry-*/AGENTS.md"):
        path.write_text(path.read_text().split("For implementation,", 1)[0].rstrip() + "\n")
    git("add", "--", RUNTIME, "evals/fixtures")
    git("-c", "user.name=eval", "-c", "user.email=eval@invalid", "commit",
        "--allow-empty", "-qm", "Freeze first-turn comparison inputs")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("arm", choices=ARMS)
    parser.add_argument("dest", type=Path)
    args = parser.parse_args()
    prepare(args.arm, args.dest)
