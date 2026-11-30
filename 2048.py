from tkinter import messagebox
from pathlib import Path
import tkinter as tk
import json
import random

HIGH_SCORE_FILE = Path.home() / ".pocket_2048_highscore.json"
BG = "#171923"

COLORS = {
    0: "#293241", 2: "#e8e6dd", 4: "#e3d4b6",
    8: "#f0b477", 16: "#f39462", 32: "#ed785d",
    64: "#e9575d", 128: "#e8d070", 256: "#e8c65a",
    512: "#e7b84c", 1024: "#dba741", 2048: "#d7a031"
}


def load_high_score():
    try:
        data = json.loads(
            HIGH_SCORE_FILE.read_text(encoding="utf-8")
        )
        score = data.get("high_score", 0)

        return score if type(score) is int and score >= 0 else 0

    except (OSError, ValueError, AttributeError):
        return 0


def save_high_score(score):
    try:
        HIGH_SCORE_FILE.write_text(
            json.dumps({"high_score": score}),
            encoding="utf-8"
        )
    except OSError:
        pass


def merge_line(line):
    nonzero = [x for x in line if x]
    output, gained, i = [], 0, 0

    while i < len(nonzero):
        if i + 1 < len(nonzero) and nonzero[i] == nonzero[i + 1]:
            value = nonzero[i] * 2
            output.append(value)
            gained += value
            i += 2
        else:
            output.append(nonzero[i])
            i += 1

    return output + [0] * (4 - len(output)), gained


def move_board(board, direction):
    result = [row[:] for row in board]
    gained = 0

    for i in range(4):
        horizontal = direction in ("Left", "Right")

        coords = ([(i, c) for c in range(4)] if horizontal
                  else [(r, i) for r in range(4)])

        if direction in ("Right", "Down"):
            coords.reverse()

        line, score = merge_line([board[r][c] for r, c in coords])
        gained += score

        for (r, c), number in zip(coords, line):
            result[r][c] = number

    return result, gained


def has_moves(board):
    if any(0 in row for row in board):
        return True

    return any(
        board[r][c] == board[r + dr][c + dc]
        for r in range(4)
        for c in range(4)
        for dr, dc in ((1, 0), (0, 1))
        if r + dr < 4 and c + dc < 4
    )


class Game2048:
    def __init__(self, root):
        self.root = root
        self.confirming = False
        self.high_score = load_high_score()

        root.title("Pocket 2048")
        root.configure(bg=BG)
        root.resizable(False, False)

        tk.Label(
            root,
            text="2048",
            bg=BG,
            fg="#f5c55f",
            font=("Segoe UI", 29, "bold")
        ).pack(pady=(10, 2))

        score_frame = tk.Frame(root, bg=BG)
        score_frame.pack(pady=6)

        self.score_label = tk.Label(
            score_frame,
            bg="#293241",
            fg="white",
            width=15,
            height=2,
            font=("Segoe UI", 13, "bold")
        )
        self.score_label.pack(side="left", padx=5)

        self.high_score_label = tk.Label(
            score_frame,
            bg="#293241",
            fg="#f5c55f",
            width=15,
            height=2,
            font=("Segoe UI", 13, "bold")
        )
        self.high_score_label.pack(side="left", padx=5)

        self.info = tk.Label(
            root,
            bg=BG,
            fg="white",
            font=("Segoe UI", 12)
        )
        self.info.pack(pady=4)

        grid = tk.Frame(root, bg=BG)
        grid.pack(padx=14, pady=10)

        self.cells = []

        for r in range(4):
            row = []

            for c in range(4):
                cell = tk.Label(
                    grid,
                    text="",
                    width=5,
                    height=2,
                    bg=COLORS[0],
                    font=("Segoe UI", 22, "bold")
                )

                cell.grid(row=r, column=c, padx=4, pady=4)
                row.append(cell)

            self.cells.append(row)

        tk.Label(
            root,
            text="Use arrow keys to merge matching tiles",
            bg=BG,
            fg="#a5afbe"
        ).pack()

        tk.Label(
            root,
            text="Press R to restart the game",
            bg=BG,
            fg="#a5afbe"
        ).pack(pady=(4, 0))

        tk.Button(
            root,
            text="NEW GAME (R)",
            command=self.confirm_restart,
            bg="#f5c55f",
            relief="flat"
        ).pack(pady=14)

        root.bind("<KeyPress>", self.key_press)
        root.protocol("WM_DELETE_WINDOW", self.close_game)

        self.reset()

    def confirm_restart(self):
        if self.confirming:
            return

        self.confirming = True

        try:
            confirmed = messagebox.askyesno(
                "Restart Game",
                "Are you sure you want to restart?\n"
                "Your current progress will be lost.",
                parent=self.root,
                default=messagebox.NO
            )

            if confirmed:
                self.reset()

        finally:
            self.confirming = False
            self.root.focus_set()

    def reset(self):
        self.board = [[0] * 4 for _ in range(4)]
        self.score = 0
        self.over = False
        self.won = False
        self.new_record = False

        self.add_tile()
        self.add_tile()
        self.draw()

        self.root.focus_set()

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

    def update_high_score(self):
        if self.score > self.high_score:
            self.high_score = self.score
            self.new_record = True
            save_high_score(self.high_score)

    def key_press(self, event):
        if self.confirming:
            return "break"

        if event.keysym.lower() == "r":
            self.confirm_restart()
            return "break"

        if self.over or event.keysym not in (
            "Up", "Down", "Left", "Right"
        ):
            return

        updated, gained = move_board(self.board, event.keysym)

        if updated == self.board:
            return

        self.board = updated
        self.score += gained

        self.update_high_score()
        self.add_tile()

        if any(2048 in row for row in self.board):
            self.won = True

        self.over = not has_moves(self.board)

        self.draw()

        return "break"

    def draw(self):
        message = (
            "NO MOVES LEFT" if self.over
            else "2048 REACHED! Keep going" if self.won
            else "NEW HIGH SCORE!" if self.new_record
            else "Merge to 2048"
        )

        if self.over and self.new_record:
            message = "GAME OVER - NEW HIGH SCORE!"

        self.score_label.config(
            text=f"SCORE\n{self.score:,}"
        )

        self.high_score_label.config(
            text=f"BEST\n{self.high_score:,}"
        )

        self.info.config(
            text=message,
            fg="#f5c55f" if self.new_record else "white"
        )

        for r in range(4):
            for c in range(4):
                num = self.board[r][c]

                self.cells[r][c].config(
                    text=str(num) if num else "",
                    bg=COLORS.get(num, "#c08d3d"),
                    fg="#18212d" if num <= 4 else "#ffffff"
                )

    def close_game(self):
        save_high_score(self.high_score)
        self.root.destroy()


if __name__ == "__main__":
    window = tk.Tk()
    Game2048(window)
    window.mainloop()
