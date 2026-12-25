#!/usr/bin/env python3
"""
Create a learner's databases from one JSON object on stdin.

  setup_profile.py [--reset] <<'EOF'
  {"name": "Sam", "pack": "fr-FR", "current_level": "A1+", "target_level": "B2",
   "speaking_level": "A1", "daily_minutes": 60, "days_per_week": 7,
   "reason": "moving", "languages": ["English"], "deadline": null}
  EOF

Refuses to overwrite an existing profile unless --reset is given; a reset backs
the old files up first.
"""
import json
import os
import shutil
import sys
from datetime import date, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fluent_paths import data_dir, ensure_backups_dir, ensure_data_dir, force_utf8_io, set_active_pack  # noqa: E402
from pack import available, load  # noqa: E402
from plan import build, position  # noqa: E402

SKILLS = ("speaking", "listening", "vocabulary", "reading", "writing")


def fail(msg):
    print(f"[Fluent Voice] {msg}", file=sys.stderr)
    sys.exit(1)


def main():
    force_utf8_io()
    reset = "--reset" in sys.argv[1:]
    try:
        a = json.load(sys.stdin)
    except ValueError as e:
        fail(f"setup needs one JSON object: {e}")
    pack_id = a.get("pack", "fr-FR")
    if pack_id not in available():
        fail(f"no language pack {pack_id}; available: {', '.join(available())}")
    meta = load(pack_id)
    if meta["status"] == "test-only":
        fail(f"{pack_id} is a test pack, not a course")
    try:
        plan = build(a["current_level"], a["target_level"], int(a["daily_minutes"]),
                     int(a.get("days_per_week", 7)), meta["levels"]["hours_to_reach"],
                     meta["levels"].get("ceiling", "B2"), a.get("deadline"))
        speaking = a.get("speaking_level") or a["current_level"]
        position(speaking)
    except KeyError as e:
        fail(f"missing answer: {e}")
    except ValueError as e:
        fail(str(e))

    if not os.environ.get("FLUENT_DATA_DIR"):
        set_active_pack(pack_id)
    existing = data_dir() / "learner-profile.json"
    if existing.exists():
        if not reset:
            fail(f"a profile already exists in {data_dir()}. Use --reset only after the learner confirms.")
        dest = ensure_backups_dir() / f"pre-reset-{datetime.now():%Y%m%d-%H%M%S}"
        dest.mkdir(parents=True)
        for f in data_dir().glob("*.json"):
            shutil.copy2(f, dest / f.name)

    today = date.today().isoformat()
    d = ensure_data_dir()
    lang = meta["language"]
    blank = {s: {"current_level": 0, "confidence": 0, "last_practiced": None, "total_practice_time": 0} for s in SKILLS}
    files = {
        "learner-profile": {
            "learner": {
                "name": str(a.get("name") or "Learner"), "target_language": lang, "pack": pack_id,
                "current_level": a["current_level"], "target_level": a["target_level"],
                "speaking_level": speaking, "languages_spoken": a.get("languages", []),
                "daily_goal_minutes": int(a["daily_minutes"]), "days_per_week": int(a.get("days_per_week", 7)),
                "motivation": a.get("reason", ""), "topics_first": a.get("topics_first", []),
            },
            "plan": plan, "profile_created": today, "last_updated": "", "current_streak_days": 0,
            "total_sessions": 0, "total_study_minutes": 0, "skills": blank, "focus_areas": [],
            "achievements": [], "level_checks": [],
        },
        "progress-db": {"metadata": {"last_updated": today, "language": lang, "tracking_started": today},
                        "overall_stats": {"total_sessions": 0, "total_exercises": 0, "total_correct": 0,
                                          "total_incorrect": 0, "accuracy_rate": 0.0, "total_study_minutes": 0,
                                          "average_session_duration": 0},
                        "accuracy_trend": [], "skill_progress": {}, "weekly_summary": []},
        "mistakes-db": {"metadata": {"last_updated": today, "total_patterns_tracked": 0, "language": lang},
                        "error_patterns": {}},
        "mastery-db": {"metadata": {"last_updated": today, "language": lang}, "skills": {}, "patterns": {}},
        "spaced-repetition": {"metadata": {"algorithm": "SM-2", "last_updated": today, "total_items_tracked": 0,
                                           "language": lang},
                              "daily_limits": {"review_items_per_day": 20},
                              "review_queue": {"today": [], "tomorrow": [], "this_week": [], "later": []}, "items": {}},
        "session-log": {"metadata": {"language": lang, "learner_name": str(a.get("name") or "Learner"),
                                     "total_sessions": 0}, "sessions": [], "milestones": []},
        "pronunciation-db": {"metadata": {"last_updated": today, "language": lang}, "sounds": {}, "oral_checks": []},
    }
    for name, content in files.items():
        tmp = d / f"{name}.json.tmp"
        tmp.write_text(json.dumps(content, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        os.replace(tmp, d / f"{name}.json")
    print(json.dumps({"data_dir": str(d), "plan": plan}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
