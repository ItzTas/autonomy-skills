#!/usr/bin/env python3
import argparse
import json
import os
import re
import sys
from pathlib import Path

ASK = re.compile(
    r"(want me to|should i|shall i|would you like me to|do you want me to|let me know if you'?d like"
    + r"|quer que eu|posso (seguir|come[cç]ar|commitar|fazer|registrar|escrever|rodar)|devo |prefere que eu"
    + r"|push (agora|now)|o push fica|keep (it )?local)",
    re.IGNORECASE,
)
ESCAPE = re.compile(r"^\s*(\*\*)?reason to ask:", re.IGNORECASE | re.MULTILINE)
TAIL_LINES = 8
REASON = (
    "Your reply ends by asking permission for a routine step (commit, push, writing a doc or plan, "
    "picking the clearly better technical option, starting the next step of an agreed plan). "
    "Do it now and report what you did. Stop and ask only for a product decision the spec "
    "doesn't settle, deleting data that can't be rebuilt, something that needs the user's hands "
    "(sudo, a real TTY, hardware), spending money, or a branch change. If this is one of those, "
    "rewrite the reply with a line starting 'Reason to ask:' that names which one."
)


def data_dir() -> Path:
    return Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude") / "autonomy"


def session_file(session_id: str) -> Path:
    return data_dir() / "sessions" / session_id


def read_state(path: Path) -> str | None:
    if not path.is_file():
        return None
    return path.read_text().strip()


def is_on(session_id: str) -> bool:
    state = read_state(session_file(session_id)) or read_state(data_dir() / "global") or "on"
    return state == "on"


def asks_permission(message: str) -> bool:
    tail = "\n".join(message.strip().splitlines()[-TAIL_LINES:])
    return bool(ASK.search(tail)) and not ESCAPE.search(message)


def stop() -> None:
    event = json.load(sys.stdin)
    if event.get("stop_hook_active") or not is_on(event.get("session_id", "")):
        return
    if asks_permission(event.get("last_assistant_message") or ""):
        print(json.dumps({"decision": "block", "reason": REASON}))


def session_end() -> None:
    event = json.load(sys.stdin)
    session_file(event.get("session_id", "")).unlink(missing_ok=True)


def set_state(state: str, session_id: str | None) -> None:
    path = session_file(session_id) if session_id else data_dir() / "global"
    path.parent.mkdir(parents=True, exist_ok=True)
    _ = path.write_text(state)
    if not session_id:
        for override in (data_dir() / "sessions").glob("*"):
            override.unlink()


def status(session_id: str) -> None:
    scope = "session override" if read_state(session_file(session_id)) else "global"
    print(f"autonomy is {'on' if is_on(session_id) else 'off'} in this session ({scope})")


def main() -> None:
    parser = argparse.ArgumentParser(prog="autonomy")
    commands = parser.add_subparsers(dest="command", required=True)
    _ = commands.add_parser("stop")
    _ = commands.add_parser("session-end")
    toggle = commands.add_parser("set")
    _ = toggle.add_argument("state", choices=["on", "off"])
    _ = toggle.add_argument("--session", required=True)
    _ = toggle.add_argument("--all", action="store_true")
    show = commands.add_parser("status")
    _ = show.add_argument("--session", required=True)
    args = parser.parse_args()

    if args.command == "set":
        set_state(args.state, None if args.all else args.session)
        status(args.session)
        return
    actions = {"stop": stop, "session-end": session_end, "status": lambda: status(args.session)}
    actions[args.command]()


main()
