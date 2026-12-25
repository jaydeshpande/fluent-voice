"""
Path resolution for Fluent Voice.

Each learner language gets its own folder, so progress in two languages
never mixes. Learner-data directory, in order:
  1. $FLUENT_DATA_DIR if set (used exactly as given; handy for tests and backups)
  2. <base>/<active language pack>   e.g. ~/.claude/fluent-voice-data/fr-FR

<base> is $FLUENT_VOICE_HOME or ~/.claude/fluent-voice-data. It sits outside
the plugin folder on purpose: updating or removing the plugin keeps progress.
The active pack is the one-line file <base>/active (default: fr-FR).

Adapted from Fluent (MIT, github.com/m98/fluent).
"""
from __future__ import annotations

import os
import re
import sys
from pathlib import Path

DEFAULT_PACK = "fr-FR"
PACK_ID = re.compile(r"^[a-z]{2,3}-[A-Z]{2}$")


def force_utf8_io() -> None:
    """Make stdio UTF-8 so accents and emoji survive Windows code pages."""
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass


def plugin_root() -> Path:
    env = os.environ.get("CLAUDE_PLUGIN_ROOT")
    return Path(env).resolve() if env else Path(__file__).resolve().parents[1]


def packs_dir() -> Path:
    return plugin_root() / "packs"


def base_dir() -> Path:
    env = os.environ.get("FLUENT_VOICE_HOME")
    return Path(env).expanduser().resolve() if env else (Path.home() / ".claude" / "fluent-voice-data").resolve()


def active_pack() -> str:
    try:
        value = (base_dir() / "active").read_text(encoding="utf-8").strip()
    except OSError:
        return DEFAULT_PACK
    return value if PACK_ID.match(value) else DEFAULT_PACK


def set_active_pack(pack_id: str) -> None:
    if not PACK_ID.match(pack_id):
        raise ValueError(f"not a language pack id: {pack_id!r}")
    base_dir().mkdir(parents=True, exist_ok=True)
    (base_dir() / "active").write_text(pack_id + "\n", encoding="utf-8")


def data_dir() -> Path:
    """Learner data for the active language (pure: does not create it)."""
    env = os.environ.get("FLUENT_DATA_DIR")
    if env:
        return Path(env).expanduser().resolve()
    return base_dir() / active_pack()


def ensure_data_dir() -> Path:
    d = data_dir()
    d.mkdir(parents=True, exist_ok=True)
    return d


def backups_dir() -> Path:
    return data_dir() / ".backups"


def ensure_backups_dir() -> Path:
    b = backups_dir()
    b.mkdir(parents=True, exist_ok=True)
    return b
