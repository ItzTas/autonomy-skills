---
name: autonomy
description: Turn the autonomy Stop hook on or off for this session or for every session, or show its state. Only when the user types /autonomy.
disable-model-invocation: true
argument-hint: "[on|off|status] [all]"
---

Run exactly one command for the arguments `$ARGUMENTS`, then reply with the line it prints and nothing else.

- `on` or `off`: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/autonomy.py" set <on|off> --session ${CLAUDE_SESSION_ID}`
- `on all` or `off all`: the same command with `--all` added. It sets the default for every session and clears the per-session overrides.
- empty or `status`: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/autonomy.py" status --session ${CLAUDE_SESSION_ID}`
