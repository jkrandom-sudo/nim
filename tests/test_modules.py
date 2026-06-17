"""Tests for i18n / settings / score / sound."""
import io
import json
import os
import tempfile
import unittest
from pathlib import Path

import i18n
import score
import settings
import sound


class I18nTests(unittest.TestCase):
    def test_basic(self):
        self.assertIn("Nim", i18n.t("en", "title"))
        self.assertIn("尼姆", i18n.t("zh", "title"))

    def test_format(self):
        s = i18n.t("en", "ai_took", heap=2, take=3)
        self.assertIn("2", s)
        self.assertIn("3", s)

    def test_unknown_key(self):
        self.assertEqual(i18n.t("en", "doesnotexist"), "doesnotexist")

    def test_unknown_lang(self):
        self.assertTrue(isinstance(i18n.t("xx", "title"), str))

    def test_format_missing_kwarg(self):
        s = i18n.t("en", "ai_took")
        self.assertTrue(isinstance(s, str))

    def test_parity(self):
        zh = set(i18n.STRINGS["zh"].keys())
        en = set(i18n.STRINGS["en"].keys())
        self.assertEqual(zh, en, f"missing: zh-en={zh-en} en-zh={en-zh}")


class SettingsTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".json")
        self.tmp.close()
        self.path = Path(self.tmp.name)
        os.unlink(self.path)

    def tearDown(self):
        if self.path.exists():
            os.unlink(self.path)

    def test_defaults(self):
        s = settings.load(self.path)
        self.assertEqual(s["lang"], "zh")
        self.assertEqual(s["mode"], "normal")
        self.assertEqual(s["preset"], "small")

    def test_round_trip(self):
        s = settings.load(self.path)
        s["mode"] = "misere"
        settings.save(s, self.path)
        s2 = settings.load(self.path)
        self.assertEqual(s2["mode"], "misere")

    def test_invalid_mode(self):
        with open(self.path, "w") as f:
            json.dump({"mode": "silly"}, f)
        s = settings.load(self.path)
        self.assertEqual(s["mode"], "normal")

    def test_invalid_preset(self):
        with open(self.path, "w") as f:
            json.dump({"preset": "huge"}, f)
        s = settings.load(self.path)
        self.assertEqual(s["preset"], "small")

    def test_invalid_lang(self):
        with open(self.path, "w") as f:
            json.dump({"lang": "fr"}, f)
        s = settings.load(self.path)
        self.assertEqual(s["lang"], "zh")

    def test_invalid_volume(self):
        with open(self.path, "w") as f:
            json.dump({"volume": 99}, f)
        s = settings.load(self.path)
        self.assertEqual(s["volume"], 1)

    def test_corrupt(self):
        with open(self.path, "w") as f:
            f.write("garbage")
        s = settings.load(self.path)
        self.assertEqual(s["lang"], "zh")

    def test_cycle_lang(self):
        s = {"lang": "zh"}
        settings.cycle_lang(s)
        self.assertEqual(s["lang"], "en")

    def test_toggle_sound(self):
        s = {"sound": True}
        settings.toggle_sound(s)
        self.assertFalse(s["sound"])

    def test_cycle_volume(self):
        s = {"volume": 3}
        settings.cycle_volume(s)
        self.assertEqual(s["volume"], 0)

    def test_cycle_difficulty(self):
        s = {"difficulty": "easy"}
        settings.cycle_difficulty(s)
        self.assertEqual(s["difficulty"], "normal")
        settings.cycle_difficulty(s)
        self.assertEqual(s["difficulty"], "hard")
        settings.cycle_difficulty(s)
        self.assertEqual(s["difficulty"], "easy")

    def test_cycle_mode(self):
        s = {"mode": "normal"}
        settings.cycle_mode(s)
        self.assertEqual(s["mode"], "misere")
        settings.cycle_mode(s)
        self.assertEqual(s["mode"], "normal")

    def test_cycle_preset(self):
        s = {"preset": "small"}
        settings.cycle_preset(s)
        self.assertEqual(s["preset"], "classic")
        settings.cycle_preset(s)
        self.assertEqual(s["preset"], "large")
        settings.cycle_preset(s)
        self.assertEqual(s["preset"], "small")


class ScoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".json")
        self.tmp.close()
        self.path = Path(self.tmp.name)
        os.unlink(self.path)

    def tearDown(self):
        if self.path.exists():
            os.unlink(self.path)

    def test_load_missing(self):
        self.assertEqual(score.load(self.path), [])

    def test_add_sorts(self):
        score.add("a", 50, "normal", "hard", self.path)
        score.add("b", 70, "misere", "hard", self.path)
        scores = score.load(self.path)
        self.assertEqual(scores[0]["name"], "b")

    def test_top_10(self):
        for i in range(15):
            score.add(f"p{i}", i, "normal", "easy", self.path)
        self.assertEqual(len(score.load(self.path)), 10)

    def test_anon(self):
        score.add("", 5, "normal", "easy", self.path)
        self.assertEqual(score.load(self.path)[0]["name"], "anon")

    def test_truncate(self):
        score.add("a" * 50, 5, "normal", "easy", self.path)
        self.assertEqual(len(score.load(self.path)[0]["name"]), 12)

    def test_corrupt(self):
        with open(self.path, "w") as f:
            f.write("garbage")
        self.assertEqual(score.load(self.path), [])


class SoundTests(unittest.TestCase):
    def test_disabled(self):
        out = io.StringIO()
        snd = sound.Sound(enabled=False, volume=3, output=out)
        snd.take(); snd.win(); snd.lose(); snd.illegal()
        self.assertEqual(out.getvalue(), "")

    def test_zero_volume(self):
        out = io.StringIO()
        snd = sound.Sound(enabled=True, volume=0, output=out)
        snd.take()
        self.assertEqual(out.getvalue(), "")

    def test_volume_scales(self):
        out = io.StringIO()
        snd = sound.Sound(enabled=True, volume=2, output=out)
        snd.take()
        self.assertEqual(out.getvalue(), "\a\a")

    def test_volume_clamped(self):
        out = io.StringIO()
        snd = sound.Sound(enabled=True, volume=99, output=out)
        snd.take()
        self.assertEqual(len(out.getvalue()), 3)

    def test_negative_volume(self):
        out = io.StringIO()
        snd = sound.Sound(enabled=True, volume=-5, output=out)
        snd.take()
        self.assertEqual(out.getvalue(), "")

    def test_win_louder(self):
        out = io.StringIO()
        snd = sound.Sound(enabled=True, volume=1, output=out)
        snd.win()
        self.assertEqual(out.getvalue(), "\a\a\a")


if __name__ == "__main__":
    unittest.main()
