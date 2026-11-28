"""
app.py: play Connect Four in your web browser.

Run it with `python app.py`, then open http://127.0.0.1:5000 in your browser.
Stop it with Ctrl+C in the terminal.

How it works: this file is a small web server, built with Flask. The page you
see (static/index.html, style.css and game.js) only draws the board. Every
time you click a column, the page sends the game so far to this server, which
replays it on a real Board, plays your move, asks DifficultyPlayer for the
computer's reply, and sends the new board back. So the rules and the computer
player are your own Python code, the same as in play.py.
"""

from flask import Flask, jsonify, request

from connect4.board import DIRECTIONS, PLAYER_2, WIN_LENGTH, Board, is_on_board
from connect4.players.difficulty_player import RANDOM_MOVE_CHANCES, DifficultyPlayer

# The web app. Flask automatically serves the files in the static/ folder.
app = Flask(__name__)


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


def is_column_number(value):
    """Return True if `value` is a whole number (not True/False, which Python also counts as numbers)."""
    return type(value) == int


@app.route("/")
def home():
    """Send the game page when the browser opens http://127.0.0.1:5000."""
    return app.send_static_file("index.html")


@app.route("/api/move", methods=["POST"])
def move():
    """Play the person's move, then the computer's reply, and return the new game.

    The page sends JSON (a text format for data) like:
        {"moves": [3, 3, 2], "column": 4, "level": "medium"}
    `moves` is every column played so far, in order, and `column` is the
    person's new move. The answer is the updated game, built by game_state().
    """
    data = request.get_json(silent=True)
    if type(data) != dict:
        return jsonify({"error": "Expected JSON with moves, column and level."}), 400

    level = data.get("level")
    if level not in RANDOM_MOVE_CHANCES:
        return jsonify({"error": "Level must be easy, medium or hard."}), 400

    # Rebuild the game by replaying every move so far on a new board. The
    # server remembers nothing between clicks: the page sends the whole game each time.
    moves = data.get("moves")
    if type(moves) != list:
        return jsonify({"error": "moves must be a list of columns."}), 400
    board = Board()
    for col in moves:
        if board.is_game_over() or not is_column_number(col) or not board.is_valid_move(col):
            return jsonify({"error": "The moves so far aren't a legal game."}), 400
        board.play(col)

    # The person plays X (player 1) and moves first, as in play.py, so it must be their turn.
    column = data.get("column")
    if board.is_game_over() or board.current_player == PLAYER_2:
        return jsonify({"error": "It isn't your turn."}), 400
    if not is_column_number(column) or not board.is_valid_move(column):
        return jsonify({"error": "That column isn't available."}), 400
    board.play(column)
    moves.append(column)

    # The computer replies, unless the person's move ended the game.
    computer_column = None
    if not board.is_game_over():
        computer = DifficultyPlayer(level)
        computer_column = computer.choose_move(board)
        board.play(computer_column)
        moves.append(computer_column)

    return jsonify(game_state(board, moves, computer_column))


def game_state(board, moves, computer_column):
    """Put everything the page needs to draw the game into one dictionary (sent as JSON)."""
    state = {}
    state["grid"] = board.grid
    state["moves"] = moves
    state["computer_column"] = computer_column
    state["last_move"] = board.last_move
    state["game_over"] = board.is_game_over()
    # 1 if you won, 2 if the computer won, None (sent as null) otherwise.
    state["winner"] = board.winner()
    state["winning_cells"] = winning_cells(board)
    return state


# This part only runs when you run this file directly (python app.py).
if __name__ == "__main__":
    print("Open http://127.0.0.1:5000 in your browser. Press Ctrl+C here to stop.")
    app.run()
