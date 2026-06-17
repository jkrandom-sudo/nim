"""Nim — main menu and round loop."""
import random
import sys
from typing import Optional

import nim as nim_mod
import score as score_mod
import settings as settings_mod
from i18n import t
from sound import Sound


class QuitGame(Exception):
    pass


DIFFICULTY_BONUS = {"easy": 1, "normal": 2, "hard": 3}


def render_heaps(game: nim_mod.NimGame, lang: str) -> str:
    lines = [t(lang, "heaps_label")]
    for i, h in enumerate(game.heaps):
        dots = "●" * h if h > 0 else "—"
        lines.append(t(lang, "heap_row", index=i, dots=dots, size=h))
    return "\n".join(lines)


def play_round(s: dict, sound: Sound, input_func, output,
               rng=None) -> Optional[dict]:
    if rng is None:
        rng = random.Random()
    lang = s.get("lang", "zh")
    difficulty = s.get("difficulty", "normal")
    mode = s.get("mode", "normal")
    preset = s.get("preset", "small")
    heaps = nim_mod.HEAP_PRESETS.get(preset, nim_mod.DEFAULT_HEAPS)
    game = nim_mod.NimGame(heaps=heaps, mode=mode, starting_player=0)

    def write(msg: str = "") -> None:
        output.write(msg + "\n")

    while not game.is_over:
        write(render_heaps(game, lang))
        if game.current_player == 0:
            write(t(lang, "your_turn"))
            try:
                line = input_func(t(lang, "input_move"))
            except EOFError:
                raise QuitGame()
            cmd = line.strip().lower()
            if cmd == "q":
                return None
            parts = cmd.split()
            if len(parts) != 2:
                write(t(lang, "invalid_move", reason=cmd))
                sound.illegal()
                continue
            try:
                heap = int(parts[0])
                take = int(parts[1])
            except ValueError:
                write(t(lang, "invalid_move", reason=cmd))
                sound.illegal()
                continue
            try:
                game.make_move(heap, take)
            except nim_mod.NimError as e:
                write(t(lang, "invalid_move", reason=str(e)))
                sound.illegal()
                continue
            sound.take()
            write(t(lang, "you_took", heap=heap, take=take))
        else:
            write(t(lang, "ai_turn"))
            heap, take = nim_mod.choose_move(game.heaps, mode, difficulty,
                                              rng)
            game.make_move(heap, take)
            sound.take()
            write(t(lang, "ai_took", heap=heap, take=take))

    write(render_heaps(game, lang))
    moves = len(game.move_log)
    if game.winner == 0:
        score = (10 + max(0, 30 - moves)) * DIFFICULTY_BONUS.get(difficulty, 1)
        write(t(lang, "you_win", moves=moves, score=score))
        sound.win()
        return {"result": "win", "score": score, "mode": mode,
                "difficulty": difficulty, "moves": moves}
    write(t(lang, "you_lose", moves=moves))
    sound.lose()
    return {"result": "loss", "score": 0, "mode": mode,
            "difficulty": difficulty, "moves": moves}


def show_help(s: dict, input_func, output) -> None:
    lang = s.get("lang", "zh")
    output.write("\n=== " + t(lang, "help_title") + " ===\n")
    output.write(t(lang, "help_body") + "\n")
    try:
        input_func(t(lang, "press_enter"))
    except EOFError:
        pass


def show_scores(s: dict, input_func, output) -> None:
    lang = s.get("lang", "zh")
    scores = score_mod.load()
    output.write("\n=== " + t(lang, "scores_title") + " ===\n")
    if not scores:
        output.write(t(lang, "scores_empty") + "\n")
    else:
        for i, e in enumerate(scores, 1):
            mode_label = t(lang, f"mode_{e.get('mode', 'normal')}")
            output.write(t(
                lang, "scores_row",
                rank=i, name=e.get("name", "")[:12],
                score=e.get("score", 0),
                mode=mode_label,
            ) + "\n")
    try:
        input_func(t(lang, "press_enter"))
    except EOFError:
        pass


def settings_menu(s: dict, input_func, output) -> dict:
    while True:
        lang = s.get("lang", "zh")
        output.write("\n=== " + t(lang, "settings_title") + " ===\n")
        output.write(t(lang, "settings_lang",
                       value=t(lang, f"lang_{lang}")) + "\n")
        output.write(t(lang, "settings_sound",
                       value=t(lang, "on" if s.get("sound") else "off")) + "\n")
        output.write(t(lang, "settings_volume",
                       value=s.get("volume", 1)) + "\n")
        output.write(t(lang, "settings_difficulty",
                       value=t(lang, f"diff_{s.get('difficulty','normal')}"))
                     + "\n")
        output.write(t(lang, "settings_mode",
                       value=t(lang, f"mode_{s.get('mode','normal')}")) + "\n")
        output.write(t(lang, "settings_preset",
                       value=t(lang, f"preset_{s.get('preset','small')}"))
                     + "\n")
        output.write(t(lang, "settings_back") + "\n")
        try:
            choice = input_func(t(lang, "menu_choice")).strip().lower()
        except EOFError:
            break
        if choice == "1":
            settings_mod.cycle_lang(s)
        elif choice == "2":
            settings_mod.toggle_sound(s)
        elif choice == "3":
            settings_mod.cycle_volume(s)
        elif choice == "4":
            settings_mod.cycle_difficulty(s)
        elif choice == "5":
            settings_mod.cycle_mode(s)
        elif choice == "6":
            settings_mod.cycle_preset(s)
        elif choice == "b":
            break
        else:
            output.write(t(lang, "unknown", choice=choice) + "\n")
    settings_mod.save(s)
    return s


def main_menu(input_func=None, output=None, rng=None) -> None:
    if input_func is None:
        input_func = input
    if output is None:
        output = sys.stdout
    if rng is None:
        rng = random.Random()
    s = settings_mod.load()
    settings_mod.save(s)
    while True:
        lang = s.get("lang", "zh")
        output.write("\n=== " + t(lang, "title") + " ===\n")
        output.write(t(lang, "menu_play") + "\n")
        output.write(t(lang, "menu_help") + "\n")
        output.write(t(lang, "menu_scores") + "\n")
        output.write(t(lang, "menu_settings") + "\n")
        output.write(t(lang, "menu_quit") + "\n")
        try:
            choice = input_func(t(lang, "menu_choice")).strip().lower()
        except EOFError:
            output.write(t(lang, "bye") + "\n")
            return
        if choice == "q":
            output.write(t(lang, "bye") + "\n")
            return
        if choice == "p":
            sound = Sound(enabled=bool(s.get("sound", True)),
                          volume=int(s.get("volume", 1)),
                          output=output)
            try:
                result = play_round(s, sound, input_func, output, rng=rng)
            except QuitGame:
                output.write(t(lang, "bye") + "\n")
                return
            if result is None:
                continue
            try:
                name = input_func(t(lang, "name_prompt")).strip()
            except EOFError:
                name = ""
            if name and result["score"] > 0 and result["result"] == "win":
                score_mod.add(name, result["score"],
                              result["mode"], result["difficulty"])
        elif choice == "h":
            show_help(s, input_func, output)
        elif choice == "l":
            show_scores(s, input_func, output)
        elif choice == "s":
            settings_menu(s, input_func, output)
        else:
            output.write(t(lang, "unknown", choice=choice) + "\n")


if __name__ == "__main__":
    try:
        main_menu()
    except KeyboardInterrupt:
        print()
