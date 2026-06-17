"""Bilingual strings."""

STRINGS = {
    "zh": {
        "title": "尼姆游戏 / Nim",
        "menu_play": "p) 开始游戏",
        "menu_help": "h) 帮助",
        "menu_scores": "l) 排行榜",
        "menu_settings": "s) 设置",
        "menu_quit": "q) 退出",
        "menu_choice": "请选择 > ",
        "bye": "再见!",
        "unknown": "未知选项: {choice}",
        "help_title": "帮助",
        "help_body": (
            "尼姆游戏 (Nim): 经典数学博弈。\n"
            "规则:\n"
            "  - 桌上有若干堆物品 (默认 3 堆: 3, 4, 5 个)。\n"
            "  - 双方轮流操作。每次必须从某一堆中取走 ≥1 个。\n"
            "  - **普通模式**: 取走最后一个物品的玩家 **获胜**。\n"
            "  - **悲剧模式 (misère)**: 取走最后一个物品的玩家 **失败**。\n"
            "操作:\n"
            "  - 输入两个数字: 堆号 数量, 例如 \"2 3\" 表示从第 2 堆取 3 个。\n"
            "  - q = 放弃本局\n"
            "策略提示:\n"
            "  位置的 \"Nim 值\" 是各堆大小的异或。普通模式下对手为 0 异或时\n"
            "  必胜; 你的目标是让走完后的异或值为 0。\n"
        ),
        "press_enter": "按回车继续...",
        "settings_title": "设置",
        "settings_lang": "1) 语言: {value}",
        "settings_sound": "2) 声音: {value}",
        "settings_volume": "3) 音量: {value}",
        "settings_difficulty": "4) AI 难度: {value}",
        "settings_mode": "5) 规则: {value}",
        "settings_preset": "6) 起始堆: {value}",
        "settings_back": "b) 返回",
        "scores_title": "排行榜 (Top 10)",
        "scores_empty": "暂无成绩",
        "scores_row": "{rank:>2}. {name:<12} {score:>4} 分  {mode}",
        "name_prompt": "姓名(空= 不保存): ",
        "you_label": "你",
        "ai_label": "AI",
        "your_turn": ">>> 你的回合 <<<",
        "ai_turn": ">>> AI 回合 <<<",
        "input_move": "选择 (堆号 数量, q=退出) > ",
        "you_took": "你从第 {heap} 堆取走 {take} 个。",
        "ai_took": "AI 从第 {heap} 堆取走 {take} 个。",
        "heaps_label": "当前堆:",
        "heap_row": "  堆 {index}: {dots} ({size})",
        "you_win": "胜! 用 {moves} 步, 难度奖励后得 {score} 分。",
        "you_lose": "AI 胜! 共 {moves} 步。",
        "invalid_move": "非法走法: {reason}",
        "diff_easy": "简单",
        "diff_normal": "普通",
        "diff_hard": "困难",
        "mode_normal": "普通 (取最后获胜)",
        "mode_misere": "悲剧 (取最后失败)",
        "preset_small": "小 (3,4,5)",
        "preset_classic": "经典 (1,3,5,7)",
        "preset_large": "大 (5,7,9)",
        "lang_zh": "中文",
        "lang_en": "英文",
        "on": "开",
        "off": "关",
    },
    "en": {
        "title": "Nim",
        "menu_play": "p) Play",
        "menu_help": "h) Help",
        "menu_scores": "l) Leaderboard",
        "menu_settings": "s) Settings",
        "menu_quit": "q) Quit",
        "menu_choice": "Choose > ",
        "bye": "Bye!",
        "unknown": "Unknown option: {choice}",
        "help_title": "Help",
        "help_body": (
            "Nim: a classical mathematical game.\n"
            "Rules:\n"
            "  - Several heaps of objects (default 3 heaps: 3, 4, 5).\n"
            "  - Players alternate. Each turn, take >= 1 object from a\n"
            "    single heap.\n"
            "  - **Normal**: the player taking the LAST object WINS.\n"
            "  - **Misère**: the player taking the LAST object LOSES.\n"
            "Commands:\n"
            "  - Two numbers: heap_index amount. E.g. '2 3' takes three\n"
            "    from heap 2.\n"
            "  - q = quit round\n"
            "Strategy hint:\n"
            "  The Nim-value of a position is the XOR of the heap sizes.\n"
            "  In normal play, leaving your opponent with XOR=0 is a\n"
            "  forced win.\n"
        ),
        "press_enter": "Press Enter to continue...",
        "settings_title": "Settings",
        "settings_lang": "1) Language: {value}",
        "settings_sound": "2) Sound: {value}",
        "settings_volume": "3) Volume: {value}",
        "settings_difficulty": "4) AI difficulty: {value}",
        "settings_mode": "5) Mode: {value}",
        "settings_preset": "6) Starting heaps: {value}",
        "settings_back": "b) Back",
        "scores_title": "Leaderboard (Top 10)",
        "scores_empty": "No scores yet",
        "scores_row": "{rank:>2}. {name:<12} {score:>4} pts  {mode}",
        "name_prompt": "Name (empty = skip save): ",
        "you_label": "You",
        "ai_label": "AI",
        "your_turn": ">>> Your turn <<<",
        "ai_turn": ">>> AI turn <<<",
        "input_move": "Move (heap amount, q=quit) > ",
        "you_took": "You took {take} from heap {heap}.",
        "ai_took": "AI took {take} from heap {heap}.",
        "heaps_label": "Heaps:",
        "heap_row": "  Heap {index}: {dots} ({size})",
        "you_win": "You win! In {moves} moves, score {score} after bonus.",
        "you_lose": "AI wins after {moves} moves.",
        "invalid_move": "Illegal move: {reason}",
        "diff_easy": "easy",
        "diff_normal": "normal",
        "diff_hard": "hard",
        "mode_normal": "normal (last takes wins)",
        "mode_misere": "misère (last takes loses)",
        "preset_small": "small (3,4,5)",
        "preset_classic": "classic (1,3,5,7)",
        "preset_large": "large (5,7,9)",
        "lang_zh": "Chinese",
        "lang_en": "English",
        "on": "on",
        "off": "off",
    },
}


def t(lang: str, key: str, **kwargs) -> str:
    table = STRINGS.get(lang) or STRINGS["en"]
    s = table.get(key)
    if s is None:
        s = STRINGS["en"].get(key, key)
    if kwargs:
        try:
            return s.format(**kwargs)
        except Exception:
            return s
    return s
