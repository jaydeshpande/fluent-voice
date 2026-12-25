# Adding a language

A pack is one folder, `packs/<language>-<COUNTRY>/`, such as `es-ES` or `es-MX`.
Country matters: *casa* and *caza* sound different in most of Spain and the same in
Latin America. No file outside `packs/` may name a language, apart from the
descriptions people read before installing. A test checks this.

| File | Contents |
| --- | --- |
| `pack.json` | Names, voice settings, hours per level, highest level, exam format, politeness, phrases for getting unstuck, grammar by stage, recording speakers, first guesses by learner's language |
| `sounds.json` | Contrasts: word pairs one sound apart, a tip on how to make the sound, sentences by level, words to use in conversation |
| `topics.json` | Everyday topics. Each has scenarios by level: goal, who Claude plays, a twist, useful words |
| `videos.json` | Links to short clips, with where the transcript is. Links only, never copies |
| `common-words.txt` | Optional. Common words, most frequent first, for the level check |

## Steps

1. Copy `packs/fr-FR` and change every file. Set `"status": "draft"`.
2. Set `clips.title_pattern` to the language's Lingua Libre code, and list speakers
   from the right country.
3. Run `python scripts/pack.py check xx-XX`, then the tests. With `espeak-ng`
   installed, the tests also confirm each pair is one sound apart.
4. Ask a teacher to review 50 exercises and every clip.
5. Try it with a few learners, then set `"status": "stable"`.

`"test-only"` packs, like the included `es-ES`, load but cannot be chosen.
