from connect4.board import PLAYER_1, SYMBOLS, Board
from connect4.players.difficulty_player import DifficultyPlayer
from connect4.players.human_player import HumanPlayer
from connect4.players.hybrid_player import HybridPlayer
from connect4.players.minimax_player import MinimaxPlayer
from connect4.players.neural_player import NeuralPlayer
from connect4.players.random_player import RandomPlayer
from connect4.players.rule_player import RulePlayer


def play_game(player1, player2, show=True):
    board = Board()
    if show:
        print(board)

    while not board.is_game_over():
        if board.current_player == PLAYER_1:
            player = player1
        else:
            player = player2

        symbol = SYMBOLS[board.current_player]
        col = player.choose_move(board)
        board.play(col)

        if show:
            print()
            print(f"{player.name} ({symbol}) plays column {col}")
            print(board)

    winner = board.winner()
    if winner is None:
        return 0
    return winner


def choose_level():
    while True:
        answer = input("Choose a level (easy, medium or hard): ")
        answer = answer.strip()
        answer = answer.lower()
        if answer == "easy" or answer == "medium" or answer == "hard":
            return answer
        print("Please type easy, medium or hard.")


if __name__ == "__main__":
    player1 = HumanPlayer()
    player2 = DifficultyPlayer(choose_level())

    result = play_game(player1, player2)

    if result == 0:
        print("It's a draw!")
    else:
        print(f"Player {result} ({SYMBOLS[result]}) wins!")
