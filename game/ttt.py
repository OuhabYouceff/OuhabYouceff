#!/usr/bin/env python3
"""Tic-tac-toe on the profile README, played through GitHub issues.

An issue titled ``ttt|move|<1-9>`` plays that square. The human plays X,
the AI plays O and never loses (minimax). The script reads ISSUE_TITLE and
ISSUE_AUTHOR from the environment, updates game/state.json and the README
between the TTT markers, and writes the reply for the issue to COMMENT_FILE.
"""

import json
import os
import random
import re
from functools import lru_cache
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
STATE_FILE = ROOT / "game" / "state.json"
README = ROOT / "README.md"
REPO = os.environ.get("GITHUB_REPOSITORY", "OuhabYouceff/OuhabYouceff")
PROFILE = f"https://github.com/{REPO.split('/')[0]}"
START, END = "<!-- TTT:START -->", "<!-- TTT:END -->"

LINES = ((0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6))
NUMBERS = ["1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣", "6️⃣", "7️⃣", "8️⃣", "9️⃣"]
SYMBOL = {"X": "❌", "O": "⭕"}

AI_MOVE = [
    "I took square {n}. Your move.",
    "Square {n}. Bold of you to keep going.",
    "I played {n}. Don't worry, nobody has beaten me yet.",
    "{n}. I calculated every possible future. You lose in most of them.",
    "I played {n}. Take your time, I'm a computer, I have all day.",
]
AI_WINS = [
    "I won. Again. 🤖 A fresh board is up if you want revenge.",
    "Three in a row. Thanks for playing, human. New board is ready.",
    "GG. I'd say it was close, but I can't lie. New board is up.",
]
DRAW = [
    "Draw. 🤝 Honestly, that's the best a human can do against me.",
    "A draw! You're officially as good as a few lines of Python.",
]
HUMAN_WINS = "You WON?! That's not supposed to happen. 🚨 Opening an investigation."
TAKEN = "Square {n} is already taken. Nice try 😏 Pick an empty one."
UNKNOWN = "I didn't get that move. Click a number on the board to play."
REFRESH = f"\n\n[Back to the board]({PROFILE}) (refresh the page if it hasn't changed yet)."


def new_state():
    return {
        "board": [""] * 9,
        "players": [],
        "score": {"humans": 0, "ai": 0, "draws": 0},
        "recent": [],
        "last_game": None,
    }


def winner(board):
    for a, b, c in LINES:
        if board[a] and board[a] == board[b] == board[c]:
            return board[a]
    return None


@lru_cache(maxsize=None)
def score(board, turn):
    """Minimax score from O's point of view: higher is better for the AI."""
    win = winner(board)
    if win:
        return 10 if win == "O" else -10
    empty = [i for i, v in enumerate(board) if not v]
    if not empty:
        return 0
    nxt = "X" if turn == "O" else "O"
    results = []
    for i in empty:
        child = board[:i] + (turn,) + board[i + 1:]
        results.append(score(child, nxt))
    # Prefer quick wins and slow losses.
    best = max(results) if turn == "O" else min(results)
    return best - 1 if best > 0 else best + 1 if best < 0 else 0


def ai_move(board):
    options = []
    for i, v in enumerate(board):
        if not v:
            child = tuple(board[:i] + ["O"] + board[i + 1:])
            options.append((score(child, "X"), i))
    best = max(s for s, _ in options)
    return random.choice([i for s, i in options if s == best])


def login(raw):
    clean = re.sub(r"[^A-Za-z0-9-]", "", raw or "")[:39]
    return clean or "someone"


def issue_link(n):
    title = quote(f"ttt|move|{n}")
    body = quote("Just click **Create** 👇 My AI replies in about 30 seconds, then refresh the profile.")
    return f"https://github.com/{REPO}/issues/new?title={title}&body={body}"


def render(state):
    rows = []
    for r in range(3):
        cells = []
        for c in range(3):
            i = r * 3 + c
            v = state["board"][i]
            cell = SYMBOL[v] if v else f'<a href="{issue_link(i + 1)}">{NUMBERS[i]}</a>'
            cells.append(f'<td align="center" width="60" height="60">{cell}</td>')
        rows.append("<tr>" + "".join(cells) + "</tr>")
    s = state["score"]
    out = [
        START,
        '<div align="center">',
        "",
        "<table>",
        *rows,
        "</table>",
        "",
        f"**🧑 Humans {s['humans']} · 🤖 My AI {s['ai']} · 🤝 Draws {s['draws']}**",
        "",
        "You're ❌. Click an empty square, then hit **Create**. The AI answers in about 30 seconds.",
    ]
    if state["last_game"]:
        g = state["last_game"]
        who = ", ".join(f"[@{p}](https://github.com/{p})" for p in g["players"]) or "someone"
        out += ["", f"<sub>Last game: {g['result']} (played by {who})</sub>"]
    if state["recent"]:
        moves = " · ".join(f"[@{m['who']}](https://github.com/{m['who']})&nbsp;→&nbsp;{m['cell']}" for m in state["recent"])
        out += ["", f"<sub>Last moves: {moves}</sub>"]
    out += ["", "</div>", END]
    return "\n".join(out)


def update_readme(state):
    text = README.read_text(encoding="utf-8")
    start, end = text.index(START), text.index(END) + len(END)
    README.write_text(text[:start] + render(state) + text[end:], encoding="utf-8")


def finish(state, result):
    state["last_game"] = {"result": result, "players": state["players"][-5:]}
    state["board"] = [""] * 9
    state["players"] = []


def play(state, title, who):
    m = re.fullmatch(r"ttt\|move\|([1-9])", (title or "").strip())
    if not m:
        return UNKNOWN, False
    n = int(m.group(1))
    board = state["board"]
    if board[n - 1]:
        return TAKEN.format(n=n), False

    board[n - 1] = "X"
    if who not in state["players"]:
        state["players"].append(who)
    state["recent"] = ([{"who": who, "cell": n}] + state["recent"])[:5]

    if winner(board) == "X":
        state["score"]["humans"] += 1
        finish(state, "a human won 😱")
        return HUMAN_WINS, True
    if all(board):
        state["score"]["draws"] += 1
        finish(state, "draw 🤝")
        return random.choice(DRAW), True

    i = ai_move(board)
    board[i] = "O"
    if winner(board) == "O":
        state["score"]["ai"] += 1
        finish(state, "my AI won 🤖")
        return f"I played {i + 1}. " + random.choice(AI_WINS), True
    if all(board):
        state["score"]["draws"] += 1
        finish(state, "draw 🤝")
        return f"I played {i + 1}. " + random.choice(DRAW), True
    return random.choice(AI_MOVE).format(n=i + 1), True


def main():
    state = json.loads(STATE_FILE.read_text(encoding="utf-8")) if STATE_FILE.exists() else new_state()
    reply, changed = play(state, os.environ.get("ISSUE_TITLE"), login(os.environ.get("ISSUE_AUTHOR")))
    if changed or os.environ.get("TTT_RENDER_ONLY"):
        STATE_FILE.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
        update_readme(state)
    comment = os.environ.get("COMMENT_FILE")
    if comment:
        Path(comment).write_text(reply + REFRESH + "\n", encoding="utf-8")
    print(reply)


if __name__ == "__main__":
    main()
