import random

from connect4.players.minimax_player import MinimaxPlayer

LOOK_AHEAD = 7

RANDOM_MOVE_CHANCES = {
    "easy": 0.43,
    "medium": 0.27,
    "hard": 0.0,
}


class DifficultyPlayer:
    def __init__(self, level):
        self.random_move_chance = RANDOM_MOVE_CHANCES[level]
        self.name = f"Computer ({level})"
        self.strong_player = MinimaxPlayer(depth=LOOK_AHEAD)

    def choose_move(self, board):
        if random.random() < self.random_move_chance:
            moves = board.legal_moves()
            return random.choice(moves)
        return self.strong_player.choose_move(board)
