#!/usr/bin/env python3
"""
Fluent Session End Hook
Creates daily backups and displays session summary
"""
import json
import shutil
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fluent_paths import data_dir, ensure_backups_dir, force_utf8_io  # noqa: E402

force_utf8_io()


def main():
    try:
        json.load(sys.stdin)
    except ValueError:
        pass
    data = data_dir()
    # This hook runs in every project: do nothing until the learner has set up,
    # and only copy when something changed since the last daily backup.
    if not (data / "learner-profile.json").exists():
        return
    dest = ensure_backups_dir() / datetime.now().strftime("%Y%m%d")
    dest.mkdir(parents=True, exist_ok=True)
    for f in data.glob("*.json"):
        target = dest / f.name
        if not target.exists() or f.stat().st_mtime > target.stat().st_mtime:
            try:
                shutil.copy2(f, target)
            except OSError as e:
                print(f"[Fluent Voice] Could not back up {f.name}: {e}", file=sys.stderr)


if __name__ == "__main__":
    main()
