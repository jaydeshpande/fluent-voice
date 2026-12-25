#!/usr/bin/env python3
"""
Bring a phone voice session, or a sound-lab result, into the tracker.

Reads text on stdin and looks for one block:

  ```fluent-session
  { "v": 1, "kind": "voice", ... }
  ```

A bare JSON object also works. Everything in it is treated as data: only known
fields are used, lengths are capped, and unknown fields are dropped.
  --dry-run   show the payload without saving
"""
import json
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from fluent_paths import data_dir, force_utf8_io  # noqa: E402

BLOCK = re.compile(r"```fluent-session\s*\n(.*?)```", re.DOTALL)
KINDS = {"voice": "speaking", "monologue": "speaking", "sounds": "speaking", "video": "listening", "oral-check": "speaking"}
SLUG = re.compile(r"[^\w]+", re.UNICODE)


def text(value, limit=200):
    return str(value).strip()[:limit] if value not in (None, "") else ""


def number(value, low=0, high=600):
    try:
        return max(low, min(high, int(value)))
    except (TypeError, ValueError):
        return low


def rows(value, limit=20):
    return [r for r in value if isinstance(r, dict)][:limit] if isinstance(value, list) else []


def parse(raw: str) -> dict:
    m = BLOCK.search(raw)
    body = m.group(1) if m else raw
    try:
        data = json.loads(body)
    except ValueError as e:
        raise ValueError(f"could not read the summary block ({e}). Copy it again, including both fence lines.")
    if not isinstance(data, dict) or data.get("v") != 1:
        raise ValueError("this is not a Fluent Voice summary (expected \"v\": 1)")
    if data.get("kind") not in KINDS:
        raise ValueError(f"unknown kind of session; expected one of {', '.join(KINDS)}")
    return data


def to_payload(d: dict, session_id: str) -> dict:
    skill = KINDS[d["kind"]]
    when = text(d.get("date"), 10)
    try:
        date.fromisoformat(when)
    except ValueError:
        when = date.today().isoformat()
    turns = number(d.get("turns"), 0, 300)
    clear = min(number(d.get("clear_turns"), 0, 300), turns)
    minutes = number(d.get("minutes"))
    payload = {
        "session_id": session_id, "date": when, "duration_minutes": minutes,
        "command_used": f"/fluent-{d['kind']}", "skills_practiced": [skill],
        "skill_scores": {skill: {"exercises": turns, "correct": clear, "time_minutes": minutes}} if turns else {},
        "topics_covered": [text(d.get("topic"), 60)] if d.get("topic") else [],
        "session_notes": text(d.get("note"), 400),
        "focus_next_session": [text(x) for x in d.get("next", []) if x][:3] if isinstance(d.get("next"), list) else [],
        "errors": [], "new_vocabulary": [], "pronunciation_results": [],
    }
    for e in rows(d.get("fixes")):
        said, better = text(e.get("said")), text(e.get("better"))
        if not better:
            continue
        pattern = SLUG.sub("_", text(e.get("pattern") or better, 60).lower()).strip("_") or "other"
        payload["errors"].append({
            "pattern_id": pattern, "category": text(e.get("category") or "grammar", 30), "your_answer": said,
            "correct_answer": better, "context": text(e.get("why")), "severity": "moderate"})
    for w in rows(d.get("phrases")):
        phrase = text(w.get("phrase"), 100)
        if phrase:
            payload["new_vocabulary"].append({
                "item_id": "phrase_" + SLUG.sub("_", phrase.lower()).strip("_"), "item_type": "vocabulary",
                "content": phrase, "answer": text(w.get("meaning")), "category": "phrase", "difficulty": "",
                "initial_quality": 3})
    for s in rows(d.get("sounds"), 40):
        sid = SLUG.sub("_", text(s.get("sound_id"), 40)).strip("_")
        if not sid:
            continue
        tries, say = number(s.get("listen_tries"), 0, 200), number(s.get("say_tries"), 0, 200)
        payload["pronunciation_results"].append({
            "sound_id": sid, "listen_tries": tries, "listen_correct": min(number(s.get("listen_correct"), 0, 200), tries),
            "say_tries": say, "say_ok": min(number(s.get("say_ok"), 0, 200), say), "heard_as": text(s.get("heard_as"))})
        if tries or say:  # practised sounds come back in spaced review
            payload["new_vocabulary"].append({
                "item_id": f"sound_{sid}", "item_type": "pronunciation", "content": sid, "answer": "",
                "category": "pronunciation", "difficulty": "", "initial_quality": 3})
    if d["kind"] == "oral-check" and isinstance(d.get("oral_check"), dict):
        o = d["oral_check"]
        payload["oral_check"] = {"level": text(o.get("level"), 4), "score": number(o.get("score"), 0, 25),
                                 "scored_by": text(o.get("scored_by"), 40), "words_per_minute": number(o.get("words_per_minute"), 0, 400),
                                 "note": text(o.get("note"), 400)}
    return payload


def main() -> int:
    force_utf8_io()
    if not (data_dir() / "learner-profile.json").exists():
        print("[Fluent Voice] No profile yet. Run /fluent-setup first, then import again.", file=sys.stderr)
        return 1
    try:
        d = parse(sys.stdin.read())
    except ValueError as e:
        print(f"[Fluent Voice] {e}", file=sys.stderr)
        return 1
    log = json.loads((data_dir() / "session-log.json").read_text(encoding="utf-8"))
    sessions = log.get("sessions", [])
    # The same summary pasted twice must not count twice.
    key = text(d.get("id"), 40)
    if key and any(s.get("notes", "").endswith(f"[import {key}]") for s in sessions):
        print(f"[Fluent Voice] Already imported: {key}. Nothing changed.")
        return 0
    last = re.search(r"(\d+)", sessions[-1]["session_id"]) if sessions else None
    payload = to_payload(d, f"session-{(int(last.group(1)) if last else len(sessions)) + 1:03d}")
    if key:
        payload["session_notes"] = f"{payload['session_notes']} [import {key}]".strip()
    if "--dry-run" in sys.argv[1:]:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0
    return subprocess.run([sys.executable, str(HERE / "update-db.py")], input=json.dumps(payload),
                          text=True, encoding="utf-8").returncode


if __name__ == "__main__":
    sys.exit(main())
