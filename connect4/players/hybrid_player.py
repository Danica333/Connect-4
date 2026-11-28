from connect4.players.neural_player import NeuralPlayer
from connect4.players.rule_player import other_player, safe_moves, winning_moves


class HybridPlayer:
    def __init__(self):
        self.name = "Hybrid"
        self.network_player = NeuralPlayer()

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

        return self.network_player.best_column(board, options)
