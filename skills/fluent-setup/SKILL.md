---
name: fluent-setup
description: "Set up a language learner: ask current level, target level, time and reason, run a short spoken check, and build a realistic plan. Use when the learner says \"set up my French\", \"start learning\", \"change my level or goal\", or runs /fluent-setup. Currently French as spoken in France."
allowed-tools: Read, Bash, AskUserQuestion
---

# Set up a learner

Read `${CLAUDE_PLUGIN_ROOT}/references/tutor-rules.md` first and follow it.

If a profile already exists, show the plan in three lines and ask what to change. Never reset without a clear yes.

## 1. Ask

Ask these in one or two short rounds, with a question tool if there is one. Skip anything the learner already said.

1. **Where are you now?** Zero, A1, A2, B1, B2, or not sure. "Between A1 and A2" or "A2 but rusty" is `A1+`. Ask whether speaking is weaker than reading, because it often is.
2. **Where do you need to get to?** Offer levels up to the pack's `levels.ceiling`. If they want more, say it is on the roadmap and plan to the ceiling first.
3. **How much time?** Minutes a day, days a week, and a deadline if there is one.
4. **Why?** Moving, travel, family, work, an exam, pleasure. This orders the topics.
5. **What to call you, and which languages do you speak?**

If "not sure", describe each level in one everyday line and let them pick, then rely on the check.

## 2. Spoken check (about 10 minutes, can be skipped)

If they can talk to you now, by voice call or dictation:

1. Ask five easy questions at the level below the one they named.
2. Give five sentences to repeat, getting longer. They read them if there is no audio.
3. Ask for one to two minutes on their week. Do not interrupt.

Judge how much they can say and how easily, not accent. If your estimate differs from theirs, give both with one reason and **let them choose**. If they are typing, say the check covers grammar and words only, and leave the speaking level as they gave it.

## 3. Plan

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/plan.py" --from A1+ --to B2 --minutes 60 --days 7
```

Add `--deadline YYYY-MM-DD` if there is one. If `fits` is false, show the three `options` plainly: a later date, more minutes, or a nearer target. Never promise a date the numbers do not support. Say that the hours come from classroom courses and that self-study may take longer.

## 4. Save

Pipe the answers to the script, with `speaking_level` if it differs and `topics_first` as pack topic ids:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/setup_profile.py" <<'EOF'
{"name": "...", "pack": "fr-FR", "current_level": "A1+", "target_level": "B2", "daily_minutes": 60, "days_per_week": 7, "reason": "...", "languages": ["..."], "topics_first": ["food", "home"]}
EOF
```

If it says a profile exists, confirm with the learner before using `--reset`.

## 5. Finish

Show: the route in stages with dates, a typical day, and the first thing to do. Then give these voice tips:

- Set the voice language to the pack's `voice_setting`, not to automatic.
- Use push-to-talk if it is offered, so thinking pauses are not cut off.

A 60-minute day is 10 sounds, 10 review, 20 speaking, 20 video, reading or grammar. Halve it for 30 minutes. On a bad day, 15 minutes of review and one sound is enough.
