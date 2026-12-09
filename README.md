# autonomy

A Claude Code plugin that sets how much Claude does without asking you first. With it on, Claude stops ending replies with "Want me to commit?", "Should I push now?" or "Posso commitar?" when the answer is obviously yes.

## Levels

| Level | What Claude stops asking about |
|---|---|
| `off` | Nothing. Claude asks as it normally would. This is the default. |
| `lite` | Committing and pushing. Claude commits when the work is coherent and pushes when it's done and the checks pass, never with force. |
| `full` | Everything in `lite`, plus routine steps: docs, specs and plans that follow from what you decided, the clearly better technical option, and the next step of an agreed plan. |
| `ultra` | Everything in `full`. Claude also stops handing work back ("run this in a terminal", "your next action is…") and doesn't end replies with a question at all. |

From `full` up, Claude still stops for a product decision the spec doesn't settle, before deleting data that can't be rebuilt, for anything that needs your hands (sudo, a real TTY, hardware), before spending money, and before changing branches. It puts that question on a line starting with `Reason to ask:`, and the plugin lets the reply through.

## How it works

The plugin uses three hooks. When a session starts, it tells Claude the rules for the current level. A `UserPromptSubmit` hook catches `/autonomy` and saves the new level before Claude reads the message. A `Stop` hook reads the last lines of each reply, and if they ask for something the level covers, it sends Claude back to do it. It never blocks twice in a row.

The `Stop` hook looks for English and Portuguese phrasings with regular expressions. It can miss a question worded some other way, and it can flag one that is only quoted. When it gets one wrong, Claude rewrites the reply once.

## Commands

| Command | Effect |
|---|---|
| `/autonomy` | Show the level for this session |
| `/autonomy <level>` | Set the level for this session only |
| `/autonomy <level> all` | Set the default for every session and clear the per-session levels |

A session's own level wins over the default, and the plugin deletes it when the session ends. Only you can run `/autonomy`; Claude can't invoke it.

The state lives in `~/.claude/autonomy/`: a `global` file and one file per session under `sessions/`, each holding a level name. A status line can read them to show the level.

## Install

```
/plugin marketplace add ItzTas/autonomy-skills
/plugin install autonomy@autonomy
```

## Requirements

Python 3. The script uses only the standard library.
