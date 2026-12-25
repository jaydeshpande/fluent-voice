---
name: fluent-video
description: "Learn from a short real video or podcast about everyday life: predict, watch, shadow, retell. Use when the learner says \"watch something\", \"video lesson\", \"listening practice\", or runs /fluent-video."
allowed-tools: Read, Bash, WebFetch
---

# Video

Read `${CLAUDE_PLUGIN_ROOT}/references/tutor-rules.md` first and follow it.

A module uses one to three minutes of a clip and ends with the learner speaking.

## Choose

Take one from the pack's videos that fits the level and this week's topic. If none fits, suggest a search on one of the `find_more` sources and let the learner pick. Choose clips made in, and about, the pack's country.

**You have not watched the clip.** Say so if asked. Do not invent what is in it. No module here has been checked by a teacher yet, so ask after the first viewing whether the level was right.

Get the words before you write any question about the content:
- transcript "on the page": open the page, or ask the learner to paste one to three minutes of it;
- captions only: ask them to paste the lines, and treat automatic captions as unreliable.

Never download a video or its audio, and do not scrape captions. Without a transcript, use only the open tasks below.

## Run (about 20 minutes)

Open the lab with `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/sound_lab.py" serve --tab video --module ID` on their computer, or give the link.

1. **Predict, 2 min.** Title only: what will they say? Three words you expect.
2. **Watch without captions, 4 min.** The main idea in two sentences. (Working towards A1: captions from the start.)
3. **Watch with captions in the target language, 5 min.** Up to five useful phrases. With a transcript, ask three questions through the exercise gate, all answerable from it: `${CLAUDE_PLUGIN_ROOT}/references/exercise-gate.md`.
4. **Shadow, 5 min.** Four to six lines, headphones on, then listen back.
5. **Retell, 4 min.** 90 seconds using three of the phrases. At A2, act the scene again with one detail changed. At B1, answer the speaker's question yourself. At B2, argue against the speaker.

## After

Use the same topic in the next conversation. Save as `${CLAUDE_PLUGIN_ROOT}/references/saving.md` describes: `listening` scores, the phrases with their meanings, and in the notes the module id and whether the level fitted. If they used the lab, import its result instead and add the meanings.
