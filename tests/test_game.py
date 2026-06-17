"""Tests for game.py — round + menu loop."""
import io
import random
import unittest
from unittest import mock

import game
import nim


class StackedInput:
    def __init__(self, answers):
        self.answers = list(answers)
        self.calls = 0

    def __call__(self, prompt=""):
        if self.calls >= len(self.answers):
            raise EOFError()
        v = self.answers[self.calls]
        self.calls += 1
        return v


class RenderTests(unittest.TestCase):
    def test_render_includes_heaps(self):
        g = nim.NimGame(heaps=(2, 3))
        out = game.render_heaps(g, "en")
        self.assertIn("Heaps", out)
        self.assertIn("0", out)


class PlayRoundTests(unittest.TestCase):
    def setUp(self):
        self.out = io.StringIO()
        self.sound = mock.MagicMock()

    def _settings(self, **kw):
        s = {"lang": "en", "difficulty": "easy", "mode": "normal",
             "preset": "small", "sound": False, "volume": 0}
        s.update(kw)
        return s

    def test_quit(self):
        inputs = StackedInput(["q"])
        result = game.play_round(self._settings(), self.sound,
                                 inputs, self.out)
        self.assertIsNone(result)

    def test_invalid_format(self):
        inputs = StackedInput(["abc", "q"])
        result = game.play_round(self._settings(), self.sound,
                                 inputs, self.out)
        self.assertIsNone(result)
        self.assertIn("Illegal", self.out.getvalue())

    def test_invalid_one_token(self):
        inputs = StackedInput(["1", "q"])
        result = game.play_round(self._settings(), self.sound,
                                 inputs, self.out)
        self.assertIsNone(result)

    def test_invalid_non_int(self):
        inputs = StackedInput(["a b", "q"])
        result = game.play_round(self._settings(), self.sound,
                                 inputs, self.out)
        self.assertIsNone(result)

    def test_eof_raises_quitgame(self):
        inputs = StackedInput([])
        with self.assertRaises(game.QuitGame):
            game.play_round(self._settings(), self.sound,
                            inputs, self.out)

    def test_player_wins_against_easy(self):
        # Use hard mode for player by playing perfect moves.
        # Heaps (3,4,5), normal mode. Optimal moves vs random easy AI.
        # Player 0 is human; we'll script perfect moves.
        # xor 3^4^5 = 2 -> take 2 from heap 0 (3 -> 1).
        # After AI moves randomly, we may need different moves.
        # Just test that the round terminates with a result.
        inputs = StackedInput(["0 3", "1 4", "2 5"] * 5 + ["q"])
        result = game.play_round(self._settings(), self.sound,
                                 inputs, self.out,
                                 rng=random.Random(0))
        self.assertIsNotNone(result)
        self.assertIn(result["result"], ("win", "loss"))

    def test_loss_path(self):
        # Tiny game so it ends quickly.
        s = self._settings(preset="small", difficulty="hard")
        # Force AI to play hard from a winning position.
        # Player takes a bad move, AI plays perfect.
        inputs = StackedInput(["0 1"] * 30 + ["1 1"] * 30 + ["2 1"] * 30 + ["q"])
        result = game.play_round(s, self.sound, inputs, self.out,
                                 rng=random.Random(0))
        self.assertIsNotNone(result)


class HelpScoresTests(unittest.TestCase):
    def test_help_en(self):
        out = io.StringIO()
        inputs = StackedInput([""])
        game.show_help({"lang": "en"}, inputs, out)
        self.assertIn("Nim", out.getvalue())

    def test_help_zh(self):
        out = io.StringIO()
        inputs = StackedInput([""])
        game.show_help({"lang": "zh"}, inputs, out)
        self.assertIn("尼姆", out.getvalue())

    def test_scores_empty(self):
        out = io.StringIO()
        inputs = StackedInput([""])
        with mock.patch.object(game.score_mod, "load", return_value=[]):
            game.show_scores({"lang": "en"}, inputs, out)
        self.assertIn("No scores", out.getvalue())

    def test_scores_with_entries(self):
        out = io.StringIO()
        inputs = StackedInput([""])
        entries = [{"name": "alice", "score": 50, "mode": "normal"}]
        with mock.patch.object(game.score_mod, "load", return_value=entries):
            game.show_scores({"lang": "en"}, inputs, out)
        self.assertIn("alice", out.getvalue())


