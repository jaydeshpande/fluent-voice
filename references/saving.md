# Saving a session

Send one JSON object to `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/update-db.py"` on stdin (use a quoted heredoc). It backs up, checks and saves everything together. Never edit the JSON files by hand.

- Required: `session_id` (use `computed.next_session_id` from `read-db.py`) and `date` (YYYY-MM-DD).
- Full example: `db-updater-payload.example.json` in this folder.
- Exit codes: 0 saved, 1 bad input (nothing changed), 2 file problem. Say so if it was not saved.

| Field | Use |
| --- | --- |
| `skill_scores` | `{"speaking": {"exercises": 10, "correct": 7, "time_minutes": 15}}`. `correct` is a count. Skills: speaking, listening, vocabulary, reading, writing |
| `errors[]` | One per distinct mistake: `pattern_id` (stable, lowercase), `category`, `your_answer`, `correct_answer`, `context`, `severity` |
| `new_vocabulary[]` | New words, phrases and sounds: `item_id`, `item_type` (`vocabulary` or `pronunciation`), `content`, `answer`, `difficulty` |
| `review_results[]` | Items already in the queue: `item_id` and `quality` 0-5 (score out of 10, halved, rounded down). Unknown ids are reported and skipped |
| `pronunciation_results[]` | `sound_id` from the pack, `listen_tries`, `listen_correct`, `say_tries`, `say_ok`, and optional `heard_as` or `human_check` |
| `oral_check` | `level`, `score` out of 25, `scored_by`, `words_per_minute`, `note` |
| `topics_covered`, `focus_next_session`, `session_notes` | Short text |

Sending the same `session_id` again replaces the latest session instead of counting it twice.
