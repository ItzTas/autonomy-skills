---
name: autonomy
description: Set how much Claude may do without asking (off, lite, full, ultra) for this session or for every session, or show the current level. Only when the user types /autonomy.
disable-model-invocation: true
argument-hint: "[off|lite|full|ultra] [all]"
---

The plugin's UserPromptSubmit hook has already applied `$ARGUMENTS` before you read this, and its
context names the resulting level. Reply with the single state line that context gives you and
nothing else. Don't run any command.
