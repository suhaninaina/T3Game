import tkinter as tk
import random
import time
from itertools import cycle
from tkinter import font
from typing import NamedTuple
import winsound  # Windows sound library

class Player(NamedTuple):
    label: str
    color: str

class Move(NamedTuple):
    row: int
    col: int
    label: str = ""

BOARD_SIZE = 3
DEFAULT_PLAYERS = (
    Player(label="X", color="pink"),
    Player(label="O", color="lightblue"),
)

class TicTacToeGame:
    def __init__(self, players=DEFAULT_PLAYERS, board_size=BOARD_SIZE, ai_mode="medium"):
        self._players = cycle(players)
        self.board_size = board_size
        self.current_player = next(self._players)
        self.ai_mode = ai_mode  # "easy", "medium", or "hard"
        self.winner_combo = []
        self._current_moves = []
        self._has_winner = False
        self._winning_combos = []
        self._setup_board()

    def _setup_board(self):
        self._current_moves = [
            [Move(row, col) for col in range(self.board_size)]
            for row in range(self.board_size)
        ]
        self._winning_combos = self._get_winning_combos()

    def _get_winning_combos(self):
        rows = [
            [(move.row, move.col) for move in row]
            for row in self._current_moves
        ]
        columns = [list(col) for col in zip(*rows)]
        first_diagonal = [row[i] for i, row in enumerate(rows)]
        second_diagonal = [col[j] for j, col in enumerate(reversed(columns))]
        return rows + columns + [first_diagonal, second_diagonal]

    def toggle_player(self):
        """Return a toggled player."""
        self.current_player = next(self._players)

    def is_valid_move(self, move):
        """Return True if move is valid, and False otherwise."""
        row, col = move.row, move.col
        move_was_not_played = self._current_moves[row][col].label == ""
        no_winner = not self._has_winner
        return no_winner and move_was_not_played

    def process_move(self, move):
        """Process the current move and check if it's a win."""
        row, col = move.row, move.col
        self._current_moves[row][col] = move
        for combo in self._winning_combos:
            results = set(self._current_moves[n][m].label for n, m in combo)
            is_win = (len(results) == 1) and ("" not in results)
            if is_win:
                self._has_winner = True
                self.winner_combo = combo
                break

    def has_winner(self):
        """Return True if the game has a winner, and False otherwise."""
        return self._has_winner

    def is_tied(self):
        """Return True if the game is tied, and False otherwise."""
        no_winner = not self._has_winner
        played_moves = (
            move.label for row in self._current_moves for move in row
        )
        return no_winner and all(played_moves)

    def reset_game(self):
        """Reset the game state to play again."""
        for row, row_content in enumerate(self._current_moves):
            for col, _ in enumerate(row_content):
                row_content[col] = Move(row, col)
        self._has_winner = False
        self.winner_combo = []

    def minimax(self, board, depth, is_maximizing_player):
        """Minimax algorithm to determine best move."""
        winner = self.check_winner(board)
        if winner == "X":
            return -1
        elif winner == "O":
            return 1
        elif not any(move.label == "" for row in board for move in row):
            return 0

        if is_maximizing_player:
            best = -float('inf')
            for row in range(self.board_size):
                for col in range(self.board_size):
                    if board[row][col].label == "":
                        board[row][col] = Move(row, col, "O")  # AI move
                        best = max(best, self.minimax(board, depth + 1, False))
                        board[row][col] = Move(row, col)  # Undo move
            return best
        else:
            best = float('inf')
            for row in range(self.board_size):
                for col in range(self.board_size):
                    if board[row][col].label == "":
                        board[row][col] = Move(row, col, "X")  # Human move
                        best = min(best, self.minimax(board, depth + 1, True))
                        board[row][col] = Move(row, col)  # Undo move
            return best

    def ai_move_minimax(self):
        """Let the AI choose the best move using Minimax."""
        best_val = -float('inf')
        best_move = None
        for row in range(self.board_size):
            for col in range(self.board_size):
                if self._current_moves[row][col].label == "":
                    self._current_moves[row][col] = Move(row, col, "O")
                    move_val = self.minimax(self._current_moves, 0, False)
                    self._current_moves[row][col] = Move(row, col)
                    if move_val > best_val:
                        best_move = (row, col)
                        best_val = move_val
        return Move(best_move[0], best_move[1], "O")

    def ai_move_random(self):
        """Let the AI make a random move."""
        empty_cells = [
            (row, col) for row in range(self.board_size)
            for col in range(self.board_size)
            if self._current_moves[row][col].label == ""
        ]
        if empty_cells:
            row, col = random.choice(empty_cells)
            return Move(row, col, "O")
        return None

    def ai_move(self):
        """AI makes a move based on difficulty."""
        if self.ai_mode == "hard":
            return self.ai_move_minimax()
        elif self.ai_mode == "medium":
            return self.ai_move_random()
        return self.ai_move_random()

    def check_winner(self, board):
        """Check the current board for a winner (helper for Minimax)."""
        for combo in self._winning_combos:
            labels = [board[row][col].label for row, col in combo]
            if len(set(labels)) == 1 and labels[0] != "":
                return labels[0]
        return None

