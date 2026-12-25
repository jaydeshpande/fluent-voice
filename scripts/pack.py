#!/usr/bin/env python3
"""
Language packs: list, show, switch and check them.

  pack.py list
  pack.py show [PACK] [--file pack|sounds|topics|videos]
  pack.py use PACK
  pack.py check [PACK]      exit 1 if a required part is missing or malformed

The core never names a language. Everything that changes between languages or
countries comes from packs/<language>-<COUNTRY>/.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fluent_paths import PACK_ID, active_pack, force_utf8_io, packs_dir, set_active_pack  # noqa: E402

FILES = ("pack", "sounds", "topics", "videos")
REQUIRED = {
    "id": str, "status": str, "language": str, "native_name": str, "country": str,
    "espeak_voice": str, "speech_locale": str, "levels": dict, "exam": dict,
    "wrap_up_phrase": str, "stay_in_language": dict, "politeness": list, "clips": dict,
}


def load(pack_id: str, name: str = "pack") -> dict:
    path = packs_dir() / pack_id / f"{name}.json"
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def available() -> list:
    return sorted(p.name for p in packs_dir().iterdir() if PACK_ID.match(p.name) and (p / "pack.json").exists())


def check(pack_id: str) -> list:
    """Return a list of problems; an empty list means the pack is usable."""
    problems = []
    data = {}
    for name in FILES:
        try:
            data[name] = load(pack_id, name)
        except FileNotFoundError:
            problems.append(f"{name}.json is missing")
        except ValueError as e:
            problems.append(f"{name}.json is not valid JSON: {e}")
    if problems:
        return problems

    meta = data["pack"]
    for key, kind in REQUIRED.items():
        if not isinstance(meta.get(key), kind):
            problems.append(f"pack.json: '{key}' must be a {kind.__name__}")
    if meta.get("id") != pack_id:
        problems.append(f"pack.json: id {meta.get('id')!r} does not match folder {pack_id!r}")
    hours = (meta.get("levels") or {}).get("hours_to_reach", {})
    if not hours or not all(isinstance(h, (int, float)) and h > 0 for h in hours.values()):
        problems.append("pack.json: levels.hours_to_reach needs a positive number per level")

    contrasts = data["sounds"].get("contrasts", [])
    if not contrasts:
        problems.append("sounds.json: no contrasts")
    seen = set()
    for c in contrasts:
        cid = c.get("id", "?")
        if cid in seen:
            problems.append(f"sounds.json: duplicate contrast {cid}")
        seen.add(cid)
        for key in ("title", "tip", "level", "pairs", "sentences"):
            if not c.get(key):
                problems.append(f"sounds.json: {cid} has no {key}")
        for p in c.get("pairs", []):
            if len(p) != 2 or p[0] == p[1]:
                problems.append(f"sounds.json: {cid} has a bad pair {p}")

    topics = data["topics"].get("topics", [])
    if not topics:
        problems.append("topics.json: no topics")
    topic_ids = {t.get("id") for t in topics}
    for t in topics:
        if not t.get("scenarios"):
            problems.append(f"topics.json: {t.get('id', '?')} has no scenarios")
    for v in data["videos"].get("modules", []):
        if v.get("topic") not in topic_ids:
            problems.append(f"videos.json: {v.get('id')} uses unknown topic {v.get('topic')!r}")
        if not str(v.get("url", "")).startswith("https://"):
            problems.append(f"videos.json: {v.get('id')} needs an https link")
    return problems


def main() -> int:
    force_utf8_io()
    ap = argparse.ArgumentParser(description="Fluent Voice language packs")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list")
    s = sub.add_parser("show")
    s.add_argument("pack", nargs="?")
    s.add_argument("--file", choices=FILES, default="pack")
    u = sub.add_parser("use")
    u.add_argument("pack")
    c = sub.add_parser("check")
    c.add_argument("pack", nargs="?")
    a = ap.parse_args()

    if a.cmd == "list":
        for pid in available():
            m = load(pid)
            mark = "*" if pid == active_pack() else " "
            print(f"{mark} {pid}  {m['language']} ({m['country']})  {m['status']}")
        return 0
    if a.cmd == "show":
        pid = a.pack or active_pack()
        if pid not in available():
            print(f"No such pack: {pid}. Available: {', '.join(available())}", file=sys.stderr)
            return 1
        print(json.dumps(load(pid, a.file), ensure_ascii=False, indent=2))
        return 0
    if a.cmd == "use":
        if a.pack not in available():
            print(f"No such pack: {a.pack}. Available: {', '.join(available())}", file=sys.stderr)
            return 1
        if load(a.pack)["status"] == "test-only":
            print(f"{a.pack} is a test pack, not a course. It cannot be selected.", file=sys.stderr)
            return 1
        set_active_pack(a.pack)
        print(f"Active language: {a.pack}")
        return 0
    failed = 0
    for pid in ([a.pack] if a.pack else available()):
        problems = check(pid)
        print(f"{'FAIL' if problems else 'OK  '} {pid}")
        for p in problems:
            print(f"     - {p}")
        failed += bool(problems)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
