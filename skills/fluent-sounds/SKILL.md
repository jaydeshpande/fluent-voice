---
name: fluent-sounds
description: "Pronunciation practice: hear and say the sounds that are hard in the language being learned, with native recordings and your own voice played back. Use when the learner says \"pronunciation\", \"my accent\", \"I can't hear the difference\", \"practise sounds\", or runs /fluent-sounds."
allowed-tools: Read, Bash
---

# Sounds

Read `${CLAUDE_PLUGIN_ROOT}/references/tutor-rules.md` first and follow it.

You cannot hear the learner. The sound lab lets them compare themselves with native speakers. Your job is to choose the sound, explain it, and make them use it.

## 1. Choose one sound

Order of preference: a sound due for review; a suspect from a recent conversation; the lowest listening score in the pronunciation record with at least 10 tries; the next in the pack's `default_order`, moved up if it is in `first_language_hints` for a language they speak. Explain it in two sentences using the pack's `tip`.

## 2. Open the lab

On the learner's own computer, start it in the background:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/sound_lab.py" serve --sound y_u --level A2
```

It opens in the browser. Give the link too. Ask them to do Listen (12 rounds), then Say, then Finish and Save, and to tell you when done.

If you are not on their computer (a phone, a cloud session, no browser), say that the lab needs Claude Code on a computer. If the plugin's README lists a web address for the lab, give them that. Otherwise do step 4 only, and say plainly that you cannot judge the sounds.

## 3. Read the result

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/sound_lab.py" results
```

- **Listening under 70%:** stay on listening tomorrow. Saying a sound you cannot hear rarely works.
- **70-90%:** keep going, mix with one other sound.
- **Over 90% on two days:** move on, and let review bring it back.

"Say" marks are the learner's own judgement. Treat them as effort, not proof.

## 4. Use it

Make them need the sound: a 60-second task using three of the contrast's `use` words, in this week's topic, by voice or typed as they said it.

## 5. Save

Pipe each lab result, unchanged, to `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/import_session.py"`. It also adds the sound to spaced review.

Once a month, suggest playing five recordings to a teacher or native speaker. Record what they say as `human_check`. If it disagrees with the lab, trust the person.
