---
name: fluent-oral-check
description: "A mock oral exam that shows whether the learner has reached a level, compared with last time. Use when the learner says \"am I B1 yet\", \"test my level\", \"mock exam\", or runs /fluent-oral-check."
allowed-tools: Read, Bash
---

# Oral check

Read `${CLAUDE_PLUGIN_ROOT}/references/tutor-rules.md` first and follow it.

About once a month, or when a stage's hours are done. It decides whether the learner moves on. Hours and streaks do not.

1. Level: the end of the learner's current stage. Follow the pack's `exam.oral` line for its format and timing. Use a topic they have not practised this month, and a new text written at the level where the format needs one.
2. Say it is a check: no help, no corrections until the end. They should record themselves with the lab's Talk tab, or on a phone.
3. Run it as the examiner. Neutral, friendly, on time.
4. Score out of 25, five points each, with one quoted example for every score:
   - **Task:** did they do what was asked, in full?
   - **Interaction:** did they respond, ask back, keep the turn?
   - **Range:** enough words and structures for the level?
   - **Accuracy:** do mistakes get in the way at this level?
   - **Flow:** length of turns, hesitation, self-repair.
5. Do **not** score pronunciation. Say it has to be judged by a person from the recording, and give a five-point note sheet for that: understood first time, single sounds, linking, rhythm, intonation.
6. Compare with the last check in the pronunciation record: one thing better, one thing stuck.

The pass mark is `oral_pass_mark` in the pack. A pass from you alone is **provisional**: you worked from a transcript. Recommend a teacher or native speaker confirms it before moving on, and always before a real exam.

If passed, ask whether to update the level, then edit only `learner.current_level` and `learner.speaking_level` in the profile. If not passed, name the two things that would change the result and set them as the focus.

Save as `${CLAUDE_PLUGIN_ROOT}/references/saving.md` describes, with `oral_check` and `scored_by` ("Claude, provisional", or the person's role).
