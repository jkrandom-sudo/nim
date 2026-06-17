"""Tests for core nim engine."""
import random
import unittest

import nim


class GameStateTests(unittest.TestCase):
    def test_initial_state(self):
        g = nim.NimGame()
        self.assertEqual(g.heaps, [3, 4, 5])
        self.assertEqual(g.mode, "normal")
        self.assertEqual(g.current_player, 0)
        self.assertIsNone(g.winner)
        self.assertEqual(g.total(), 12)
        self.assertFalse(g.is_terminal())
        self.assertFalse(g.is_over)

    def test_invalid_mode(self):
        with self.assertRaises(ValueError):
            nim.NimGame(mode="silly")

    def test_negative_heap(self):
        with self.assertRaises(ValueError):
            nim.NimGame(heaps=(3, -1, 5))

    def test_empty_heaps_list(self):
        with self.assertRaises(ValueError):
            nim.NimGame(heaps=())

    def test_starting_player(self):
        g = nim.NimGame(starting_player=1)
        self.assertEqual(g.current_player, 1)
        g2 = nim.NimGame(starting_player=3)
        self.assertEqual(g2.current_player, 1)

    def test_legal_moves_count(self):
        g = nim.NimGame(heaps=(2, 3))
        # heap 0 has 2 -> 2 moves, heap 1 has 3 -> 3 moves; total 5
        self.assertEqual(len(g.legal_moves()), 5)


class MoveTests(unittest.TestCase):
    def test_valid_move(self):
        g = nim.NimGame(heaps=(3, 4, 5))
        g.make_move(1, 2)
        self.assertEqual(g.heaps, [3, 2, 5])
        self.assertEqual(g.current_player, 1)
        self.assertEqual(g.move_log, [(0, 1, 2)])

    def test_take_too_many(self):
        g = nim.NimGame(heaps=(3,))
        with self.assertRaises(nim.NimError):
            g.make_move(0, 4)

    def test_take_zero(self):
        g = nim.NimGame()
        with self.assertRaises(nim.NimError):
            g.make_move(0, 0)

    def test_take_negative(self):
        g = nim.NimGame()
        with self.assertRaises(nim.NimError):
            g.make_move(0, -1)

    def test_bad_heap_index(self):
        g = nim.NimGame()
        with self.assertRaises(nim.NimError):
            g.make_move(99, 1)
        with self.assertRaises(nim.NimError):
            g.make_move(-1, 1)

    def test_move_after_over(self):
        g = nim.NimGame(heaps=(1,))
        g.make_move(0, 1)
        self.assertTrue(g.is_over)
        with self.assertRaises(nim.NimError):
            g.make_move(0, 1)


class WinTests(unittest.TestCase):
    def test_normal_last_takes_wins(self):
        g = nim.NimGame(heaps=(1,), mode="normal")
        # player 0 takes the last and wins
        g.make_move(0, 1)
        self.assertEqual(g.winner, 0)

    def test_misere_last_takes_loses(self):
        g = nim.NimGame(heaps=(1,), mode="misere")
        g.make_move(0, 1)
        self.assertEqual(g.winner, 1)

    def test_normal_full_game(self):
        g = nim.NimGame(heaps=(2, 1), mode="normal")
        g.make_move(0, 2)  # player 0 -> heaps (0,1)
        self.assertIsNone(g.winner)
        g.make_move(1, 1)  # player 1 takes last -> wins (normal)
        self.assertEqual(g.winner, 1)

    def test_misere_full_game(self):
        g = nim.NimGame(heaps=(2, 1), mode="misere")
        g.make_move(0, 2)
        g.make_move(1, 1)  # player 1 takes last -> loses (misère)
        self.assertEqual(g.winner, 0)


