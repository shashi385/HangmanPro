
import tkinter as tk
from tkinter import messagebox, ttk
import random
import sqlite3
from pathlib import Path
from datetime import datetime

# ---------------- CONFIGURATION ----------------

BG = "#101827"
CARD = "#1E293B"
BLUE = "#3B82F6"
GREEN = "#22C55E"
RED = "#EF4444"
WHITE = "#F8FAFC"
GRAY = "#94A3B8"
YELLOW = "#FACC15"

import os
from pathlib import Path

APP_DATA_DIR = Path(os.getenv("APPDATA", Path.home())) / "HangmanPro"
APP_DATA_DIR.mkdir(parents=True, exist_ok=True)

DB_PATH = APP_DATA_DIR / "hangman.db"

WORDS = {
    "Easy": [
        "APPLE", "MANGO", "HOUSE", "WATER",
        "CHAIR", "TIGER", "SCHOOL"
    ],
    "Medium": [
        "PYTHON", "DATABASE", "COLLEGE",
        "COMPUTER", "NETWORK", "FUNCTION"
    ],
    "Hard": [
        "ALGORITHM", "DEVELOPER", "ARTIFICIAL",
        "PROGRAMMING", "INTELLIGENCE"
    ]
}

ATTEMPTS = {
    "Easy": 8,
    "Medium": 6,
    "Hard": 4
}

BASE_POINTS = {
    "Easy": 10,
    "Medium": 20,
    "Hard": 30
}

# ---------------- DATABASE ----------------

def initialize_database():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS leaderboard (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                player TEXT NOT NULL,
                score INTEGER NOT NULL,
                difficulty TEXT NOT NULL,
                result TEXT NOT NULL,
                played_at TEXT NOT NULL
            )
        """)

def save_result(player, score, difficulty, result):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            INSERT INTO leaderboard
            (player, score, difficulty, result, played_at)
            VALUES (?, ?, ?, ?, ?)
        """, (
            player,
            score,
            difficulty,
            result,
            datetime.now().strftime("%Y-%m-%d %H:%M")
        ))

def get_leaderboard():
    with sqlite3.connect(DB_PATH) as conn:
        return conn.execute("""
            SELECT player, MAX(score), COUNT(*)
            FROM leaderboard
            GROUP BY player
            ORDER BY MAX(score) DESC
            LIMIT 10
        """).fetchall()

# ---------------- MAIN APPLICATION ----------------