class TicTacToeBoard(tk.Tk):
    def __init__(self, game):
        super().__init__()
        self.title("Tic-Tac-Toe Game")
        self._cells = {}
        self._game = game
        self._create_menu()
        self._create_board_display()
        self._create_board_grid()

    def _create_menu(self):
        middle = tk.Menu(master=self)
        self.config(menu=middle)
        file_menu = tk.Menu(master=middle)
        file_menu.add_command(label="Play Again", command=self.reset_board)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=quit)
        middle.add_cascade(label="File", menu=file_menu)

        difficulty_menu = tk.Menu(master=middle)
        difficulty_menu.add_command(label="Easy", command=self.set_easy_mode)
        difficulty_menu.add_command(label="Medium", command=self.set_medium_mode)
        difficulty_menu.add_command(label="Hard", command=self.set_hard_mode)
        middle.add_cascade(label="Difficulty", menu=difficulty_menu)

    def _create_board_display(self):
        display_frame = tk.Frame(master=self)
        display_frame.pack(fill=tk.X)
        self.display = tk.Label(
            master=display_frame,
            text="Ready?",
            font=font.Font(size=28, weight="bold"),
        )
        self.display.pack()

    def _create_board_grid(self):
        grid_frame = tk.Frame(master=self)
        grid_frame.pack()
        for row in range(self._game.board_size):
            self.rowconfigure(row, weight=1, minsize=50)
            self.columnconfigure(row, weight=1, minsize=75)
            for col in range(self._game.board_size):
                button = tk.Button(
                    master=grid_frame,
                    text="",
                    font=font.Font(size=36, weight="bold"),
                    fg="black",
                    width=3,
                    height=2,
                    highlightbackground="blue",
                )
                self._cells[button] = (row, col)
                button.bind("<ButtonPress-1>", self.play)
                button.grid(row=row, column=col, padx=5, pady=5, sticky="nsew")

    def animate_button_update(self, clicked_btn, player_label, player_color):
        """Animate button text and color update with distinct colors for X and O."""
        clicked_btn.config(text=player_label, fg=player_color)
        color_change_speed = 10
        # Create a distinct color animation for each player
        if player_label == "X":
            target_color = '#ff6347'  # Red for X
        else:
            target_color = '#00bfff'  # Deep Sky Blue for O

        for i in range(255):
            clicked_btn.config(fg=f'#{i:02x}{i:02x}{255-i:02x}')
            self.update_idletasks()
            self.after(color_change_speed)

    def play(self, event):
        """Handle a player's move."""
        clicked_btn = event.widget
        row, col = self._cells[clicked_btn]
        move = Move(row, col, self._game.current_player.label)

        if self._game.is_valid_move(move):
            self.animate_button_update(clicked_btn, self._game.current_player.label, self._game.current_player.color)
            self._game.process_move(move)
            self._play_sound()
            if self._game.is_tied():
                self._update_display(msg="Tied game!", color="red")
            elif self._game.has_winner():
                self._highlight_winner_combo()
                msg = f'Player "{self._game.current_player.label}" won!'
                color = self._game.current_player.color
                self._update_display(msg, color)
                self._play_sound(victory=True)
            else:
                self._game.toggle_player()
                msg = f"{self._game.current_player.label}'s turn"
                self._update_display(msg)

                # AI makes its move if it's the AI's turn
                if self._game.current_player.label == "O":  # Assuming "O" is the AI
                    ai_move = self._game.ai_move()
                    self.play_ai_move(ai_move)

    def play_ai_move(self, ai_move):
        """Simulate the AI's move and update the board."""
        row, col = ai_move.row, ai_move.col
        clicked_btn = self._find_button_by_coordinates(row, col)
        self.animate_button_update(clicked_btn, ai_move.label, "lightblue")
        self._game.process_move(ai_move)
        self._play_sound()
        if self._game.is_tied():
            self._update_display(msg="Tied game!", color="red")
        elif self._game.has_winner():
            self._highlight_winner_combo()
            msg = f'Player "{self._game.current_player.label}" won!'
            color = self._game.current_player.color
            self._update_display(msg, color)
            self._play_sound(victory=True)
        else:
            self._game.toggle_player()
            msg = f"{self._game.current_player.label}'s turn"
            self._update_display(msg)

    def _update_display(self, msg, color="Purple"):
        self.display["text"] = msg
        self.display["fg"] = color

    def _highlight_winner_combo(self):
        """Highlight the winning combination with animation."""
        for button, coordinates in self._cells.items():
            if coordinates in self._game.winner_combo:
                self._animate_highlight(button)

    def _animate_highlight(self, button):
        """Animate the highlighted button with a glowing effect."""
        original_color = button.cget("highlightbackground")
        for _ in range(3):  # Pulse 3 times
            button.config(highlightbackground="gold")  # Change to gold for winner
            self.update_idletasks()
            time.sleep(0.1)
            button.config(highlightbackground=original_color)  # Restore original color
            self.update_idletasks()
            time.sleep(0.1)

    def reset_board(self):
        """Reset the game's board to play again."""
        self._game.reset_game()
        self._update_display(msg="Ready?")
        for button in self._cells.keys():
            button.config(highlightbackground="blue")
            button.config(text="")
            button.config(fg="black")

    def _find_button_by_coordinates(self, row, col):
        """Find the button widget based on row and col coordinates."""
        for button, coordinates in self._cells.items():
            if coordinates == (row, col):
                return button
        return None

    def _play_sound(self, victory=False):
        """Play sound on game end."""
        if victory:
            winsound.Beep(1000, 500)  # Victory sound
        else:
            winsound.Beep(500, 300)  # Regular move sound

    def set_easy_mode(self):
        """Set game to easy mode (random AI)."""
        self._game.ai_mode = "easy"

    def set_medium_mode(self):
        """Set game to medium mode (random AI)."""
        self._game.ai_mode = "medium"

    def set_hard_mode(self):
        """Set game to hard mode (Minimax AI)."""
        self._game.ai_mode = "hard"

def main():
    """Create the game's GUI."""
    game = TicTacToeGame()
    app = TicTacToeBoard(game)
    app.mainloop()

if __name__ == "__main__":
    main()
