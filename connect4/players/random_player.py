import random


class RandomPlayer:
    def __init__(self):
        self.name = "Random"

    def choose_move(self, board):
        moves = board.legal_moves()
        return random.choice(moves)
