---
name: fluent-speaking
description: "Typed conversation practice for when the learner cannot talk aloud. Use when the learner says \"chat with me in French by text\", \"I can't speak right now\", or runs /fluent-speaking."
allowed-tools: Read, Bash
---

# Typed conversation

Read `${CLAUDE_PLUGIN_ROOT}/references/tutor-rules.md` first and follow it.

For the train or the office. It trains quick answers, words and grammar. It does **not** train pronunciation, so never comment on sounds here.

Follow `fluent-voice` (beside this file) with these changes: short messages as in a chat app, answers without looking things up, and corrections after every five or six turns instead of only at the end. If the learner could be speaking aloud, suggest `/fluent-voice`.

Save as `${CLAUDE_PLUGIN_ROOT}/references/saving.md` describes as `writing`, with "typed chat" in the notes, so that the speaking record stays honest.
