# 尼姆游戏 / Nim

The classical mathematical game of Nim, in your terminal — pure Python
3 stdlib, bilingual zh/en UI, three AI difficulties (including a
provably-perfect XOR-based player), and **two rule variants**.

## 规则 / Rules

There are several heaps of objects. Two players take turns. On each
turn, a player must remove **one or more** objects from a single heap.

| Mode | Who wins |
| ---- | -------- |
| **Normal** (default) | The player who takes the LAST object wins. |
| **Misère** (悲剧)    | The player who takes the LAST object loses. |

That's the entire game — and yet it has a beautiful complete theory.

## 数学原理 / The math

A position's **Nim-value** is the bitwise XOR of all the heap sizes.

- In **normal** Nim, a position is losing for the side-to-move iff
  XOR == 0. From any non-zero-XOR position there is always a move that
  takes XOR back to zero (this is what the `hard` AI plays).
- In **misère** Nim, the strategy is the same as normal **except** when
  every non-empty heap has size 1, where parity rules apply. The hard
  AI handles both cases.

## 安装与运行 / Run

Python 3.8+, no external packages.

```bash
git clone https://github.com/jkrandom-sudo/nim.git
cd nim
python3 game.py
```

Pick `p` from the main menu to start.

## 操作 / Controls

In a round, on your turn:

- `<heap> <amount>` — take `amount` objects from heap `heap`. Heaps are
  numbered from `0`. E.g. `1 3` removes three from heap 1.
- `q` — abandon the round.

## 设置 / Settings

In the settings menu (`s`):

- Language (中文 / English)
- Sound on/off
- Volume (0–3 — uses the terminal bell `\a`)
- AI difficulty: **easy** (random) / **normal** (mixed) / **hard** (perfect)
- Mode: normal / misère
- Starting heaps: `small (3,4,5)`, `classic (1,3,5,7)`, or `large (5,7,9)`

Settings are persisted to `~/.nim_settings.json`.

## 难度 / Difficulty bonus

When you win, your score is `(10 + bonus_for_speed) × difficulty_bonus`,
with difficulty bonus 1× / 2× / 3× for easy / normal / hard.

The leaderboard (`~/.nim_scores.json`) keeps the top 10 winning runs.

## 文件 / Files

| File           | Purpose                                          |
| -------------- | ------------------------------------------------ |
| `game.py`      | Main menu, round loop, heap rendering            |
| `nim.py`       | Game state + AI (random / greedy / perfect)      |
| `i18n.py`      | Bilingual zh/en strings                          |
| `settings.py`  | Persistent settings                              |
| `score.py`     | Persistent leaderboard                           |
| `sound.py`     | Terminal-bell SFX                                |
| `tests/`       | 90 unit tests                                    |

## 测试 / Tests

```bash
python3 tests/run_tests.py
```

90 tests covering: heap mutation rules, win attribution under both
modes, XOR theory (normal + misère perfect-play), AI strategy choice
across difficulties, end-to-end "hard always wins from a winning
position" simulations, persistence, i18n parity, and the full menu loop.

## 策略 / Strategy

- Normal Nim from a non-zero-XOR position: take from any heap so the
  remaining XOR is zero. From `(3, 4, 5)`: XOR is 2; reduce the 3-heap
  to 1 (take 2). Now opponent is stuck.
- Misère Nim plays just like normal Nim until the moment when only
  size-0 and size-1 heaps remain — there, leave your opponent an **odd**
  number of size-1 heaps.

## 授权 / License

MIT.