class XorTests(unittest.TestCase):
    def test_xor_basic(self):
        self.assertEqual(nim.nim_xor([3, 4, 5]), 3 ^ 4 ^ 5)
        self.assertEqual(nim.nim_xor([0]), 0)
        self.assertEqual(nim.nim_xor([7, 7]), 0)

    def test_perfect_normal_winning_pos(self):
        # Heaps (3, 4, 5): xor = 3^4^5 = 2. Take 2 from heap of size 3
        # to make it 1 -> 1^4^5 = 0.
        move = nim.perfect_move_normal([3, 4, 5])
        self.assertIsNotNone(move)
        i, k = move
        new_heaps = [3, 4, 5]
        new_heaps[i] -= k
        self.assertEqual(nim.nim_xor(new_heaps), 0)

    def test_perfect_normal_losing_pos(self):
        self.assertIsNone(nim.perfect_move_normal([3, 5, 6]))  # xor 0
        self.assertIsNone(nim.perfect_move_normal([0]))

    def test_perfect_misere_two_heaps_size_one(self):
        # [1,1]: take one, leaves [1] (losing for opponent). WINNING.
        move = nim.perfect_move_misere([1, 1])
        self.assertIsNotNone(move)

    def test_perfect_misere_three_heaps_size_one(self):
        # [1,1,1]: take one, leaves [1,1] (winning for opponent). LOSING.
        self.assertIsNone(nim.perfect_move_misere([1, 1, 1]))

    def test_perfect_misere_single_one(self):
        # [1]: must take, last takes loses -> LOSING.
        self.assertIsNone(nim.perfect_move_misere([1]))

    def test_perfect_misere_one_big_heap(self):
        # [5]: misère winning -> reduce to 1 (leave odd 1s for opponent)
        move = nim.perfect_move_misere([5])
        self.assertEqual(move, (0, 4))  # take 4 -> leaves [1]

    def test_perfect_misere_one_big_heap_with_ones(self):
        # [5, 1]: ones count = 1 (odd). Reduce big heap to 0.
        move = nim.perfect_move_misere([5, 1])
        self.assertEqual(move, (0, 5))

    def test_perfect_misere_two_big_heaps_uses_normal(self):
        # [3, 4]: xor = 7 != 0. Use normal-Nim move.
        move = nim.perfect_move_misere([3, 4])
        self.assertIsNotNone(move)
        i, k = move
        new = [3, 4]
        new[i] -= k
        self.assertEqual(nim.nim_xor(new), 0)


class ChooseMoveTests(unittest.TestCase):
    def test_easy_returns_legal(self):
        rng = random.Random(0)
        for _ in range(20):
            move = nim.choose_move([3, 4, 5], "normal", "easy", rng)
            i, k = move
            self.assertTrue(0 <= i < 3)
            self.assertTrue(1 <= k <= [3, 4, 5][i])

    def test_hard_normal_winning(self):
        # Hard AI in normal mode from xor!=0 picks perfect move.
        move = nim.choose_move([3, 4, 5], "normal", "hard", random.Random(0))
        i, k = move
        new = [3, 4, 5]
        new[i] -= k
        self.assertEqual(nim.nim_xor(new), 0)

    def test_hard_misere_winning(self):
        # [5]: hard misère -> (0, 4)
        move = nim.choose_move([5], "misere", "hard", random.Random(0))
        self.assertEqual(move, (0, 4))

    def test_normal_returns_legal(self):
        rng = random.Random(1)
        for _ in range(20):
            move = nim.choose_move([3, 4, 5], "normal", "normal", rng)
            i, k = move
            self.assertTrue(0 <= i < 3)
            self.assertTrue(1 <= k <= [3, 4, 5][i])

    def test_no_legal_raises(self):
        with self.assertRaises(nim.NimError):
            nim.choose_move([0, 0], "normal", "easy", random.Random(0))


class FullGameSimulationTests(unittest.TestCase):
    def test_hard_vs_random_in_normal(self):
        """Hard AI should always win normal Nim from a winning position."""
        wins = 0
        for seed in range(10):
            rng = random.Random(seed)
            g = nim.NimGame(heaps=(3, 4, 5), mode="normal")
            # Hard AI is player 0 (xor 3^4^5=2 != 0 -> winning).
            while not g.is_over:
                if g.current_player == 0:
                    h, k = nim.choose_move(g.heaps, "normal", "hard", rng)
                else:
                    legal = g.legal_moves()
                    h, k = rng.choice(legal)
                g.make_move(h, k)
            if g.winner == 0:
                wins += 1
        self.assertEqual(wins, 10)

    def test_hard_vs_random_in_misere(self):
        wins = 0
        for seed in range(10):
            rng = random.Random(seed)
            g = nim.NimGame(heaps=(3, 4, 5), mode="misere")
            while not g.is_over:
                if g.current_player == 0:
                    h, k = nim.choose_move(g.heaps, "misere", "hard", rng)
                else:
                    legal = g.legal_moves()
                    h, k = rng.choice(legal)
                g.make_move(h, k)
            if g.winner == 0:
                wins += 1
        self.assertEqual(wins, 10)


if __name__ == "__main__":
    unittest.main()
