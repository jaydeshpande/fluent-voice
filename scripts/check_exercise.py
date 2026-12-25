#!/usr/bin/env python3
"""
The mechanical half of the quality gate. Reads one exercise (or a list) as JSON
on stdin and prints what is wrong with it. Exit 0 = pass, 1 = rejected.

  {"type": "sound_pair", "level": "A2", "pair": ["tu", "tout"], "contrast": "y_u"}
  {"type": "question", "level": "A2", "prompt": "...", "answer": "...",
   "must_use": ["le loyer"], "text": "target-language text the learner reads or hears"}

What it checks: a sound pair differs by exactly one sound; the answer is not in
the prompt; sentences are short enough for the level; not too many rare words;
no recent repeat. It cannot judge meaning or naturalness. That is the blind
second pass described in references/exercise-gate.md.

Sound checks use espeak-ng when it is installed. Without it, only pairs already
listed in the language pack are accepted.
"""
import hashlib
import json
import re
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fluent_paths import active_pack, data_dir, force_utf8_io, packs_dir  # noqa: E402
from pack import load  # noqa: E402

MAX_WORDS = {"A1": 12, "A2": 16, "B1": 24, "B2": 34}
MAX_RARE = {"A1": 0.10, "A2": 0.15, "B1": 0.22, "B2": 0.30}
# How far down the common-word list counts as "common" at each level.
COMMON_TO = {"A1": 2500, "A2": 4000, "B1": 6000, "B2": 8000}
WORD = re.compile(r"[^\W\d_]+(?:-[^\W\d_]+)*", re.UNICODE)


def espeak(word: str, voice: str):
    exe = shutil.which("espeak-ng") or shutil.which("espeak")
    if not exe:
        return None
    try:
        out = subprocess.run([exe, "-q", "--ipa", "-v", voice, "--", word],
                             capture_output=True, text=True, encoding="utf-8", timeout=10)
    except (OSError, subprocess.TimeoutExpired):
        return None
    if out.returncode or "(" in out.stdout:  # "(en)": it read the word as another language
        return None
    return units(out.stdout)


def units(ipa: str) -> list:
    """Split IPA into sounds, keeping combining marks (nasal tilde) and length attached."""
    result = []
    for ch in unicodedata.normalize("NFD", ipa.strip()):
        if ch in "ˈˌ-‿ \n":
            continue
        if result and (unicodedata.combining(ch) or ch in "ːʰʲʷ"):
            result[-1] += ch
        else:
            result.append(ch)
    return result


def one_sound_apart(a: list, b: list) -> bool:
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) == 1
    short, long_ = sorted((a, b), key=len)
    if len(long_) - len(short) != 1:
        return False
    return any(long_[:i] + long_[i + 1:] == short for i in range(len(long_)))


def common_words(pack_id: str) -> dict:
    path = packs_dir() / pack_id / "common-words.txt"
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError:
        return {}
    return {w: i for i, w in enumerate(x for x in lines if x and not x.startswith("#"))}


def norm(text: str) -> str:
    return " ".join(WORD.findall(unicodedata.normalize("NFC", text).lower()))


def check(ex: dict, pack_id: str, seen: set) -> list:
    problems = []
    level = str(ex.get("level", "")).rstrip("+")
    if level not in MAX_WORDS:
        return [f"level must be one of {', '.join(MAX_WORDS)}"]
    kind = ex.get("type")

    if kind == "sound_pair":
        pair = ex.get("pair") or []
        if len(pair) != 2 or not all(isinstance(w, str) and w.strip() for w in pair):
            return ["a sound pair needs two words"]
        a, b = pair
        sounds = load(pack_id, "sounds")["contrasts"]
        listed = any(sorted(pair) == sorted(p) for c in sounds for p in c["pairs"])
        voice = load(pack_id)["espeak_voice"]
        pa, pb = espeak(a, voice), espeak(b, voice)
        if pa is None or pb is None:
            if not listed:
                problems.append("cannot verify this pair (espeak-ng missing or unsure); use a pair from the language pack")
        elif pa == pb:
            problems.append(f"{a} and {b} sound the same: {''.join(pa)}")
        elif not one_sound_apart(pa, pb):
            problems.append(f"{a} [{''.join(pa)}] and {b} [{''.join(pb)}] differ by more than one sound")
        return problems

    if kind != "question":
        return ["type must be 'question' or 'sound_pair'"]
    prompt, answer = str(ex.get("prompt", "")), str(ex.get("answer", ""))
    text = str(ex.get("text", ""))
    if not prompt.strip():
        problems.append("prompt is empty")
    if not answer.strip():
        problems.append("answer record is empty")
    na, np_ = norm(answer), norm(prompt)
    if na and re.search(rf"(?:^| ){re.escape(na)}(?: |$)", np_) and not ex.get("choices"):
        problems.append("the prompt gives the answer away")
    choices = ex.get("choices") or []
    if choices:
        cleaned = [norm(str(c)) for c in choices]
        if len(set(cleaned)) != len(cleaned):
            problems.append("two choices are the same")
        if na not in cleaned:
            problems.append("the answer is not one of the choices")
    for s in re.split(r"[.!?…\n]+", text):
        n = len(WORD.findall(s))
        if n > MAX_WORDS[level]:
            problems.append(f"sentence of {n} words is too long for {level} (max {MAX_WORDS[level]})")
            break
    ranks = common_words(pack_id)
    words = [w for w in norm(text).split() if len(w) > 1]
    if ranks and len(words) >= 8:
        taught = set(norm(" ".join(ex.get("must_use", []))).split())
        parts = [p for w in words for p in w.split("-") if len(p) > 1]
        rare = sorted({p for p in parts if ranks.get(p, 10**9) >= COMMON_TO[level] and p not in taught})
        if len(rare) / len(set(parts)) > MAX_RARE[level]:
            problems.append(f"too many uncommon words for {level}: {', '.join(rare[:8])}")
    if fingerprint(ex) in seen:
        problems.append("this exercise was used recently")
    return problems


def fingerprint(ex: dict) -> str:
    return hashlib.sha256(norm(f"{ex.get('prompt', '')} {ex.get('text', '')} {ex.get('pair', '')}").encode()).hexdigest()[:16]


def main() -> int:
    force_utf8_io()
    remember = "--remember" in sys.argv[1:]
    try:
        data = json.load(sys.stdin)
    except ValueError as e:
        print(f"not valid JSON: {e}", file=sys.stderr)
        return 1
    items = data if isinstance(data, list) else [data]
    pack_id = active_pack()
    log = data_dir() / "used-exercises.txt"
    try:
        used = log.read_text(encoding="utf-8").split()
    except OSError:
        used = []
    results, passed = [], []
    for n, ex in enumerate(items, 1):
        problems = check(ex, pack_id, set(used)) if isinstance(ex, dict) else ["not an object"]
        results.append({"n": n, "ok": not problems, "problems": problems})
        if not problems:
            passed.append(fingerprint(ex))
    if remember and passed and log.parent.exists():
        log.write_text("\n".join((used + passed)[-500:]) + "\n", encoding="utf-8")
    print(json.dumps(results, ensure_ascii=False, indent=2))
    return 0 if all(r["ok"] for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
