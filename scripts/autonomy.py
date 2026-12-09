#!/usr/bin/env python3
import json
import os
import re
import sys
from pathlib import Path
from typing import cast

LEVELS = ("off", "lite", "full", "ultra")
DEFAULT_LEVEL = "off"
TAIL_LINES = 8
ESCAPE = re.compile(r"^\s*(\*\*)?reason to ask:", re.IGNORECASE | re.MULTILINE)
COMMAND = re.compile(r"^/(autonomy:)?autonomy\b(.*)$", re.IGNORECASE | re.DOTALL)

GIT_ASK = (
    r"posso commitar|want me to (commit|push)|should i (commit|push)|commit(ar)? agora"
    + r"|push (agora|now)|o push fica|keep (it )?local|push and create a pull request|keep the branch as-is"
)
ROUTINE_ASK = (
    r"want me to|should i|shall i|would you like me to|do you want me to|let me know if you'?d like"
    + r"|quer que eu|posso (seguir|come[cç]ar|fazer|registrar|escrever|rodar)|devo |prefere que eu"
)
HANDBACK = (
    r"\b(run|rode|roda|execute) (this|these|isto|isso|esses?|estes?)\b|you can run|voc[eê] (pode|precisa) rodar"
    + r"|your next action|sua pr[oó]xima a[cç][aã]o|[eé] com voc[eê]"
)
TRAILING_QUESTION = r"\?\s*\**\s*$"

LITE_RULES = (
    "Don't ask whether to commit or push. Commit when a unit of work is coherent, and push when it's "
    "done and the checks pass. Never force-push."
)
FULL_RULES = (
    "Don't ask before routine steps either: writing or updating docs, specs and plans that follow "
    "from what was decided, picking the clearly better technical option (say why in one line), or "
    "starting the next step of an agreed plan. Do it and report it. Stop and ask only for a product "
    "decision the spec doesn't settle, deleting data that can't be rebuilt, something that needs the "
    "user's hands (sudo, a real TTY, hardware), spending money, or a branch change, and put that "
    "question on a line starting with 'Reason to ask:'."
)
ULTRA_RULES = (
    "Don't hand work back: never ask the user to run a command or check something you can do "
    "yourself. Don't end a reply with any question unless it is one of the stop cases above, marked "
    "with 'Reason to ask:'. When several things need the user, finish everything else first and ask "
    "them together at the end."
)


def level_spec(level: str) -> tuple[str, list[str]]:
    specs = {
        "lite": (LITE_RULES, [GIT_ASK]),
        "full": (f"{LITE_RULES} {FULL_RULES}", [GIT_ASK, ROUTINE_ASK]),
        "ultra": (f"{LITE_RULES} {FULL_RULES} {ULTRA_RULES}", [GIT_ASK, ROUTINE_ASK, HANDBACK]),
    }
    return specs[level]


def data_dir() -> Path:
    return Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude") / "autonomy"


def session_file(session_id: str) -> Path:
    return data_dir() / "sessions" / session_id


def read_level(path: Path) -> str | None:
    if not path.is_file():
        return None
    level = path.read_text().strip()
    return level if level in LEVELS else None


def current_level(session_id: str) -> str:
    return read_level(session_file(session_id)) or read_level(data_dir() / "global") or DEFAULT_LEVEL


def write_level(level: str, session_id: str, everywhere: bool) -> None:
    path = data_dir() / "global" if everywhere else session_file(session_id)
    path.parent.mkdir(parents=True, exist_ok=True)
    _ = path.write_text(level)
    if everywhere:
        for override in (data_dir() / "sessions").glob("*"):
            override.unlink()


def rules_context(level: str) -> str:
    if level == "off":
        return "Autonomy is off: ask for confirmation as you normally would."
    rules, _ = level_spec(level)
    return f"Autonomy level {level}. {rules}"


def asks_permission(message: str, level: str) -> bool:
    if level == "off" or ESCAPE.search(message):
        return False
    _, patterns = level_spec(level)
    tail = "\n".join(message.strip().splitlines()[-TAIL_LINES:])
    if level == "ultra" and re.search(TRAILING_QUESTION, tail):
        return True
    return any(re.search(pattern, tail, re.IGNORECASE) for pattern in patterns)


def emit_context(event_name: str, text: str) -> None:
    print(json.dumps({"hookSpecificOutput": {"hookEventName": event_name, "additionalContext": text}}))


def apply_command(args: list[str], session_id: str) -> str:
    level = next((arg for arg in args if arg in LEVELS), None)
    everywhere = "all" in args
    if level:
        write_level(level, session_id, everywhere)
    scope = "every session" if everywhere else "this session"
    state = f"Autonomy set to {level} for {scope}." if level else f"Autonomy is {current_level(session_id)} in this session."
    return f"{state} Reply with exactly this line and nothing else: '{state}'"


def on_prompt(event: dict[str, object]) -> None:
    session_id = str(event.get("session_id", ""))
    match = COMMAND.match(str(event.get("prompt", "")).strip())
    if not match:
        return
    reply = apply_command(match.group(2).lower().split(), session_id)
    emit_context("UserPromptSubmit", f"{reply} {rules_context(current_level(session_id))}")


def on_session_start(event: dict[str, object]) -> None:
    level = current_level(str(event.get("session_id", "")))
    if level != "off":
        emit_context("SessionStart", rules_context(level))


def on_stop(event: dict[str, object]) -> None:
    if event.get("stop_hook_active"):
        return
    level = current_level(str(event.get("session_id", "")))
    if not asks_permission(str(event.get("last_assistant_message") or ""), level):
        return
    reason = f"Your reply ends by asking the user for something this autonomy level covers. {rules_context(level)}"
    print(json.dumps({"decision": "block", "reason": reason}))


def on_session_end(event: dict[str, object]) -> None:
    session_file(str(event.get("session_id", ""))).unlink(missing_ok=True)


def main() -> None:
    handlers = {
        "prompt": on_prompt,
        "session-start": on_session_start,
        "stop": on_stop,
        "session-end": on_session_end,
    }
    event = cast(dict[str, object], json.load(sys.stdin))
    handlers[sys.argv[1]](event)


main()
