import os
import random
import time

import torch

from connect4.board import COLS, ROWS, Board
from connect4.players.minimax_player import MinimaxPlayer
from connect4.players.neural_player import encode_board

NUM_EXAMPLES = 200000
TEACHER_DEPTH = 6
RANDOM_MOVE_CHANCE = 0.3
VALIDATION_CHANCE = 0.1
DATA_PATH = "data/minimax_examples.pt"


def mirror(board):
    flipped = board.copy()
    for row in range(ROWS):
        for col in range(COLS):
            flipped.grid[row][col] = board.grid[row][COLS - 1 - col]
    return flipped


def position_key(board):
    return str(board.grid) + str(board.current_player)


def add_examples(inputs, labels, board, move):
    inputs.append(encode_board(board))
    labels.append(move)
    flipped = mirror(board)
    if position_key(flipped) != position_key(board):
        inputs.append(encode_board(flipped))
        labels.append(COLS - 1 - move)


def main():
    teacher = MinimaxPlayer(depth=TEACHER_DEPTH)
    random.seed(0)

    train_inputs = []
    train_labels = []
    val_inputs = []
    val_labels = []
    known_moves = {}
    games = 0
    start_time = time.time()

    while len(train_labels) + len(val_labels) < NUM_EXAMPLES:
        board = Board()
        while not board.is_game_over():
            key = position_key(board)
            if key in known_moves:
                move = known_moves[key]
            else:
                move = teacher.choose_move(board)
                known_moves[key] = move
                flipped = mirror(board)
                known_moves[position_key(flipped)] = COLS - 1 - move
                if random.random() < VALIDATION_CHANCE:
                    add_examples(val_inputs, val_labels, board, move)
                else:
                    add_examples(train_inputs, train_labels, board, move)

            if random.random() < RANDOM_MOVE_CHANCE:
                random_move = random.choice(board.legal_moves())
                board.play(random_move)
            else:
                board.play(move)

        games = games + 1
        if games % 100 == 0:
            total = len(train_labels) + len(val_labels)
            seconds = round(time.time() - start_time)
            print(f"{games} games, {total} examples ({seconds} s)")

    data = {}
    data["train_inputs"] = torch.tensor(train_inputs)
    data["train_labels"] = torch.tensor(train_labels)
    data["val_inputs"] = torch.tensor(val_inputs)
    data["val_labels"] = torch.tensor(val_labels)
    os.makedirs("data", exist_ok=True)
    torch.save(data, DATA_PATH)
    print(f"Saved {len(train_labels)} training and {len(val_labels)} validation examples to {DATA_PATH}")


if __name__ == "__main__":
    main()
