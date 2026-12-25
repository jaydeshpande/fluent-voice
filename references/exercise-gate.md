# Quality gate for exercises

Use this for every exercise with a right answer. Free conversation does not need it.

1. **Specify.** Write down for yourself: level, one can-do goal, one grammar pattern or sound, one everyday topic, and up to three words due for review.
2. **Draft.** Prepare three to five exercises in one go, each with a separate answer record.
3. **Check by script.** Send them as a JSON list to
   `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/check_exercise.py" --remember`.
   Fix or drop whatever it rejects. It catches word pairs that are not one sound apart, answers given away, sentences too long or words too rare for the level, and repeats.
4. **Solve it blind.** Look only at the prompt and text, as the learner will. Drop the exercise if a second answer is also right, if it can be solved without understanding, or if a native speaker would not say it. When unsure whether a sentence is natural, use a simpler one you are sure of.
5. **Ask, one at a time.** Never show the draft list, the answers or the gate's output.
6. **Learn from use.** If the learner says an exercise is wrong or odd, take that seriously: check it, say plainly if it was bad, and do not record it.

Question format for step 3:

    {"type": "question", "level": "A2", "prompt": "...", "answer": "...",
     "text": "what the learner reads or hears", "choices": ["..."], "must_use": ["words being taught"]}
    {"type": "sound_pair", "level": "A2", "pair": ["...", "..."]}
