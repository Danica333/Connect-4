from connect4.board import COLS, PLAYER_1, PLAYER_2

CENTER = COLS // 2


def other_player(player):
    if player == PLAYER_1:
        return PLAYER_2
    return PLAYER_1


def winning_moves(board, player):
    moves = []
    for col in board.legal_moves():
        test_board = board.copy()
        test_board.current_player = player
        test_board.play(col)
        if test_board.check_win():
            moves.append(col)
    return moves


def gives_opponent_a_win(board, col, me):
    test_board = board.copy()
    test_board.current_player = me
    test_board.play(col)
    opponent_wins = winning_moves(test_board, other_player(me))
    if len(opponent_wins) > 0:
        return True
    return False


def safe_moves(board, me):
    moves = []
    for col in board.legal_moves():
        if not gives_opponent_a_win(board, col, me):
            moves.append(col)
    if len(moves) == 0:
        return board.legal_moves()
    return moves


def closest_to_center(columns):
    best = columns[0]
    for col in columns:
        if abs(col - CENTER) < abs(best - CENTER):
            best = col
    return best


class RulePlayer:
    def __init__(self):
        self.name = "Rules"

    def choose_move(self, board):
        me = board.current_player
        opponent = other_player(me)

        my_wins = winning_moves(board, me)
        if len(my_wins) > 0:
            return my_wins[0]

        their_wins = winning_moves(board, opponent)
        if len(their_wins) > 0:
            return their_wins[0]

        options = safe_moves(board, me)

        return closest_to_center(options)
