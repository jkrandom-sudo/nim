"""Nim — core game logic.

Classical mathematical game:
  - There are several heaps (a.k.a. rows / piles) of objects.
  - Two players take turns. On a turn, a player must remove **one or
    more** objects from a single heap.
  - In **normal** play, the player who takes the LAST object wins.
  - In **misère** play, the player who takes the LAST object LOSES.

A position's **Nim-value** is the XOR of all heap sizes. In normal
play, a position with non-zero XOR is winning for the side to move
(perfect play takes XOR back to zero). The misère case differs only
when all non-empty heaps have size 1.
"""
import random
from typing import List, Optional, Tuple


class NimError(Exception):
    pass


MODES = ("normal", "misere")
DIFFICULTIES = ("easy", "normal", "hard")
DEFAULT_HEAPS = (3, 4, 5)
HEAP_PRESETS = {
    "small": (3, 4, 5),
    "classic": (1, 3, 5, 7),
    "large": (5, 7, 9),
}


class NimGame:
    def __init__(self, heaps: Tuple[int, ...] = DEFAULT_HEAPS,
                 mode: str = "normal",
                 starting_player: int = 0):
        if mode not in MODES:
            raise ValueError(f"bad mode {mode}")
        if not heaps:
            raise ValueError("need at least one heap")
        for h in heaps:
            if h < 0:
                raise ValueError(f"negative heap {h}")
        self.heaps: List[int] = list(heaps)
        self.mode: str = mode
        self.current_player: int = starting_player % 2
        self.winner: Optional[int] = None
        self.move_log: List[Tuple[int, int, int]] = []  # (player, heap, take)

    @property
    def is_over(self) -> bool:
        return self.winner is not None

    def total(self) -> int:
        return sum(self.heaps)

    def is_terminal(self) -> bool:
        return self.total() == 0

    def legal_moves(self) -> List[Tuple[int, int]]:
        out = []
        for i, h in enumerate(self.heaps):
            for k in range(1, h + 1):
                out.append((i, k))
        return out

    def make_move(self, heap: int, take: int) -> None:
        if self.is_over:
            raise NimError("game already over")
        if not (0 <= heap < len(self.heaps)):
            raise NimError(f"heap {heap} out of range")
        if take < 1:
            raise NimError("must take at least 1")
        if take > self.heaps[heap]:
            raise NimError(f"heap {heap} has only {self.heaps[heap]} left")
        self.heaps[heap] -= take
        self.move_log.append((self.current_player, heap, take))
        if self.is_terminal():
            # Whoever just moved took the last object.
            # Normal: that player wins; Misère: that player loses.
            if self.mode == "normal":
                self.winner = self.current_player
            else:
                self.winner = 1 - self.current_player
        else:
            self.current_player = 1 - self.current_player


def nim_xor(heaps) -> int:
    v = 0
    for h in heaps:
        v ^= int(h)
    return v


def perfect_move_normal(heaps) -> Optional[Tuple[int, int]]:
    """Return a winning move in normal Nim, or None if losing position."""
    x = nim_xor(heaps)
    if x == 0:
        return None
    for i, h in enumerate(heaps):
        target = h ^ x
        if target < h:
            return (i, h - target)
    return None


def perfect_move_misere(heaps) -> Optional[Tuple[int, int]]:
    """Return a winning move in misère Nim, or None if losing position."""
    big_heaps = [h for h in heaps if h > 1]
    if not big_heaps:
        # All remaining heaps are size 0 or 1. With k size-1 heaps,
        # the side to move WINS iff k is even (take one -> opponent has
        # odd count -> they end up taking the last). Position is LOSING
        # when k is odd or k == 0.
        ones = sum(1 for h in heaps if h == 1)
        if ones == 0 or ones % 2 == 1:
            return None
        for i, h in enumerate(heaps):
            if h == 1:
                return (i, 1)
        return None
    if len(big_heaps) == 1:
        # Reduce the single big heap to either 0 or 1 so the opponent
        # is left with an odd number of size-1 heaps.
        ones = sum(1 for h in heaps if h == 1)
        # Find that big heap's index
        for i, h in enumerate(heaps):
            if h > 1:
                # We choose to leave 0 or 1 in this heap.
                # Leave_count: 0 if (ones is odd) else 1.
                leave = 0 if ones % 2 == 1 else 1
                take = h - leave
                if take >= 1:
                    return (i, take)
        return None
    # Two or more big heaps -> use normal-Nim XOR strategy.
    return perfect_move_normal(heaps)


def choose_move(heaps, mode: str, difficulty: str,
                rng: Optional[random.Random] = None) -> Tuple[int, int]:
    if rng is None:
        rng = random.Random()
    legal = []
    for i, h in enumerate(heaps):
        for k in range(1, h + 1):
            legal.append((i, k))
    if not legal:
        raise NimError("no legal moves")
    if difficulty == "easy":
        return rng.choice(legal)
    if difficulty == "normal":
        # 50% perfect, 50% greedy "take 1 from largest" — beatable but not
        # trivial.
        if rng.random() < 0.5:
            move = (perfect_move_misere(heaps) if mode == "misere"
                    else perfect_move_normal(heaps))
            if move is not None:
                return move
        # Greedy fallback: take from the largest heap to keep it modest.
        idx = max(range(len(heaps)), key=lambda i: heaps[i])
        take = max(1, heaps[idx] // 2)
        return (idx, take)
    # hard: perfect play
    move = (perfect_move_misere(heaps) if mode == "misere"
            else perfect_move_normal(heaps))
    if move is not None:
        return move
    # Losing position — make smallest concession.
    return (legal[0][0], 1) if legal else legal[0]
