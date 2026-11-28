import json

from connect4.board import DIRECTIONS, PLAYER_2, WIN_LENGTH, Board, is_on_board
from connect4.players.difficulty_player import RANDOM_MOVE_CHANCES, DifficultyPlayer


def winning_cells(board):
    if not board.check_win():
        return []
    row = board.last_move[0]
    col = board.last_move[1]
    player = board.grid[row][col]
    for direction in DIRECTIONS:
        cells = [[row, col]]
        for sign in [1, -1]:
            d_row = direction[0] * sign
            d_col = direction[1] * sign
            r = row + d_row
            c = col + d_col
            while is_on_board(r, c) and board.grid[r][c] == player:
                cells.append([r, c])
                r = r + d_row
                c = c + d_col
        if len(cells) >= WIN_LENGTH:
            return cells
    return []


def play_turn(moves, column, level):
    if level not in RANDOM_MOVE_CHANCES:
        raise ValueError("Level must be easy, medium or hard.")

    board = Board()
    for col in moves:
        board.play(col)

    if board.is_game_over():
        raise ValueError("The game is already over.")
    if board.current_player == PLAYER_2:
        raise ValueError("It isn't your turn.")
    board.play(column)
    moves = moves + [column]

    computer_column = None
    if not board.is_game_over():
        computer = DifficultyPlayer(level)
        computer_column = computer.choose_move(board)
        board.play(computer_column)
        moves = moves + [computer_column]

    state = {}
    state["grid"] = board.grid
    state["moves"] = moves
    state["computer_column"] = computer_column
    state["last_move"] = board.last_move
    state["game_over"] = board.is_game_over()
    state["winner"] = board.winner()
    state["winning_cells"] = winning_cells(board)
    return state


def play_turn_json(request_text):
    request = json.loads(request_text)
    state = play_turn(request["moves"], request["column"], request["level"])
    return json.dumps(state)
