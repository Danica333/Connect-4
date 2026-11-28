import math

from connect4.board import COLS, DIRECTIONS, ROWS, WIN_LENGTH, is_on_board
from connect4.players.rule_player import CENTER, other_player

WIN_SCORE = 1000000

CENTER_POINTS = 3

MOVE_ORDER = [3, 2, 4, 1, 5, 0, 6]


def all_lines():
    lines = []
    for row in range(ROWS):
        for col in range(COLS):
            for direction in DIRECTIONS:
                d_row = direction[0]
                d_col = direction[1]
                last_row = row + (WIN_LENGTH - 1) * d_row
                last_col = col + (WIN_LENGTH - 1) * d_col
                if is_on_board(last_row, last_col):
                    cells = []
                    for step in range(WIN_LENGTH):
                        cell_row = row + step * d_row
                        cell_col = col + step * d_col
                        cells.append((cell_row, cell_col))
                    lines.append(cells)
    return lines


LINES = all_lines()


def line_points(pieces):
    if pieces == 3:
        return 16
    if pieces == 2:
        return 4
    if pieces == 1:
        return 1
    return 0


def evaluate(board, me):
    opponent = other_player(me)
    score = 0

    for row in range(ROWS):
        if board.grid[row][CENTER] == me:
            score = score + CENTER_POINTS
        elif board.grid[row][CENTER] == opponent:
            score = score - CENTER_POINTS

    for line in LINES:
        mine = 0
        theirs = 0
        for cell in line:
            row = cell[0]
            col = cell[1]
            if board.grid[row][col] == me:
                mine = mine + 1
            elif board.grid[row][col] == opponent:
                theirs = theirs + 1
        if theirs == 0:
            score = score + line_points(mine)
        elif mine == 0:
            score = score - line_points(theirs)
    return score


def ordered_moves(board):
    moves = []
    for col in MOVE_ORDER:
        if board.is_valid_move(col):
            moves.append(col)
    return moves


def minimax(board, depth, alpha, beta, me):
    if board.check_win():
        if board.current_player == me:
            return -(WIN_SCORE + depth)
        return WIN_SCORE + depth

    moves = ordered_moves(board)
    if len(moves) == 0:
        return 0

    if depth == 0:
        return evaluate(board, me)

    if board.current_player == me:
        best = -math.inf
        for col in moves:
            child = board.copy()
            child.play(col)
            score = minimax(child, depth - 1, alpha, beta, me)
            if score > best:
                best = score
            if best > alpha:
                alpha = best
            if alpha >= beta:
                break
        return best
    else:
        best = math.inf
        for col in moves:
            child = board.copy()
            child.play(col)
            score = minimax(child, depth - 1, alpha, beta, me)
            if score < best:
                best = score
            if best < beta:
                beta = best
            if alpha >= beta:
                break
        return best


class MinimaxPlayer:
    def __init__(self, depth=4):
        self.depth = depth
        self.name = f"Minimax{depth}"

    def choose_move(self, board):
        me = board.current_player
        best_col = None
        best_score = -math.inf
        alpha = -math.inf
        for col in ordered_moves(board):
            child = board.copy()
            child.play(col)
            score = minimax(child, self.depth - 1, alpha, math.inf, me)
            if score > best_score:
                best_col = col
                best_score = score
            if best_score > alpha:
                alpha = best_score
        return best_col
