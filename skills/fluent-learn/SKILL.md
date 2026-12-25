---
name: fluent-learn
description: "Plan and run today's language session: picks reviews, sounds, speaking and input from the learner's plan and weak spots. Use when the learner says \"let's practise French\", \"today's lesson\", \"what should I do today\", or runs /fluent-learn."
allowed-tools: Read, Bash
---

# Today's session

Read `${CLAUDE_PLUGIN_ROOT}/references/tutor-rules.md` first and follow it.

1. From the data, find: reviews due, the weakest sound, the most frequent mistakes of the last two weeks, skills not used for longest, today's minutes, and the current stage of the plan.
2. Propose today in three or four lines, for example: "10 min reviews, 10 min sounds (*the pair*), 20 min talking about the doctor's, 20 min video." Ask only: "Start, or change something?"
3. Run each part by reading the matching skill file and following it: `fluent-review`, `fluent-sounds`, `fluent-voice`, `fluent-monologue`, `fluent-video`, `fluent-vocab`, `fluent-reading`, `fluent-writing`. They sit beside this one.

Balance a week as: conversation on most days, a monologue twice, video three times, reading or grammar on the other days, a human partner once if they have one. Stay on one everyday topic for the whole week, moving from words to video to conversation.

Grammar comes from the pack's `grammar_by_stage`. Teach one pattern a week: two examples, let the learner state the rule, five exercises, then make them need it in conversation. Build the exercises through `${CLAUDE_PLUGIN_ROOT}/references/exercise-gate.md`.

If the learner has 15 minutes or less: reviews, then one sound.

When a stage's hours are done, or the learner asks, suggest `/fluent-oral-check`. Passing that, not hours, moves them to the next stage.
