"""Supply static engineering guidance without reading the workspace or session."""
import json
from pathlib import Path


def main():
    text = (Path(__file__).resolve().parent / "bootstrap.md").read_text(encoding="utf-8")
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "SessionStart", "additionalContext": text.strip()}}))


if __name__ == "__main__":
    main()
