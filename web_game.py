"""
web_game.py: the Python side of the website. It runs INSIDE the web browser.

The website (static/) loads Pyodide, a version of Python that runs in web
pages, then loads this file and the connect4 package into it. Every time you
click a column, the page calls play_turn_json() below, which uses your Board
and DifficultyPlayer, just like play.py does. No server is needed.

To try this file without a browser:
    python -c "import web_game; print(web_game.play_turn([], 3, 'medium'))"
"""

import json

from connect4.board import DIRECTIONS, PLAYER_2, WIN_LENGTH, Board, is_on_board
from connect4.players.difficulty_player import RANDOM_MOVE_CHANCES, DifficultyPlayer


def winning_cells(board):
    """Return the cells of the four in a row made by the last move, or [] if nobody won.

    Each cell is a [row, col] pair. The page uses this to highlight the winning line.
    """
    if not board.check_win():
        return []
    row = board.last_move[0]
    col = board.last_move[1]
    player = board.grid[row][col]
    for direction in DIRECTIONS:
        cells = [[row, col]]
        # Walk away from the last move in this direction (sign 1) and in the
        # opposite one (sign -1), collecting the player's pieces.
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
    """Replay `moves`, play the person's `column`, then the computer's reply.

    moves:  every column played so far, in order, e.g. [3, 3, 2]
    column: the person's new move
    level:  "easy", "medium" or "hard"
    Returns a dictionary with everything the page needs to draw the game.
    Raises ValueError if the move isn't allowed.
    """
    if level not in RANDOM_MOVE_CHANCES:
        raise ValueError("Level must be easy, medium or hard.")

    # Rebuild the game on a new board. (Board.play raises ValueError for an illegal move.)
    board = Board()
    for col in moves:
        board.play(col)

    # The person plays X (player 1) and moves first, as in play.py.
    if board.is_game_over():
        raise ValueError("The game is already over.")
    if board.current_player == PLAYER_2:
        raise ValueError("It isn't your turn.")
    board.play(column)
    moves = moves + [column]

    # The computer replies, unless the person's move ended the game.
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
    # 1 if you won, 2 if the computer won, None otherwise.
    state["winner"] = board.winner()
    state["winning_cells"] = winning_cells(board)
    return state


def play_turn_json(request_text):
    """The function the web page calls. Takes and returns JSON text.

    JSON is a text format for data that both JavaScript and Python understand:
    the page sends text like '{"moves": [3, 3], "column": 4, "level": "medium"}',
    json.loads turns it into a Python dictionary, and json.dumps turns the
    answer back into text for the page.
    """
    request = json.loads(request_text)
    state = play_turn(request["moves"], request["column"], request["level"])
    return json.dumps(state)
