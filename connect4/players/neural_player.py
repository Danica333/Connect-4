import torch
from torch import nn

from connect4.board import COLS, EMPTY, ROWS

MODEL_PATH = "checkpoints/neural.pt"

INPUT_SIZE = 2 * ROWS * COLS
HIDDEN_SIZE = 128


def encode_board(board):
    me = board.current_player
    mine = []
    theirs = []
    for row in range(ROWS):
        for col in range(COLS):
            cell = board.grid[row][col]
            if cell == me:
                mine.append(1.0)
                theirs.append(0.0)
            elif cell == EMPTY:
                mine.append(0.0)
                theirs.append(0.0)
            else:
                mine.append(0.0)
                theirs.append(1.0)
    return mine + theirs


def make_network():
    network = nn.Sequential(
        nn.Linear(INPUT_SIZE, HIDDEN_SIZE),
        nn.ReLU(),
        nn.Linear(HIDDEN_SIZE, HIDDEN_SIZE),
        nn.ReLU(),
        nn.Linear(HIDDEN_SIZE, COLS),
    )
    return network


class NeuralPlayer:
    def __init__(self, model_path=MODEL_PATH):
        self.name = "Neural"
        self.network = make_network()
        saved_weights = torch.load(model_path)
        self.network.load_state_dict(saved_weights)

    def column_scores(self, board):
        board_numbers = encode_board(board)
        batch = [board_numbers]
        inputs = torch.tensor(batch)
        outputs = self.network(inputs)
        scores = outputs[0].tolist()
        return scores

    def best_column(self, board, columns):
        scores = self.column_scores(board)
        best_col = columns[0]
        for col in columns:
            if scores[col] > scores[best_col]:
                best_col = col
        return best_col

    def choose_move(self, board):
        return self.best_column(board, board.legal_moves())