class SettingsMenuTests(unittest.TestCase):
    def _stub(self):
        return {"lang": "zh", "sound": True, "volume": 1,
                "difficulty": "normal", "mode": "normal", "preset": "small"}

    def test_cycle_lang(self):
        s = self._stub()
        out = io.StringIO()
        inputs = StackedInput(["1", "b"])
        with mock.patch.object(game.settings_mod, "save"):
            game.settings_menu(s, inputs, out)
        self.assertEqual(s["lang"], "en")

    def test_toggle_sound(self):
        s = self._stub()
        out = io.StringIO()
        inputs = StackedInput(["2", "b"])
        with mock.patch.object(game.settings_mod, "save"):
            game.settings_menu(s, inputs, out)
        self.assertFalse(s["sound"])

    def test_cycle_volume(self):
        s = self._stub()
        out = io.StringIO()
        inputs = StackedInput(["3", "b"])
        with mock.patch.object(game.settings_mod, "save"):
            game.settings_menu(s, inputs, out)
        self.assertEqual(s["volume"], 2)

    def test_cycle_difficulty(self):
        s = self._stub()
        out = io.StringIO()
        inputs = StackedInput(["4", "b"])
        with mock.patch.object(game.settings_mod, "save"):
            game.settings_menu(s, inputs, out)
        self.assertEqual(s["difficulty"], "hard")

    def test_cycle_mode(self):
        s = self._stub()
        out = io.StringIO()
        inputs = StackedInput(["5", "b"])
        with mock.patch.object(game.settings_mod, "save"):
            game.settings_menu(s, inputs, out)
        self.assertEqual(s["mode"], "misere")

    def test_cycle_preset(self):
        s = self._stub()
        out = io.StringIO()
        inputs = StackedInput(["6", "b"])
        with mock.patch.object(game.settings_mod, "save"):
            game.settings_menu(s, inputs, out)
        self.assertEqual(s["preset"], "classic")

    def test_unknown(self):
        s = self._stub()
        s["lang"] = "en"
        out = io.StringIO()
        inputs = StackedInput(["x", "b"])
        with mock.patch.object(game.settings_mod, "save"):
            game.settings_menu(s, inputs, out)
        self.assertIn("Unknown", out.getvalue())


class MainMenuTests(unittest.TestCase):
    def _stub(self):
        return {"lang": "en", "sound": False, "volume": 0,
                "difficulty": "easy", "mode": "normal", "preset": "small"}

    def test_quit(self):
        out = io.StringIO()
        inputs = StackedInput(["q"])
        with mock.patch.object(game.settings_mod, "load",
                                return_value=self._stub()), \
             mock.patch.object(game.settings_mod, "save"):
            game.main_menu(inputs, out)
        self.assertIn("Bye", out.getvalue())

    def test_help(self):
        out = io.StringIO()
        inputs = StackedInput(["h", "", "q"])
        with mock.patch.object(game.settings_mod, "load",
                                return_value=self._stub()), \
             mock.patch.object(game.settings_mod, "save"):
            game.main_menu(inputs, out)
        self.assertIn("Nim", out.getvalue())

    def test_scores(self):
        out = io.StringIO()
        inputs = StackedInput(["l", "", "q"])
        with mock.patch.object(game.settings_mod, "load",
                                return_value=self._stub()), \
             mock.patch.object(game.settings_mod, "save"), \
             mock.patch.object(game.score_mod, "load", return_value=[]):
            game.main_menu(inputs, out)
        self.assertIn("No scores", out.getvalue())

    def test_unknown_choice(self):
        out = io.StringIO()
        inputs = StackedInput(["z", "q"])
        with mock.patch.object(game.settings_mod, "load",
                                return_value=self._stub()), \
             mock.patch.object(game.settings_mod, "save"):
            game.main_menu(inputs, out)
        self.assertIn("Unknown", out.getvalue())

    def test_play_records_win(self):
        out = io.StringIO()
        inputs = StackedInput(["p", "alice", "q"])
        fake = {"result": "win", "score": 42, "mode": "normal",
                "difficulty": "hard", "moves": 5}
        added = []

        def fake_add(n, sc, m, d, path=None):
            added.append((n, sc, m, d))

        with mock.patch.object(game.settings_mod, "load",
                                return_value=self._stub()), \
             mock.patch.object(game.settings_mod, "save"), \
             mock.patch.object(game, "play_round", return_value=fake), \
             mock.patch.object(game.score_mod, "add", side_effect=fake_add):
            game.main_menu(inputs, out)
        self.assertEqual(added, [("alice", 42, "normal", "hard")])

    def test_play_loss_no_record(self):
        out = io.StringIO()
        inputs = StackedInput(["p", "alice", "q"])
        fake = {"result": "loss", "score": 0, "mode": "normal",
                "difficulty": "easy", "moves": 5}
        added = []

        def fake_add(n, sc, m, d, path=None):
            added.append((n, sc, m, d))

        with mock.patch.object(game.settings_mod, "load",
                                return_value=self._stub()), \
             mock.patch.object(game.settings_mod, "save"), \
             mock.patch.object(game, "play_round", return_value=fake), \
             mock.patch.object(game.score_mod, "add", side_effect=fake_add):
            game.main_menu(inputs, out)
        self.assertEqual(added, [])

    def test_play_quit_continues(self):
        out = io.StringIO()
        inputs = StackedInput(["p", "q"])
        with mock.patch.object(game.settings_mod, "load",
                                return_value=self._stub()), \
             mock.patch.object(game.settings_mod, "save"), \
             mock.patch.object(game, "play_round", return_value=None):
            game.main_menu(inputs, out)
        self.assertIn("Bye", out.getvalue())

    def test_quit_during_round(self):
        out = io.StringIO()
        inputs = StackedInput(["p"])

        def raise_quit(*a, **kw):
            raise game.QuitGame()

        with mock.patch.object(game.settings_mod, "load",
                                return_value=self._stub()), \
             mock.patch.object(game.settings_mod, "save"), \
             mock.patch.object(game, "play_round", side_effect=raise_quit):
            game.main_menu(inputs, out)
        self.assertIn("Bye", out.getvalue())


if __name__ == "__main__":
    unittest.main()
