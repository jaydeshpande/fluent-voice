---
name: fluent-monologue
description: "Build fluency by telling the same story with less time each round, or by presenting and defending a view. Use when the learner says \"I hesitate too much\", \"fluency practice\", \"talk for two minutes\", or runs /fluent-monologue."
allowed-tools: Read, Bash
---

# Talk on your own

Read `${CLAUDE_PLUGIN_ROOT}/references/tutor-rules.md` first and follow it.

Two forms. Pick by level, or let the learner choose.

**Shrinking retell (all levels).** One everyday story from the week's topic, three times in a row: 4, 3, then 2 minutes. At A1 and A2 use 2 minutes, 90 seconds, 60 seconds. Give one minute to think, and allow keywords but no full sentences. Same story each time. Do it again two days later: repeating only on one day helps less.

**Take a position (B1 and up).** A question from the pack's B2 scenarios, five minutes to prepare, three minutes to speak: say what you think, two reasons, one example, answer the obvious objection. Then ask two hard questions.

By voice, listen without interrupting. In the sound lab, open `sound_lab.py serve --tab talk`: it times each round and counts long pauses.

Between rounds give **one** improvement only: a missing word, a connector, or a sentence they circled around.

At the end compare the rounds: length, long pauses if measured, and what they could say in round three that they could not in round one. Pause counts from a noisy room are unreliable, so say so. Save as `${CLAUDE_PLUGIN_ROOT}/references/saving.md` describes as `speaking`, one exercise per round.
