"""Tests for what Fluent Voice adds to Fluent."""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import check_exercise  # noqa: E402
import pack  # noqa: E402
import plan  # noqa: E402

HOURS = {"A1": 120, "A2": 140, "B1": 150, "B2": 200}
BLOCK = {"v": 1, "id": "voice-1", "kind": "voice", "date": "2027-01-04", "minutes": 12, "topic": "health",
         "turns": 10, "clear_turns": 7,
         "fixes": [{"said": "j'ai allé", "better": "je suis allé", "why": "movement", "pattern": "past_with_be"}],
         "phrases": [{"phrase": "prendre rendez-vous", "meaning": "make an appointment"}],
         "sounds": [{"sound_id": "y_u", "heard_as": "rue came through as roue"}]}


class Home(unittest.TestCase):
    def setUp(self):
        self.home = Path(tempfile.mkdtemp(prefix="fluent-voice-"))
        self.env = {k: v for k, v in os.environ.items() if k not in ("FLUENT_DATA_DIR", "CLAUDE_PLUGIN_ROOT")}
        self.env["FLUENT_VOICE_HOME"] = str(self.home)
        self.data = self.home / "fr-FR"

    def tearDown(self):
        shutil.rmtree(self.home, ignore_errors=True)

    def run_script(self, name, *args, stdin=""):
        return subprocess.run([sys.executable, str(ROOT / "scripts" / name), *args], input=stdin,
                              capture_output=True, text=True, encoding="utf-8", env=self.env)

    def set_up_learner(self, *args, **over):
        a = {"name": "Zoé", "pack": "fr-FR", "current_level": "A1+", "target_level": "B2",
             "daily_minutes": 60, "days_per_week": 7, "languages": ["English"], **over}
        return self.run_script("setup_profile.py", *args, stdin=json.dumps(a))

    def load(self, name):
        return json.loads((self.data / f"{name}.json").read_text(encoding="utf-8"))


class PlanTest(unittest.TestCase):
    def build(self, *a, **k):
        return plan.build(*a, HOURS, today=date(2027, 1, 1), **k)

    def test_between_a1_and_a2_to_b2(self):
        p = self.build("A1+", "B2", 60, 7)
        self.assertEqual(p["hours"], 420)
        self.assertEqual([s["to"] for s in p["stages"]], ["A2", "B1", "B2"])
        self.assertEqual(p["stages"][-1]["done_by"], p["finish"])

    def test_impossible_deadline_gives_options(self):
        p = self.build("A1+", "B2", 60, 7, deadline="2027-07-01")
        self.assertFalse(p["fits"])
        self.assertEqual(p["options"]["level_reachable_by_deadline"], "A2")
        self.assertGreater(p["options"]["minutes_per_day_needed"], 60)

    def test_bad_requests_are_refused(self):
        for a in (("B2", "B1", 60, 7), ("A1", "C1", 60, 7), ("A9", "B1", 60, 7), ("A1", "B1", 2, 7), ("A1", "B1+", 60, 7)):
            with self.assertRaises(ValueError, msg=a):
                self.build(*a)


class SetupAndImportTest(Home):
    def test_setup_then_import_a_phone_session(self):
        r = self.set_up_learner()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.load("learner-profile")["learner"]["name"], "Zoé")
        text = "Voici le bilan.\n```fluent-session\n" + json.dumps(BLOCK) + "\n```"
        r = self.run_script("import_session.py", stdin=text)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("past_with_be", self.load("mistakes-db")["error_patterns"])
        self.assertIn("phrase_prendre_rendez_vous", self.load("spaced-repetition")["items"])
        sound = self.load("pronunciation-db")["sounds"]["y_u"]
        self.assertEqual(sound["say"]["tries"], 0, "a suspect must not count as an attempt")
        self.assertEqual(len(sound["suspects"]), 1)
        # Same block again: nothing is counted twice.
        r = self.run_script("import_session.py", stdin=text)
        self.assertIn("Already imported", r.stdout)
        self.assertEqual(self.load("learner-profile")["total_sessions"], 1)

    def test_setup_does_not_overwrite(self):
        self.set_up_learner()
        self.assertEqual(self.set_up_learner(name="Other").returncode, 1)
        self.assertEqual(self.load("learner-profile")["learner"]["name"], "Zoé")
        self.assertEqual(self.set_up_learner("--reset", name="Other").returncode, 0)
        self.assertTrue(list((self.data / ".backups").glob("pre-reset-*")))

    def test_test_pack_cannot_be_chosen(self):
        self.assertEqual(self.set_up_learner(pack="es-ES").returncode, 1)
        self.assertEqual(self.run_script("pack.py", "use", "es-ES").returncode, 1)

    def test_import_refuses_junk(self):
        self.set_up_learner()
        for bad in ("hello", "[]", '{"v": 2}', '{"v": 1, "kind": "delete"}'):
            self.assertEqual(self.run_script("import_session.py", stdin=bad).returncode, 1, bad)
        self.assertEqual(self.load("learner-profile")["total_sessions"], 0)

    def test_odd_values_are_contained(self):
        self.set_up_learner()
        odd = dict(BLOCK, id="x", turns="many", clear_turns=999, minutes=-5, fixes="no", phrases=[1, {"phrase": "a" * 999}],
                   sounds=[{"sound_id": "../../etc", "listen_tries": 5, "listen_correct": 50}])
        r = self.run_script("import_session.py", stdin=json.dumps(odd))
        self.assertEqual(r.returncode, 0, r.stderr)
        sounds = self.load("pronunciation-db")["sounds"]
        self.assertEqual(sounds["etc"]["listen"], {"tries": 5, "correct": 5})

    def test_mastery_can_fall_and_unknown_reviews_are_reported(self):
        self.set_up_learner()
        for i in range(1, 7):
            good = i <= 4
            r = self.run_script("update-db.py", stdin=json.dumps({
                "session_id": f"session-{i:03d}", "date": "2027-01-04",
                "skill_scores": {"speaking": {"exercises": 10, "correct": 9 if good else 0, "time_minutes": 5}},
                "review_results": [{"item_id": "nope", "quality": 3}]}))
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("nope", r.stderr)
            level = self.load("mastery-db")["skills"]["speaking"]["mastery_level"]
            best = max(best, level) if i > 1 else level
        self.assertLess(level, best)


