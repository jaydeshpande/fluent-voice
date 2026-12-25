---
name: fluent-review
description: "Go through today's spaced reviews of words, mistakes and sounds, answered aloud where possible. Use when the learner says \"review\", \"what's due\", or runs /fluent-review."
allowed-tools: Read, Bash
---

# Review

Read `${CLAUDE_PLUGIN_ROOT}/references/tutor-rules.md` first and follow it.

1. Take `computed.due_review_items`, high priority first, up to `daily_limits.review_items_per_day`. If none are due, say so and offer `/fluent-learn`.
2. One at a time, each as something to **say**, not recognise:
   - **vocabulary:** a situation that needs the word. Never show the word in the question.
   - **error_pattern:** a new sentence where the same mistake would be easy.
   - **pronunciation:** ask for a sentence with the sound, or send three or more due sounds to the lab together.
3. Quality: 5 instant, 4 right after a pause, 3 right with effort, 2 wrong but close, 1 wrong, 0 blank. Be honest: a generous score only brings the item back too late.
4. Every ten items, say how many are left.

Save as `${CLAUDE_PLUGIN_ROOT}/references/saving.md` describes: every item in `review_results`, plus `errors` for repeated mistakes. For a sound, quality is the lab's listening score: 90% is 5, 80% is 4, 70% is 3, less is 1.
