"""Prepare an isolated checkout of one historical comparison condition."""
import argparse
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def prepare(condition, dest):
    if dest.exists() or dest.resolve().is_relative_to(ROOT):
        raise ValueError("choose a new directory outside the source checkout")
    if subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT):
        raise ValueError("commit source inputs before freezing the experiment")
    subprocess.run(["git", "clone", "-q", "--no-hardlinks", "--single-branch", ROOT, dest], check=True)

    def git(*args):
        subprocess.run(["git", *args], cwd=dest, check=True)

    runtime = "plugins/engineering-harness"
    hook = dest / runtime / "hooks"
    if condition in "ABCE":
        git("restore", "--source=" + ("v0.15.0" if condition == "A" else "e63fae2"), "--", runtime)
    else:
        git("restore", "--source=6836e87", "--", runtime + "/skills", runtime + "/hooks")
        git("restore", "--source=e63fae2", "--", runtime + "/templates", runtime + "/references")
        if condition == "D":
            shutil.copyfile(dest / "evals/results/bootstrap/initial.md", hook / "bootstrap.md")
    fixtures = dest / "evals/fixtures"
    sample = (fixtures / "carry-field/AGENTS.md").read_text()
    bare = sample.split("For implementation,", 1)[0].rstrip() + "\n"
    for folder in ("carry-field", "carry-story", "relay-loom", "relay-quay"):
        (fixtures / folder / "AGENTS.md").write_text(sample if condition == "E" else bare)
    git("add", "--", runtime, "evals/fixtures")
    git("-c", "user.name=eval", "-c", "user.email=eval@invalid", "commit",
        "--allow-empty", "-qm", "Freeze comparison inputs")
    print("skill descriptions:", "show" if condition == "C" else "hide")
    print("verify session delivery:", condition in "DF")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("condition", choices=list("ABCDEF"))
    parser.add_argument("dest", type=Path)
    args = parser.parse_args()
    prepare(args.condition, args.dest)
