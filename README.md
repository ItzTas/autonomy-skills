# autonomy

A Claude Code plugin that keeps Claude from ending a reply with a permission question about a routine step, like "Want me to commit?", "Should I push now?" or "Posso commitar?".

The plugin adds a `Stop` hook. When the last lines of a reply ask permission for something routine, the hook blocks the end of the turn and tells Claude to do the step and report it. Claude still stops when it needs you: for a product decision the spec doesn't settle, before deleting data that can't be rebuilt, for anything that needs your hands (sudo, a real TTY, hardware), before spending money, and before changing branches. In those cases Claude adds a line starting with `Reason to ask:` and the hook lets the reply through.

The hook looks for English and Portuguese phrasings with a regular expression. It can miss a question worded some other way, and it can flag one that is only being quoted. When it gets it wrong, Claude rewrites the reply once. The hook never blocks twice in a row.

## Toggle

| Command | Effect |
|---|---|
| `/autonomy` | Show the state for this session |
| `/autonomy off` | Turn it off for this session only |
| `/autonomy on` | Turn it on for this session only |
| `/autonomy off all` | Turn it off by default for every session and clear the per-session settings |
| `/autonomy on all` | Turn it on by default for every session and clear the per-session settings |

The hook is on by default. A session's own setting wins over the global one and is deleted when the session ends. Only you can run `/autonomy`; Claude can't invoke it on its own.

## Install

```
/plugin marketplace add /home/talinux/Workspace/github.com/ItzTas/my-plugins/autonomy
/plugin install autonomy@autonomy
```

## Requirements

Python 3. The script uses only the standard library.
