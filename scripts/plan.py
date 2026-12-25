#!/usr/bin/env python3
"""
Turn "where I am, where I want to be, how much time I have" into a plan.

  plan.py --from A1+ --to B2 --minutes 60 --days 7 [--deadline 2027-12-24]

Levels: zero A1 A1+ A2 A2+ B1 B1+ B2. A plus means halfway to the next level,
which also suits a rusty learner ("somewhere between A1 and A2" = A1+).
Prints JSON. Hours come from the active language pack.
"""
import argparse
import json
import math
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fluent_paths import active_pack, force_utf8_io  # noqa: E402
from pack import load  # noqa: E402

ORDER = ["zero", "A1", "A2", "B1", "B2", "C1", "C2"]


def position(level: str):
    """'A1+' -> (1, 0.5): index in ORDER and share of the next stage already done."""
    text = level.strip()
    plus = text.endswith("+")
    base = text.rstrip("+")
    base = "zero" if base.lower() in ("zero", "0", "none", "a0") else base.upper()
    if base not in ORDER or (plus and base == "zero"):
        raise ValueError(f"unknown level {level!r}; use zero, A1, A1+, A2, A2+, B1, B1+ or B2")
    return ORDER.index(base), 0.5 if plus else 0.0


def build(start, target, minutes, days, hours_to_reach, ceiling="B2", deadline=None, today=None):
    today = today or date.today()
    i, done = position(start)
    j, extra = position(target)
    if extra:
        raise ValueError("the target must be a whole level")
    if j > ORDER.index(ceiling):
        raise ValueError(f"this pack goes up to {ceiling}; {target} is on the roadmap")
    if j < i or (j == i):
        raise ValueError("the target must be above the current level")
    if not 5 <= minutes <= 480 or not 1 <= days <= 7:
        raise ValueError("minutes must be 5-480 a day and days 1-7 a week")

    stages, total = [], 0.0
    for k in range(i + 1, j + 1):
        h = float(hours_to_reach[ORDER[k]])
        if k == i + 1:
            h *= 1 - done
        stages.append({"from": start if k == i + 1 else ORDER[k - 1], "to": ORDER[k], "hours": round(h)})
        total += h
    weekly = minutes * days / 60
    weeks = total / weekly
    t = 0.0
    for s in stages:
        t += s["hours"]
        s["done_by"] = (today + timedelta(weeks=t / weekly)).isoformat()
    plan = {
        "from": start, "to": target, "hours": round(total), "minutes_per_day": minutes,
        "days_per_week": days, "weeks": math.ceil(weeks), "months": round(weeks * 7 / 30.4, 1),
        "finish": (today + timedelta(weeks=weeks)).isoformat(), "stages": stages,
    }
    if deadline:
        end = date.fromisoformat(deadline)
        have = (end - today).days / 7
        if have <= 0:
            raise ValueError("the deadline must be in the future")
        plan["deadline"] = deadline
        plan["fits"] = have >= weeks
        if not plan["fits"]:
            available = have * weekly
            reach, used = start, 0.0
            for s in stages:
                used += s["hours"]
                if used <= available:
                    reach = s["to"]
            plan["options"] = {
                "later_date": plan["finish"],
                "minutes_per_day_needed": math.ceil(total * 60 / (have * days)),
                "level_reachable_by_deadline": reach,
            }
    return plan


def main() -> int:
    force_utf8_io()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--from", dest="start", required=True)
    ap.add_argument("--to", required=True)
    ap.add_argument("--minutes", type=int, required=True)
    ap.add_argument("--days", type=int, default=7)
    ap.add_argument("--deadline")
    ap.add_argument("--pack")
    a = ap.parse_args()
    try:
        levels = load(a.pack or active_pack())["levels"]
        print(json.dumps(build(a.start, a.to, a.minutes, a.days, levels["hours_to_reach"],
                               levels.get("ceiling", "B2"), a.deadline), ensure_ascii=False, indent=2))
    except (ValueError, OSError, KeyError) as e:
        print(f"[Fluent Voice] {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
