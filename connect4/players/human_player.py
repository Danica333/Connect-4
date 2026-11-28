from connect4.board import COLS


class HumanPlayer:
    def __init__(self):
        self.name = "Human"

    def choose_move(self, board):
        while True:
            text = input(f"Your move (0-{COLS - 1}): ")
            try:
                col = int(text)
            except ValueError:
                print(f"'{text}' isn't a number. Try again.")
                continue
            if board.is_valid_move(col):
                return col
            print(f"Column {col} isn't available. Try again.")
