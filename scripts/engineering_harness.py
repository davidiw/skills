#!/usr/bin/env python3
"""Stage native client packages and inspect delivery without running hooks."""
import argparse
from contextlib import nullcontext
import hashlib
import json
import os
import re
from pathlib import Path
import shutil
import stat
import tempfile
import tomllib

ROOT = Path(__file__).resolve().parents[1] / "plugins/engineering-harness"
NAME = "engineering-harness"
ROUTER = "using-engineering-harness"
ROUTER_HEADINGS = ("# Using the Skills Harness", "# Using Engineering Harness")
CATALOG = "davidiw-skills"
MANIFEST = json.loads((ROOT / ".codex-plugin/plugin.json").read_text())
TEXT = (ROOT / "hooks/bootstrap.md").read_text().strip()
FILES = {"codex": ".codex/AGENTS.md", "claude": ".claude/CLAUDE.md", "agy": ".gemini/AGENTS.md"}


def manifest(folder, doc):
    folder.mkdir(exist_ok=True)
    (folder / "plugin.json").write_text(json.dumps(doc, indent=2) + "\n")


def stage(client, dest):
    """One public skill. Keep relative links between internal methods intact."""
    dest = dest.resolve()
    if dest.is_relative_to(ROOT):
        raise ValueError("choose an output outside the installed runtime")
    dest.mkdir(parents=True, exist_ok=False)
    plugin = dest
    meta = {key: MANIFEST[key] for key in ("name", "description", "version")}
    if client == "claude":
        marketplace = dest / ".claude-plugin"
        marketplace.mkdir()
        plugin = dest / NAME
        plugin.mkdir()
        index = {"name": CATALOG, "description": MANIFEST["description"], "owner": {"name": MANIFEST["author"]["name"]},
                 "plugins": [{"source": "./" + NAME, **meta}]}
        (marketplace / "marketplace.json").write_text(json.dumps(index, indent=2) + "\n")
        manifest(plugin / ".claude-plugin", {**meta, "author": MANIFEST["author"]})
        (plugin / ".claude-plugin/icon.svg").write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
            '<rect width="64" height="64" rx="14" fill="#123247"/>'
            '<path d="M17 14v36m30-36v36M17 32h30" stroke="#70efbf" stroke-width="8"/>'
            '</svg>\n')
        (plugin / "README.md").write_text(
            "# Skills Harness\n\nUse this plugin for fiction, dialogue, 3D assets, "
            "product design and engineering. It requires Python 3 on PATH. The session "
            "hook introduces the workflow before your first message. You can ask to skip "
            "recaps. The public skill selects detailed methods on demand. No project "
            "instructions are required.\n\nAfter registering the marketplace, run\n\n"
            "`claude plugin install engineering-harness@davidiw-skills`\n")
        shutil.copytree(ROOT / "hooks", plugin / "hooks", ignore=shutil.ignore_patterns("__pycache__"))
    else:
        manifest(plugin, {**meta, "displayName": MANIFEST["interface"]["displayName"]})
        (plugin / "rules").mkdir()
        (plugin / "rules/AGENTS.md").write_text(TEXT + "\n")
    shutil.copyfile(ROOT / "LICENSE", plugin / "LICENSE")
    for folder in ("references", "scripts", "skills", "templates", ".codex-plugin"):
        shutil.copytree(ROOT / folder, plugin / "resources" / folder,
                        ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    public = plugin / "skills" / ROUTER
    public.mkdir(parents=True)
    body = (ROOT / "skills" / ROUTER / "SKILL.md").read_text()
    def relocate(match):
        target = (ROOT / "skills" / ROUTER / match[1]).resolve().relative_to(ROOT)
        if not (plugin / "resources" / target).is_file():
            raise ValueError(f"missing router dependency {target}")
        return "](../../resources/" + target.as_posix()
    body = re.sub(r"\]\((\.\./[^)#]+)", relocate, body)
    (public / "SKILL.md").write_text(body)
    return plugin


def delivery(path, expected=TEXT):
    """Count exact standalone developer messages preceding each turn's first action."""
    with path.open(encoding="utf-8") as stream:
        return _count_messages(stream, expected)


def _count_messages(stream, expected):
    counts = []
    active = False
    current = 0
    for line in stream:
        try:
            event = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError("incomplete or invalid rollout, unable to verify delivery") from exc
        item = event.get("payload", {})
        kind = item.get("type", "")
        if event.get("type") == "event_msg":
            if kind == "task_started":
                if active:
                    counts.append(None)
                active, current = True, 0
            elif kind in {"task_aborted", "task_complete"} and active:
                counts.append(None)
                active = False
        elif active and event.get("type") == "response_item":
            if item.get("role") == "developer" and kind == "message":
                content = item.get("content")
                if (expected and isinstance(content, list) and len(content) == 1
                        and isinstance(content[0], dict) and content[0].get("text") == expected):
                    current += 1
            elif (item.get("role") == "assistant" or kind.endswith("_call")
                  or kind in {"local_shell", "tool_search", "web_search"}):
                counts.append(current)
                active = False
    if active:
        counts.append(None)
    return counts


def claude_receipts(path, expected):
    """A successful command proves emission only. Stop at the first response."""
    count = 0
    with path.open("rb") as stream:
        for line in stream:
            try:
                event = json.loads(line.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError):
                return None
            if not isinstance(event, dict):
                return None
            if event.get("type") in {"assistant", "result"}:
                return count
            if (event.get("type") != "system" or event.get("subtype") != "hook_response"
                    or event.get("hook_event") != "SessionStart" or event.get("exit_code") != 0
                    or event.get("outcome") != "success"):
                continue
            try:
                output = json.loads(event.get("stdout", ""))["hookSpecificOutput"]
                if output["hookEventName"] == "SessionStart" and output["additionalContext"] == expected:
                    count += 1
            except (ValueError, TypeError, KeyError):
                continue
    return None

def installed(client, home):
    if client == "codex":
        config = home / "config.toml"
        settings = tomllib.loads(config.read_text()) if config.is_file() else {}
        enabled = settings.get("plugins", {}).get(f"{NAME}@{CATALOG}", {}).get("enabled")
        return enabled, list(home.glob(f"plugins/cache/{CATALOG}/{NAME}/*"))
    if client == "claude":
        index = home / "plugins/installed_plugins.json"
        settings = home / "settings.json"
        key = f"{NAME}@{CATALOG}"
        entries = json.loads(index.read_text()).get("plugins", {}).get(key, []) if index.is_file() else []
        enabled = json.loads(settings.read_text()).get("enabledPlugins", {}).get(key) if settings.is_file() else None
        return enabled, [Path(e["installPath"]) for e in entries if e.get("scope") == "user" and e.get("installPath")]
    return None, []


def router_observations(path):
    """Report visible Codex tool returns, never a claim of policy compliance."""
    turns = []
    active = False
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            event = json.loads(line)
            item = event.get("payload", {})
            kind = item.get("type")
            if event.get("type") == "event_msg":
                if kind == "task_started":
                    turns.append(0)
                    active = True
                elif kind in {"task_complete", "task_aborted"}:
                    active = False
            elif (active and event.get("type") == "response_item"
                  and kind in {"function_call_output", "custom_tool_call_output"}):
                output = str(item.get("output", ""))
                if "name: " + ROUTER in output and any(h in output for h in ROUTER_HEADINGS):
                    turns[-1] += 1
    return turns


def native_turn(client, trace):
    """Summarize one native CLI invocation. Never infer task success from a result."""
    session = None
    valid = True
    result = None
    errors = 0
    pending = {}  # Outstanding tool ID or step index -> router request
    last_error = launched = read = False
    if client not in ("agy", "claude"):
        raise ValueError("expected agy or claude")
    agy = client == "agy"
    with trace.open("rb") as stream:
        for line in stream:
            try:
                event = json.loads(line.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError):
                valid = False
                break
            if not isinstance(event, dict):
                valid = False
                break
            kind = event.get("event" if agy else "type")
            if result is not None:
                valid = False
                break
            payload = event.get(kind) if agy and kind in ("step_update", "result") else event
            if not isinstance(payload, dict):
                valid = False
                break
            ident = payload.get("conversation_id" if agy else "session_id")
            if (agy and kind == "init") or (not agy and kind == "system" and event.get("subtype") == "init"):
                valid &= session is None and isinstance(ident, str) and bool(ident)
                session = ident
            elif kind == "result":
                valid &= bool(session) and session == ident
                result = payload
            elif kind in ("assistant", "user", "step_update") and (not session or session != ident):
                valid = False

            if agy and kind == "step_update" and payload.get("step_type") == "tool":
                index = payload.get("step_index")
                if index is not None and type(index) is not int:
                    valid = False
                    break
                if payload.get("state") not in ("DONE", "ERROR"):
                    if index is None:
                        valid = False
                        break
                    pending[index] = False
                    continue
                pending.pop(index, None)
                last_error = payload["state"] == "ERROR"
                errors += last_error
                if payload.get("tool_name") == "read_file" and not last_error:
                    tool = payload.get("tool_info") or {}
                    params = tool.get("parameters", {}) if isinstance(tool, dict) else None
                    if not isinstance(params, dict):
                        valid = False
                        break
                    read |= str(params.get("Path", "")).endswith(f"/{NAME}/skills/{ROUTER}/SKILL.md")
            elif not agy and kind in ("assistant", "user"):
                message = event.get("message")
                content = message.get("content") if isinstance(message, dict) else None
                if isinstance(content, str):
                    continue
                if not isinstance(content, list):
                    valid = False
                    break
                for block in content:
                    if not isinstance(block, dict):
                        valid = False
                        break
                    if kind == "assistant" and block.get("type") == "tool_use":
                        key = block.get("id")
                        args = block.get("input", {})
                        if not isinstance(key, str) or not key or key in pending or not isinstance(args, dict):
                            valid = False
                            break
                        pending[key] = (block.get("name") == "Skill"
                                        and args.get("skill") == f"{NAME}:{ROUTER}")
                    elif kind == "user" and block.get("type") == "tool_result":
                        last_error = bool(block.get("is_error"))
                        errors += last_error
                        key = block.get("tool_use_id")
                        if not isinstance(key, str) or key not in pending:
                            valid = False
                            break
                        if pending.pop(key):
                            launched |= not last_error
                    elif kind == "user" and launched and event.get("isSynthetic"):
                        lines = str(block.get("text", "")).splitlines()
                        read |= any(h in lines for h in ROUTER_HEADINGS)

    terminal = "incomplete"
    if valid and result:
        ok = (result.get("status") == "SUCCESS" if agy else
              result.get("subtype") == "success" and result.get("is_error") is False
              and result.get("terminal_reason") == "completed")
        answer = result.get("response" if agy else "result")
        if result.get("denied_actions" if agy else "permission_denials"):
            terminal = "denied"
        elif not ok:
            terminal = "failed"
        elif pending:
            terminal = "incomplete"
        elif last_error:
            terminal = "tool_error"
        elif isinstance(answer, str) and answer.strip():
            terminal = "answer_present"
    return session, {"terminal": terminal, "tool_errors": errors, "router_read_observed": read and valid}


def doctor(client, home, trace=None, package=None):
    enabled, roots = installed(client, home)
    if package:
        roots = [package]
    info = {"client": client, "enabled_in_user_config": enabled, "packages": len(roots),
            "delivery": "unverified", "source": "explicit path" if package else "user registry"}
    file = home / Path(FILES[client]).name
    guidance = file.read_text() if file.is_file() else ""
    info["global_text"] = TEXT in guidance
    managed = "<!-- engineering-harness:" in guidance
    info["possible_duplicate"] = (managed or info["global_text"]) and (bool(roots) or client == "agy")
    info["hook_trust"] = "not checked"
    info["package_state"] = ("ambiguous" if len(roots) > 1 else "located" if roots else
                             "unknown" if client == "agy" else "no user package")
    info["other_install_scopes"] = "not checked"
    if client == "codex":
        info["global_override"] = (home / "AGENTS.override.md").exists()
    if len(roots) == 1:
        root = roots[0]
        rel = {"codex": ".codex-plugin/plugin.json", "agy": "plugin.json",
               "claude": ".claude-plugin/plugin.json"}[client]
        if (root / rel).is_file():
            info["version"] = json.loads((root / rel).read_text()).get("version")
        info["router"] = (root / "skills" / ROUTER / "SKILL.md").is_file()
        if client != "agy":
            info["startup_files_present"] = all((root / "hooks" / name).is_file()
                                                for name in ("hooks.json", "start.py", "bootstrap.md"))
        with (nullcontext() if client == "codex" else tempfile.TemporaryDirectory()) as folder:
            source = ROOT if client == "codex" else stage(client, Path(folder) / "stage")
            def inventory(where):
                return {str(p.relative_to(where)): hashlib.sha256(p.read_bytes()).hexdigest()
                        for p in where.rglob("*") if p.is_file() and "__pycache__" not in p.parts}
            info["matches_checkout"] = inventory(root) == inventory(source)
    if trace:
        if client == "codex":
            observed = router_observations(trace)
            info["router_tool_returns_per_turn"] = observed
            info["first_router_observed_turn"] = next((i for i, n in enumerate(observed, 1) if n), None)
        else:
            _, observations = native_turn(client, trace)
            info.update(observations)
            if client == "agy":
                return info
        if len(roots) != 1 or not (roots[0] / "hooks/bootstrap.md").is_file():
            info["delivery"] = "no unique installed bootstrap to compare"
            return info
        expected = (roots[0] / "hooks/bootstrap.md").read_text().strip()
        if client == "claude":
            info["successful_pre_response_emissions"] = claude_receipts(trace, expected)
            return info
        counts = delivery(trace, expected)
        info["first_action_context_counts"] = counts
        info["delivery"] = ("native text observed at startup" if counts and counts[0] == 1
                            else "native text unverified or repeated at startup")
        info["later_turns_without_one_copy"] = [i for i, n in enumerate(counts[1:], 2) if n != 1]
        if counts and counts[0] == 0 and not (observed and observed[0]):
            info["startup_check"] = ("No startup text or router return observed on turn one. "
                                     "For engineering work check /hooks trust, then verify a fresh trace. "
                                     "See docs/startup.md for clients without native delivery.")
        info["trace_matches_current_install"] = "unverified"
    return info


def fallback(path, install):
    """Own only the unique, checksum-verified section, including its separator."""
    if path.is_symlink() or (path.exists() and (not path.is_file() or path.stat().st_nlink != 1)):
        raise ValueError("expected a regular personal instruction file")
    existed = path.exists()
    original = path.read_bytes() if existed else b""
    start = b"<!-- engineering-harness:begin "
    end = b"<!-- engineering-harness:end -->"
    pattern = (re.escape(start) + rb"([0-9a-f]{64}) (new|existing) -->\n"
               + rb"(.*?)" + b"\n" + re.escape(end) + b"\n")
    match = re.search(pattern, original, re.S)
    outside = original
    created = not existed
    if match:
        if hashlib.sha256(match[3]).hexdigest().encode() != match[1]:
            raise ValueError("managed instruction was edited")
        created = match[2] == b"new"
        # A newly created file owns no leading whitespace, including after
        # a user prepends text. An appended block owns exactly two newlines.
        offset = match.start() - (0 if created else 2)
        if offset < 0 or (not created and original[offset:match.start()] != b"\n\n"):
            raise ValueError("managed separator was edited")
        outside = original[:offset] + original[match.end():]
    if b"<!-- engineering-harness:" in outside:
        raise ValueError("ambiguous or incomplete managed block")
    if install and (ROUTER.encode() in outside or TEXT.encode() in outside):
        raise ValueError("reconcile existing custom guidance before installing")
    if not install and not match:
        return False
    text = TEXT.encode()
    marker = hashlib.sha256(text).hexdigest().encode()
    block = ((b"" if created else b"\n\n") + start + marker + (b" new" if created else b" existing")
             + b" -->\n" + text + b"\n" + end + b"\n")
    if not match:
        offset = len(outside)
    payload = outside[:offset] + (block if install else b"") + outside[offset:]
    if payload == original:
        return False
    path.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        temp = Path(f.name)
        f.write(payload)
    try:
        if existed:
            if path.is_symlink() or path.read_bytes() != original:
                raise ValueError("instruction file changed during update")
            if not payload and created:
                path.unlink()
                return True
            temp.chmod(stat.S_IMODE(path.stat().st_mode))
            temp.replace(path)
        else:
            os.link(temp, path)
    finally:
        temp.unlink(missing_ok=True)
    return True


def configure(client, path, operation, confirmed):
    if operation == "install":
        if client == "codex" and (path.parent / "AGENTS.override.md").exists():
            raise ValueError("a global override shadows this instruction file")
        enabled, packages = installed(client, path.parent)
        ambiguous = client != "codex" or len(packages) > 1
        native = enabled is not False and any((p / "hooks/hooks.json").exists() for p in packages)
        if (ambiguous or native) and not confirmed:
            raise ValueError("native guidance possible; verify no active hook or rule, "
                             "then use --confirmed-no-native to avoid duplication")
    return fallback(path, operation == "install")


def personal_file(client):
    path = Path.home() / FILES[client]
    key = {"codex": "CODEX_HOME", "claude": "CLAUDE_CONFIG_DIR"}.get(client)
    if key and key in os.environ:
        directory = Path(os.environ[key])
        if not directory.is_absolute():
            raise ValueError(f"{key} must be an absolute user configuration directory")
        return directory / path.name
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    build = sub.add_parser("stage")
    build.add_argument("client", choices=["claude", "agy"])
    build.add_argument("destination", type=Path)
    check = sub.add_parser("doctor")
    check.add_argument("client", choices=FILES)
    check.add_argument("--trace", type=Path)
    check.add_argument("--package", type=Path)
    change = sub.add_parser("fallback")
    change.add_argument("client", choices=FILES)
    change.add_argument("operation", choices=["install", "remove"])
    change.add_argument("--confirmed-no-native", action="store_true")
    args = parser.parse_args()
    client = args.client
    if args.action == "stage":
        print(stage(client, args.destination))
        return
    file = personal_file(client)
    if args.action == "doctor":
        info = doctor(client, file.parent, args.trace, args.package)
        print(json.dumps(info, indent=2))
    else:
        changed = configure(client, file, args.operation, args.confirmed_no_native)
        print("updated" if changed else "unchanged", file)


if __name__ == "__main__":
    main()