class PackTest(unittest.TestCase):
    def test_all_packs_are_complete(self):
        for pid in pack.available():
            self.assertEqual(pack.check(pid), [], pid)

    def test_every_topic_covers_every_level(self):
        for t in pack.load("fr-FR", "topics")["topics"]:
            self.assertEqual([s["level"] for s in t["scenarios"]], ["A1", "A2", "B1", "B2"], t["id"])

    def test_hints_and_order_point_to_real_sounds(self):
        ids = {c["id"] for c in pack.load("fr-FR", "sounds")["contrasts"]}
        self.assertEqual(set(pack.load("fr-FR", "sounds")["default_order"]), ids)
        for lang, sounds in pack.load("fr-FR")["first_language_hints"].items():
            if lang != "_note":
                self.assertLessEqual(set(sounds), ids, lang)

    @unittest.skipUnless(shutil.which("espeak-ng"), "espeak-ng not installed")
    def test_pairs_are_one_sound_apart(self):
        for pid in pack.available():
            voice = pack.load(pid)["espeak_voice"]
            for c in pack.load(pid, "sounds")["contrasts"]:
                if c["kind"] == "say_only":
                    continue
                for a, b in c["pairs"]:
                    pa, pb = check_exercise.espeak(a, voice), check_exercise.espeak(b, voice)
                    self.assertTrue(pa and pb and check_exercise.one_sound_apart(pa, pb), f"{pid} {a}/{b}: {pa} {pb}")

    def test_core_names_no_language(self):
        names = re.compile(r"\b(french|français|dutch|spanish|español|german|deutsch)\b", re.I)
        files = [*ROOT.glob("scripts/*"), *ROOT.glob("lab/*"), *ROOT.glob("references/*.md"), *ROOT.glob("skills/*/SKILL.md")]
        for f in files:
            # The guard comes from Fluent; its sample messages mention a language.
            if not f.is_file() or f.name == "answer-leak-guard.py":
                continue
            text = f.read_text(encoding="utf-8")
            if f.name == "SKILL.md":  # descriptions may name it: that is how people find the skill
                text = text.split("---", 2)[2]
            hits = [line for line in text.splitlines() if names.search(line)]
            self.assertEqual(hits, [], f"{f.relative_to(ROOT)} names a language")


class GateTest(unittest.TestCase):
    def problems(self, **ex):
        return " ".join(check_exercise.check({"type": "question", "level": "A2", **ex}, "fr-FR", set()))

    def test_leaked_answer(self):
        self.assertIn("gives the answer away", self.problems(prompt="Le loyer est cher. Que paie-t-on ?", answer="le loyer"))

    def test_choices(self):
        self.assertIn("not one of the choices", self.problems(prompt="Où ?", answer="ici", choices=["là", "loin"]))
        self.assertEqual("", self.problems(prompt="Où ?", answer="ici", choices=["ici", "loin"]))

    def test_too_long_for_level(self):
        self.assertIn("too long", self.problems(prompt="Quoi ?", answer="x", text="le chat " * 20))

    def test_listed_pairs_pass_without_espeak(self):
        real, check_exercise.espeak = check_exercise.espeak, lambda *a: None
        try:
            self.assertEqual([], check_exercise.check({"type": "sound_pair", "level": "A1", "pair": ["rue", "roue"]}, "fr-FR", set()))
            self.assertTrue(check_exercise.check({"type": "sound_pair", "level": "A1", "pair": ["chat", "chien"]}, "fr-FR", set()))
        finally:
            check_exercise.espeak = real


class HookTest(Home):
    def test_hooks_are_silent_before_setup(self):
        for name in ("session-start.py", "session-end.py"):
            r = self.run_script(name, stdin="{}")
            self.assertEqual((r.returncode, r.stdout, r.stderr), (0, "", ""), name)
        self.assertEqual(list(self.home.iterdir()), [])

    def test_every_hook_script_exists(self):
        text = (ROOT / "hooks" / "hooks.json").read_text(encoding="utf-8")
        for name in re.findall(r"\$\{CLAUDE_PLUGIN_ROOT\}/([\w./-]+)", text):
            self.assertTrue((ROOT / name).is_file(), name)

    def test_paths_in_skills_exist(self):
        for f in [*ROOT.glob("skills/*/SKILL.md"), *ROOT.glob("references/*.md")]:
            for name in re.findall(r"\$\{CLAUDE_PLUGIN_ROOT\}/([\w./-]+\w)", f.read_text(encoding="utf-8")):
                self.assertTrue((ROOT / name).exists(), f"{f.name}: {name}")


class LabTest(unittest.TestCase):
    def test_only_lab_and_packs_are_served(self):
        import sound_lab
        self.assertIsNotNone(sound_lab.allowed_file("/lab/"))
        self.assertIsNotNone(sound_lab.allowed_file("/packs/fr-FR/sounds.json"))
        for bad in ("/scripts/plan.py", "/../../etc/passwd", "/lab/../README.md", "/.claude-plugin/plugin.json", "/packs/%2e%2e/.claude-plugin/plugin.json"):
            self.assertIsNone(sound_lab.allowed_file(bad), bad)


if __name__ == "__main__":
    unittest.main()
