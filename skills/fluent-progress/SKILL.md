---
name: fluent-progress
description: "Show how the learner is doing: route to the target level, speaking, sounds, streak, reviews due. Read-only. Use when the learner asks \"how am I doing\", \"show my progress\", \"my stats\", or runs /fluent-progress."
allowed-tools: Read, Bash
---

# Progress

Run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/read-db.py"`. Change nothing. If there is no profile, offer `/fluent-setup`.

Show, briefly, and leave out anything without data:

1. **Route:** current level, target, hours done of hours planned for this stage, expected finish at the pace of the last four weeks. If that is later than planned, say so plainly with the two ways to fix it.
2. **Speaking:** last oral check (score, who scored it, change), minutes spoken this week, long pauses if measured.
3. **Sounds:** one line each: heard correctly (percentage and tries), suspects, any human check. Never turn this into a pronunciation score.
4. **Memory:** reviews due today and tomorrow, streak.
5. **Most frequent mistakes,** at most three, with an example.
6. **Next:** one recommendation.

Practice scores (0-5 mastery) are not CEFR levels. Only the oral check speaks to those. If a number rests on fewer than ten tries, say it is early.
