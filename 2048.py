
import random
import json
import tkinter as tk
from pathlib import Path
from tkinter import messagebox

BG = "#171923"

COLORS = {
    2048: "#d7a031",
    1024: "#dba741",
    512: "#e7b84c",
    256: "#e8c65a",
    128: "#e8d070",
    64: "#e9575d",
    32: "#ed785d",
    16: "#f39462",
    8: "#f0b477",
    4: "#e3d4b6",
    2: "#e8e6dd",
    0: "#293241"
}

HIGH_SCORE_FILE = Path.home() / ".pocket_2048_highscore.json"


def has_moves(board):
    if any(0 in row for row in board):
        return True

    return any(
        board[r][c] == board[r + dr][c + dc]
        for r in range(4)
        for c in range(4)
        for dr, dc in ((0, 1), (1, 0))
        if r + dr < 4 and c + dc < 4
    )


def move_board(board, direction):
    gained = 0
    result = [row[:] for row in board]
    horizontal = direction in ("Left", "Right")

    for i in range(4):
        if horizontal:
            coords = [(i, c) for c in range(4)]
        else:
            coords = [(r, i) for r in range(4)]

        if direction in ("Right", "Down"):
            coords.reverse()

        line, score = merge_line([board[r][c] for r, c in coords])
        gained += score

        for (r, c), number in zip(coords, line):
            result[r][c] = number

    return result, gained


def save_high_score(score):
    try:
        HIGH_SCORE_FILE.write_text(
            json.dumps({"high_score": score}),
            encoding="utf-8"
        )
    except OSError:
        pass


def merge_line(line):
    output = []
    gained = 0
    i = 0
    nonzero = [x for x in line if x]

    while i < len(nonzero):
        if i + 1 < len(nonzero) and nonzero[i] == nonzero[i + 1]:
            value = nonzero[i] * 2
            gained += value
            output.append(value)
            i += 2
        else:
            output.append(nonzero[i])
            i += 1

    return output + [0] * (4 - len(output)), gained


def load_high_score():
    try:
        data = json.loads(
            HIGH_SCORE_FILE.read_text(encoding="utf-8")
        )

        score = data.get("high_score", 0)

        return score if type(score) is int and score >= 0 else 0

    except (AttributeError, OSError, ValueError):
        return 0


class Game2048:
    def close_game(self):
        save_high_score(self.high_score)
        self.root.destroy()

    def add_tile(self):
        empty = [
            (r, c)
            for r in range(4)
            for c in range(4)
            if self.board[r][c] == 0
        ]

        if empty:
            r, c = random.choice(empty)
            self.board[r][c] = 4 if random.random() < 0.1 else 2

    def draw(self):
        if self.over:
            message = "NO MOVES LEFT"
        elif self.won:
            message = "2048 REACHED! Keep going"
        elif self.new_record:
            message = "NEW HIGH SCORE!"
        else:
            message = "Merge to 2048"

        if self.over and self.new_record:
            message = "GAME OVER - NEW HIGH SCORE!"

        self.high_score_label.config(
            text=f"BEST\n{self.high_score:,}"
        )

        self.score_label.config(
            text=f"SCORE\n{self.score:,}"
        )

        for r in range(4):
            for c in range(4):
                num = self.board[r][c]

                self.cells[r][c].config(
                    fg="#18212d" if num <= 4 else "#ffffff",
                    bg=COLORS.get(num, "#c08d3d"),
                    text=str(num) if num else ""
                )

        self.info.config(
            fg="#f5c55f" if self.new_record else "white",
            text=message
        )

    def update_high_score(self):
        if self.score > self.high_score:
            self.new_record = True
            self.high_score = self.score
            save_high_score(self.high_score)

    def reset(self):
        self.new_record = False
        self.won = False
        self.over = False
        self.score = 0
        self.board = [[0] * 4 for _ in range(4)]

        self.add_tile()
        self.add_tile()

        self.draw()
        self.root.focus_set()

    def __init__(self, root):
        self.root = root
        self.high_score = load_high_score()
        self.confirming = False
        self.cells = []

        root.resizable(False, False)
        root.configure(bg=BG)
        root.title("Pocket 2048")

        tk.Label(
            root,
            font=("Segoe UI", 29, "bold"),
            fg="#f5c55f",
            bg=BG,
            text="2048"
        ).pack(pady=(10, 2))

        score_frame = tk.Frame(root, bg=BG)
        score_frame.pack(pady=6)

        self.high_score_label = tk.Label(
            score_frame,
            font=("Segoe UI", 13, "bold"),
            height=2,
            width=15,
            fg="#f5c55f",
            bg="#293241"
        )

        self.score_label = tk.Label(
            score_frame,
            font=("Segoe UI", 13, "bold"),
            height=2,
            width=15,
            fg="white",
            bg="#293241"
        )

        self.score_label.pack(padx=5, side="left")
        self.high_score_label.pack(padx=5, side="left")

        self.info = tk.Label(
            root,
            font=("Segoe UI", 12),
            fg="white",
            bg=BG
        )
        self.info.pack(pady=4)

        grid = tk.Frame(root, bg=BG)
        grid.pack(pady=10, padx=14)

        for r in range(4):
            row = []

            for c in range(4):
                cell = tk.Label(
                    grid,
                    font=("Segoe UI", 22, "bold"),
                    bg=COLORS[0],
                    height=2,
                    width=5,
                    text=""
                )

                cell.grid(
                    pady=4,
                    padx=4,
                    column=c,
                    row=r
                )

                row.append(cell)

            self.cells.append(row)

        tk.Label(
            root,
            fg="#a5afbe",
            bg=BG,
            text="Use arrow keys to merge matching tiles"
        ).pack()

        tk.Label(
            root,
            fg="#a5afbe",
            bg=BG,
            text="Press R to restart the game"
        ).pack(pady=(4, 0))

        tk.Button(
            root,
            relief="flat",
            bg="#f5c55f",
            command=self.confirm_restart,
            text="NEW GAME (R)"
        ).pack(pady=14)

        root.protocol("WM_DELETE_WINDOW", self.close_game)
        root.bind("<KeyPress>", self.key_press)

        self.reset()

    def key_press(self, event):
        if self.confirming:
            return "break"

        if event.keysym.lower() == "r":
            self.confirm_restart()
            return "break"

        if self.over or event.keysym not in (
            "Left", "Right", "Up", "Down"
        ):
            return

        updated, gained = move_board(self.board, event.keysym)

        if updated == self.board:
            return

        self.score += gained
        self.board = updated

        self.update_high_score()
        self.add_tile()

        if any(2048 in row for row in self.board):
            self.won = True

        self.over = not has_moves(self.board)

        self.draw()

        return "break"

    def confirm_restart(self):
        if self.confirming:
            return

        self.confirming = True

        try:
            confirmed = messagebox.askyesno(
                "Restart Game",
                "Are you sure you want to restart?\n"
                "Your current progress will be lost.",
                default=messagebox.NO,
                parent=self.root
            )

            if confirmed:
                self.reset()

        finally:
            self.confirming = False
            self.root.focus_set()


if __name__ == "__main__":
    window = tk.Tk()
    Game2048(window)
    window.mainloop()
