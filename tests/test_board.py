from connect4.board import COLS, EMPTY, PLAYER_1, PLAYER_2, ROWS, Board

BOTTOM = ROWS - 1


def play_moves(board, moves):
    for col in moves:
        board.play(col)
    return board


def test_new_board_has_right_size():
    board = Board()
    assert len(board.grid) == ROWS
    for row in board.grid:
        assert len(row) == COLS


def test_new_board_is_empty():
    board = Board()
    for row in board.grid:
        for cell in row:
            assert cell == EMPTY


def test_rows_are_independent():
    board = Board()
    board.grid[0][0] = PLAYER_1
    assert board.grid[1][0] == EMPTY


def test_new_board_starting_values():
    board = Board()
    assert board.current_player == PLAYER_1
    assert board.last_move is None
    assert board.move_count == 0


def test_str_shows_pieces():
    board = play_moves(Board(), [3, 4])
    text = str(board)
    assert isinstance(text, str)
    assert "X" in text
    assert "O" in text


def test_all_moves_legal_on_empty_board():
    assert Board().legal_moves() == [0, 1, 2, 3, 4, 5, 6]


def test_out_of_range_columns_are_invalid():
    board = Board()
    assert not board.is_valid_move(-1)
    assert not board.is_valid_move(COLS)


def test_full_column_is_not_legal():
    board = play_moves(Board(), [0, 0, 0, 0, 0, 0])
    assert not board.is_valid_move(0)
    assert board.legal_moves() == [1, 2, 3, 4, 5, 6]


def test_piece_falls_to_bottom():
    board = Board()
    row = board.play(3)
    assert row == BOTTOM
    assert board.grid[BOTTOM][3] == PLAYER_1


def test_pieces_stack():
    board = play_moves(Board(), [3, 3])
    assert board.grid[BOTTOM][3] == PLAYER_1
    assert board.grid[BOTTOM - 1][3] == PLAYER_2


def test_turns_alternate():
    board = Board()
    board.play(0)
    assert board.current_player == PLAYER_2
    board.play(1)
    assert board.current_player == PLAYER_1


def test_last_move_and_move_count_update():
    board = play_moves(Board(), [2, 4])
    assert board.last_move == (BOTTOM, 4)
    assert board.move_count == 2


def test_playing_full_column_raises_error():
    board = play_moves(Board(), [0, 0, 0, 0, 0, 0])
    got_error = False
    try:
        board.play(0)
    except ValueError:
        got_error = True
    assert got_error


def test_playing_out_of_range_raises_error():
    got_error = False
    try:
        Board().play(COLS)
    except ValueError:
        got_error = True
    assert got_error


def test_no_win_on_empty_board():
    board = Board()
    assert not board.check_win()
    assert board.winner() is None


def test_no_win_with_three_in_a_row():
    board = play_moves(Board(), [0, 0, 1, 1, 2, 2])
    assert not board.check_win()


def test_horizontal_win():
    board = play_moves(Board(), [0, 0, 1, 1, 2, 2, 3])
    assert board.check_win()
    assert board.winner() == PLAYER_1


def test_horizontal_win_when_last_piece_is_in_the_middle():
    board = play_moves(Board(), [0, 0, 1, 1, 3, 3, 2])
    assert board.check_win()
    assert board.winner() == PLAYER_1


def test_vertical_win():
    board = play_moves(Board(), [0, 1, 0, 1, 0, 1, 0])
    assert board.check_win()
    assert board.winner() == PLAYER_1


def test_diagonal_win_going_up_right():
    board = play_moves(Board(), [0, 1, 1, 2, 2, 3, 2, 3, 3, 6, 3])
    assert board.check_win()
    assert board.winner() == PLAYER_1


def test_diagonal_win_going_up_left():
    board = play_moves(Board(), [6, 5, 5, 4, 4, 3, 4, 3, 3, 0, 3])
    assert board.check_win()
    assert board.winner() == PLAYER_1


def test_player_2_can_win():
    board = play_moves(Board(), [0, 3, 6, 3, 0, 3, 6, 3])
    assert board.check_win()
    assert board.winner() == PLAYER_2


def test_no_wraparound_across_edges():
    board = play_moves(Board(), [6, 6, 0, 0, 1, 1, 2])
    assert not board.check_win()
    assert board.winner() is None


DRAW_MOVES = [
    0, 0, 0, 0, 0, 0,
    1, 1, 1, 1, 1, 1,
    4, 4, 4, 4, 4, 4,
    5,
    2, 2, 2, 2, 2, 2,
    3, 3, 3, 3, 3, 3,
    6, 6, 6, 6, 6, 6,
    5, 5, 5, 5, 5,
]


def test_new_board_is_not_over():
    board = Board()
    assert not board.is_draw()
    assert not board.is_game_over()


def test_full_board_with_no_winner_is_draw():
    board = play_moves(Board(), DRAW_MOVES)
    assert board.move_count == ROWS * COLS
    assert board.legal_moves() == []
    assert not board.check_win()
    assert board.is_draw()
    assert board.is_game_over()


def test_win_means_game_over_but_not_draw():
    board = play_moves(Board(), [0, 1, 0, 1, 0, 1, 0])
    assert board.is_game_over()
    assert not board.is_draw()


def test_copy_is_independent():
    board = play_moves(Board(), [3])
    copied = board.copy()
    copied.play(4)
    assert board.grid[BOTTOM][4] == EMPTY
    assert board.move_count == 1
    assert board.current_player == PLAYER_2
    assert board.last_move == (BOTTOM, 3)
