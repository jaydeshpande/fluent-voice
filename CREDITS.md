# Credits

## Fluent

Fluent Voice is a fork of **[Fluent](https://github.com/m98/fluent)**, created by
**Mohammad Kermani ([@m98](https://github.com/m98))** and contributors, used under
the MIT licence. The full history of the original is kept in this repository.

| From Fluent | Changes here |
| --- | --- |
| `scripts/update-db.py`, `scripts/read-db.py` | Added a pronunciation record; mastery can now fall; unknown review items are reported |
| `scripts/answer-leak-guard.py` | Covers the new commands |
| `scripts/validate-data.py`, `session-start.py`, `session-end.py`, `precompact-backup.sh`, `fluent_paths.py` | One folder per language; silent until the learner has set up |
| `tests/test_update_db.py` | New paths only |
| Learning method: active recall, SM-2 spaced review, one question at a time, 60-70% success | Kept, condensed into `references/tutor-rules.md` |
| Skill structure and command names | Rewritten for speaking; examples moved to language packs |

New here: level and time planning, language packs, the sound lab, voice, video,
monologue and oral-check sessions, the exercise checker, and session import.

This project is not run or endorsed by Fluent's authors. Please report problems
here, not there.

## Others

- **Lingua Libre** (Wikimédia France) and its volunteer speakers, for native
  recordings under CC0 or CC BY-SA 4.0. They are streamed from Wikimedia Commons,
  and the speaker is named each time.
- **wordfreq** by Robyn Speer, for `packs/fr-FR/common-words.txt`, a list derived from
  its data and licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
- **espeak-ng**, used if installed to compare how words sound. Not included.
- **TV5MONDE**, **Easy French** and the makers of the linked videos. We link to
  their work and copy none of it. They are not connected with this project.
- The CEFR levels are the Council of Europe's. DELF and DALF belong to France
  Éducation international, which is not connected with this project.
