# Session summary block

Used when a session happens where files cannot be saved, such as a phone. The learner pastes it later and says "import this session". Write valid JSON, use only these fields, leave out what does not apply, and add nothing after the block.

```fluent-session
{
  "v": 1,
  "id": "voice-20270104-0815",
  "kind": "voice",
  "date": "2027-01-04",
  "minutes": 12,
  "topic": "health",
  "turns": 14,
  "clear_turns": 10,
  "fixes": [{ "said": "...", "better": "...", "why": "...", "pattern": "past_with_be", "category": "grammar" }],
  "phrases": [{ "phrase": "...", "meaning": "..." }],
  "sounds": [{ "sound_id": "y_u", "heard_as": "one word was transcribed as its lookalike" }],
  "next": ["..."],
  "note": "..."
}
```

- `kind`: `voice`, `monologue`, `video` or `oral-check`.
- `clear_turns`: turns you understood without guessing.
- `id`: unique per session, so importing twice does not count twice.
- At most three `fixes` and five `phrases`: the useful ones, not all of them.
- `sounds` holds suspects only. Do not claim to have heard the pronunciation.
