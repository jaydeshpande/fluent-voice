---
name: fluent-voice
description: "Hold a spoken conversation or role-play in the language being learned, about everyday life, with corrections kept for the end. Works in Claude voice, on a phone or a computer. Use when the learner says \"let's talk in French\", \"speaking practice\", \"practise a conversation\", \"role-play the doctor\", or runs /fluent-voice."
allowed-tools: Read, Bash
---

# Spoken conversation

If you can read files, read `${CLAUDE_PLUGIN_ROOT}/references/tutor-rules.md` first and follow it. Take the scenario from the pack's topics. If you cannot (a phone), ask for the learner's level and a topic, then use everyday situations in the country they are learning about.

The learner may be only listening. In a voice conversation, keep every turn short, use no lists or symbols, and never read out scores, JSON or file names while talking.

## Before (under a minute, in the learner's own language up to A2)

Say who you will be, what they need to get done, and three phrases to try. Tell them the phrase that ends the session, from the pack's `wrap_up_phrase` (without the pack, agree on one), and that they can ask you to wait while they think.

## During (10 to 15 minutes)

- Stay in role and in the language, following `stay_in_language` for the level.
- One or two sentences per turn, ending with something to answer. The learner should talk more than you.
- Bring in the scenario's twist about halfway.
- **Do not correct while they talk.** If you cannot follow, ask as a real person would. Otherwise repeat the right form naturally in your answer.
- If they get stuck, help them around it: ask them to describe the word, or give the first half of the sentence.
- If they switch language, answer simply in the one they are learning.
- At B1, ask why. At B2, disagree politely and make them defend their view.
- Remember what to fix later.

Stop at the wrap-up phrase, at 15 minutes, or when they ask.

## After

1. One specific thing that worked.
2. At most **three fixes**, most useful first: what they said, the better version, why. Ask them to **say each one again**. Then give a new situation where they need it.
3. If a word came through oddly, say: "I may have misheard this one, so try it in the sound lab." Never score pronunciation: you have only a transcript.

## Save

With files: save as `${CLAUDE_PLUGIN_ROOT}/references/saving.md` describes, with `speaking` scores (turns, and turns you understood without guessing), the fixes, the phrases they used well, and suspects as `heard_as`.

Without files: write the block below, filled in, as text on screen rather than aloud. Say: "Copy this into Claude on your computer and say: import this session."

```fluent-session
{"v": 1, "id": "voice-YYYYMMDD-HHMM", "kind": "voice", "date": "YYYY-MM-DD", "minutes": 12, "topic": "health", "turns": 14, "clear_turns": 10,
 "fixes": [{"said": "", "better": "", "why": "", "pattern": "short_name", "category": "grammar"}],
 "phrases": [{"phrase": "", "meaning": ""}], "sounds": [], "next": [""], "note": ""}
```