class HangmanPro:

    def __init__(self, root):
        self.root = root
        self.root.title("Hangman Pro")
        self.root.geometry("900x760")
        self.root.configure(bg=BG)
        self.root.resizable(False, False)

        initialize_database()

        self.player = ""
        self.score = 0
        self.wins = 0
        self.losses = 0

        self.show_home()
        
    def show_home(self):
        pass    
    def show_leaderboard(self):
        pass
    def clear_screen(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def make_button(self, parent, text, command,
                    color=BLUE, width=18):
        return tk.Button(
            parent,
            text=text,
            command=command,
            font=("Segoe UI", 11, "bold"),
            bg=color,
            fg=WHITE,
            activebackground=color,
            activeforeground=WHITE,
            relief="flat",
            cursor="hand2",
            width=width,
            pady=9
        )

    def make_title(self, parent, text, size=22):
        tk.Label(
            parent,
            text=text,
            font=("Segoe UI", size, "bold"),
            bg=BG,
            fg=WHITE
        ).pack(pady=12)

    # ---------------- HOME SCREEN ----------------

    def show_home(self):
        self.clear_screen()

        container = tk.Frame(self.root, bg=BG)
        container.pack(expand=True)

        tk.Label(
            container,
            text="HANGMAN PRO",
            font=("Segoe UI", 40, "bold"),
            bg=BG,
            fg=BLUE
        ).pack(pady=8)

        tk.Label(
            container,
            text="THE ULTIMATE WORD GUESSING GAME",
            font=("Segoe UI", 11, "bold"),
            bg=BG,
            fg=GRAY
        ).pack(pady=5)

        tk.Label(
            container,
            text="Think  •  Guess  •  Win",
            font=("Segoe UI", 15),
            bg=BG,
            fg=GREEN
        ).pack(pady=15)

        tk.Label(
            container,
            text="ENTER PLAYER NAME",
            font=("Segoe UI", 12, "bold"),
            bg=BG,
            fg=WHITE
        ).pack(pady=8)

        self.name_entry = tk.Entry(
            container,
            font=("Segoe UI", 14),
            justify="center",
            width=25,
            bg=CARD,
            fg=WHITE,
            insertbackground=WHITE,
            relief="flat"
        )
        self.name_entry.pack(pady=8, ipady=8)

        tk.Label(
            container,
            text="SELECT DIFFICULTY",
            font=("Segoe UI", 12, "bold"),
            bg=BG,
            fg=WHITE
        ).pack(pady=10)

        self.level = tk.StringVar(value="Medium")

        level_frame = tk.Frame(container, bg=BG)
        level_frame.pack(pady=5)

        for level in ["Easy", "Medium", "Hard"]:
            tk.Radiobutton(
                level_frame,
                text=level,
                variable=self.level,
                value=level,
                font=("Segoe UI", 12, "bold"),
                bg=BG,
                fg=WHITE,
                selectcolor=CARD,
                activebackground=BG,
                activeforeground=GREEN
            ).pack(side="left", padx=12)

        self.make_button(
            container,
            "START GAME",
            self.start_game,
            GREEN,
            22
        ).pack(pady=15)

        self.make_button(
            container,
            "VIEW LEADERBOARD",
            self.show_leaderboard,
            BLUE,
            22
        ).pack(pady=5)

        self.make_button(
            container,
            "HOW TO PLAY",
            self.instructions,
            CARD,
            22
        ).pack(pady=5)

        tk.Label(
            container,
            text="Powered by Python and Tkinter",
            font=("Segoe UI", 9),
            bg=BG,
            fg=GRAY
        ).pack(pady=20)

    # ---------------- INSTRUCTIONS ----------------

    def instructions(self):
        messagebox.showinfo(
            "How to Play",
            "HANGMAN PRO - INSTRUCTIONS\n\n"
            "1. Enter your player name.\n"
            "2. Select Easy, Medium or Hard.\n"
            "3. Click alphabet buttons to guess.\n"
            "4. Correct letters reveal the word.\n"
            "5. Wrong guesses reduce attempts.\n"
            "6. Guess the word to earn points.\n\n"
            "Easy: 8 attempts\n"
            "Medium: 6 attempts\n"
            "Hard: 4 attempts"
        )

    # ---------------- START GAME ----------------

    def start_game(self):
        name = self.name_entry.get().strip()

        if not name:
            messagebox.showwarning(
                "Player Name",
                "Please enter your name first."
            )
            return

        if len(name) > 30:
            messagebox.showwarning(
                "Player Name",
                "Name must be 30 characters or less."
            )
            return

        self.player = name
        self.difficulty = self.level.get()
        self.word = random.choice(WORDS[self.difficulty])
        self.guessed = set()
        self.attempts = ATTEMPTS[self.difficulty]
        self.game_over = False

        self.show_game()

    # ---------------- GAME SCREEN ----------------

    def show_game(self):
        self.clear_screen()

        header = tk.Frame(self.root, bg=BG)
        header.pack(fill="x", pady=15, padx=25)

        tk.Label(
            header,
            text="HANGMAN PRO",
            font=("Segoe UI", 23, "bold"),
            bg=BG,
            fg=BLUE
        ).pack(side="left")

        self.make_button(
            header, "HOME", self.show_home, CARD, 9
        ).pack(side="right")

        info = tk.Frame(self.root, bg=BG)
        info.pack(pady=8)

        for text in [
            f"PLAYER: {self.player}",
            f"LEVEL: {self.difficulty}",
            f"SCORE: {self.score}"
        ]:
            tk.Label(
                info,
                text=text,
                font=("Segoe UI", 10, "bold"),
                bg=CARD,
                fg=WHITE,
                padx=15,
                pady=12
            ).pack(side="left", padx=5)

        self.canvas = tk.Canvas(
            self.root,
            width=300,
            height=220,
            bg=CARD,
            highlightthickness=0
        )
        self.canvas.pack(pady=12)

        self.draw_hangman()

        self.word_label = tk.Label(
            self.root,
            text="",
            font=("Consolas", 30, "bold"),
            bg=BG,
            fg=GREEN
        )
        self.word_label.pack(pady=12)

        self.attempt_label = tk.Label(
            self.root,
            text=f"Attempts remaining: {self.attempts}",
            font=("Segoe UI", 13, "bold"),
            bg=BG,
            fg=YELLOW
        )
        self.attempt_label.pack(pady=5)

        self.status_label = tk.Label(
            self.root,
            text="Choose a letter to start!",
            font=("Segoe UI", 12),
            bg=BG,
            fg=GRAY
        )
        self.status_label.pack(pady=8)

        self.keyboard = tk.Frame(self.root, bg=BG)
        self.keyboard.pack(pady=10)

        self.buttons = {}

        letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

        for index, letter in enumerate(letters):
            row = index // 9
            col = index % 9

            btn = tk.Button(
                self.keyboard,
                text=letter,
                width=4,
                font=("Segoe UI", 10, "bold"),
                bg=BLUE,
                fg=WHITE,
                activebackground="#60A5FA",
                relief="flat",
                cursor="hand2",
                command=lambda x=letter: self.guess(x)
            )

            btn.grid(
                row=row,
                column=col,
                padx=3,
                pady=4
            )

            self.buttons[letter] = btn

        bottom = tk.Frame(self.root, bg=BG)
        bottom.pack(pady=10)

        self.make_button(
            bottom,
            "NEW GAME",
            self.start_again,
            GREEN,
            15
        ).pack(side="left", padx=8)

        self.make_button(
            bottom,
            "LEADERBOARD",
            self.show_leaderboard,
            BLUE,
            15
        ).pack(side="left", padx=8)

        self.update_word()

    # ---------------- HANGMAN DRAWING ----------------

    def draw_hangman(self):
        c = self.canvas
        c.delete("all")

        c.create_line(
            35, 200, 190, 200,
            width=5, fill=WHITE
        )
        c.create_line(
            75, 200, 75, 20,
            width=5, fill=WHITE
        )
        c.create_line(
            75, 20, 200, 20,
            width=5, fill=WHITE
        )
        c.create_line(
            200, 20, 200, 45,
            width=4, fill=WHITE
        )

        parts = [
            lambda: c.create_oval(
                180, 45, 220, 85,
                outline=RED, width=3
            ),
            lambda: c.create_line(
                200, 85, 200, 140,
                fill=RED, width=3
            ),
            lambda: c.create_line(
                200, 100, 170, 125,
                fill=RED, width=3
            ),
            lambda: c.create_line(
                200, 100, 230, 125,
                fill=RED, width=3
            ),
            lambda: c.create_line(
                200, 140, 175, 175,
                fill=RED, width=3
            ),
            lambda: c.create_line(
                200, 140, 225, 175,
                fill=RED, width=3
            )
        ]

        mistakes = ATTEMPTS[self.difficulty] - self.attempts

        for part in parts[:min(mistakes, 6)]:
            part()

    # ---------------- WORD DISPLAY ----------------

    def update_word(self):
        display = " ".join(
            letter if letter in self.guessed else "_"
            for letter in self.word
        )

        self.word_label.config(text=display)

    # ---------------- GUESS LETTER ----------------

    def guess(self, letter):
        if self.game_over:
            return

        if letter in self.guessed:
            return

        self.guessed.add(letter)

        if letter in self.word:
            self.buttons[letter].config(
                bg=GREEN,
                state="disabled"
            )

            self.status_label.config(
                text="Correct guess!",
                fg=GREEN
            )

        else:
            self.attempts -= 1

            self.buttons[letter].config(
                bg=RED,
                state="disabled"
            )

            self.status_label.config(
                text="Wrong guess! Try again.",
                fg=RED
            )

        self.attempt_label.config(
            text=f"Attempts remaining: {self.attempts}"
        )

        self.draw_hangman()
        self.update_word()

        # WIN CONDITION
        if all(ch in self.guessed for ch in self.word):
            self.game_over = True

            points = (
                BASE_POINTS[self.difficulty]
                + self.attempts * 2
            )

            self.score += points
            self.wins += 1

            save_result(
                self.player,
                points,
                self.difficulty,
                "Won"
            )

            self.status_label.config(
                text=f"YOU WON! +{points} POINTS",
                fg=GREEN
            )

            self.end_game("Won", points)

        # LOSE CONDITION
        elif self.attempts == 0:
            self.game_over = True
            self.losses += 1

            save_result(
                self.player,
                0,
                self.difficulty,
                "Lost"
            )

            self.word_label.config(
                text=" ".join(self.word)
            )

            self.status_label.config(
                text="GAME OVER! Better luck next time.",
                fg=RED
            )

            self.end_game("Lost", 0)

    # ---------------- GAME RESULT ----------------

    def end_game(self, result, points):
        for btn in self.buttons.values():
            btn.config(state="disabled")

        if result == "Won":
            messagebox.showinfo(
                "Congratulations!",
                f"Great job, {self.player}!\n\n"
                f"Word: {self.word}\n"
                f"Difficulty: {self.difficulty}\n"
                f"Points earned: {points}\n"
                f"Total score: {self.score}"
            )
        else:
            messagebox.showinfo(
                "Game Over",
                f"Better luck next time, {self.player}!\n\n"
                f"The correct word was: {self.word}\n"
                f"Your score: {self.score}"
            )

    # ---------------- NEW GAME ----------------
def start_again(self):
    self.word = random.choice(WORDS[self.difficulty])
    self.guessed = set()
    self.attempts = ATTEMPTS[self.difficulty]
    self.game_over = False
    self.show_game()

    # ---------------- LEADERBOARD ----------------

    def show_leaderboard(self):
        window = tk.Toplevel(self.root)
        window.title("Hangman Pro - Leaderboard")
        window.geometry("650x480")
        window.configure(bg=BG)
        window.resizable(False, False)

        tk.Label(
            window,
            text="TOP PLAYERS",
            font=("Segoe UI", 25, "bold"),
            bg=BG,
            fg=YELLOW
        ).pack(pady=20)

        columns = ("rank", "player", "score", "games")

        table = ttk.Treeview(
            window,
            columns=columns,
            show="headings",
            height=12
        )

        table.heading("rank", text="Rank")
        table.heading("player", text="Player")
        table.heading("score", text="Best Score")
        table.heading("games", text="Games Played")

        table.column("rank", width=70, anchor="center")
        table.column("player", width=190, anchor="center")
        table.column("score", width=140, anchor="center")
        table.column("games", width=130, anchor="center")

        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Treeview",
            background=CARD,
            foreground=WHITE,
            fieldbackground=CARD,
            rowheight=30,
            font=("Segoe UI", 10)
        )
        style.configure(
            "Treeview.Heading",
            background=BLUE,
            foreground=WHITE,
            font=("Segoe UI", 10, "bold")
        )

        table.pack(padx=20, pady=10, fill="both")

        records = get_leaderboard()

        if records:
            for rank, record in enumerate(records, start=1):
                player, score, games = record

                table.insert(
                    "",
                    "end",
                    values=(rank, player, score, games)
                )
        else:
            table.insert(
                "",
                "end",
                values=("-", "No players yet", "-", "-")
            )

        tk.Label(
            window,
            text="Your achievements are saved automatically.",
            font=("Segoe UI", 10),
            bg=BG,
            fg=GRAY
        ).pack(pady=12)

        self.make_button(
            window,
            "CLOSE",
            window.destroy,
            BLUE,
            12
        ).pack(pady=5)

# ---------------- RUN APPLICATION ----------------

if __name__ == "__main__":
    root = tk.Tk()
    app = HangmanPro(root)
    root.mainloop()
