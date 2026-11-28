ROWS = 6
COLS = 7
EMPTY = 0
PLAYER_1 = 1
PLAYER_2 = 2
WIN_LENGTH = 4

SYMBOLS = {EMPTY: ".", PLAYER_1: "X", PLAYER_2: "O"}

DIRECTIONS = [
    (0, 1),
    (1, 0),
    (1, 1),
    (1, -1),
]


def is_on_board(row, col):
    if row < 0 or row >= ROWS:
        return False
    if col < 0 or col >= COLS:
        return False
    return True


class Board:
    def __init__(self):
        self.grid = []
        for row in range(ROWS):
            new_row = []
            for col in range(COLS):
                new_row.append(EMPTY)
            self.grid.append(new_row)
        self.current_player = PLAYER_1
        self.last_move = None
        self.move_count = 0

    def __str__(self):
        text = ""
        for row in range(ROWS):
            for col in range(COLS):
                if col > 0:
                    text = text + " "
                cell = self.grid[row][col]
                text = text + SYMBOLS[cell]
            text = text + "\n"
        for col in range(COLS):
            if col > 0:
                text = text + " "
            text = text + str(col)
        return text

    def is_valid_move(self, col):
        if col < 0 or col >= COLS:
            return False
        if self.grid[0][col] == EMPTY:
            return True
        return False

    def legal_moves(self):
        moves = []
        for col in range(COLS):
            if self.is_valid_move(col):
                moves.append(col)
        return moves

    def play(self, col):
        if not self.is_valid_move(col):
            raise ValueError(f"Column {col} is not a legal move")

        row = ROWS - 1
        while self.grid[row][col] != EMPTY:
            row = row - 1

        self.grid[row][col] = self.current_player
        self.last_move = (row, col)
        self.move_count = self.move_count + 1

        if self.current_player == PLAYER_1:
            self.current_player = PLAYER_2
        else:
            self.current_player = PLAYER_1

        return row

    def count_in_direction(self, row, col, d_row, d_col, player):
        count = 0
        row = row + d_row
        col = col + d_col
        while is_on_board(row, col) and self.grid[row][col] == player:
            count = count + 1
            row = row + d_row
            col = col + d_col
        return count

    def check_win(self):
        if self.last_move is None:
            return False

        row = self.last_move[0]
        col = self.last_move[1]
        player = self.grid[row][col]
        for direction in DIRECTIONS:
            d_row = direction[0]
            d_col = direction[1]
            forward = self.count_in_direction(row, col, d_row, d_col, player)
            backward = self.count_in_direction(row, col, -d_row, -d_col, player)
            if 1 + forward + backward >= WIN_LENGTH:
                return True
        return False

    def winner(self):
        if not self.check_win():
            return None
        row = self.last_move[0]
        col = self.last_move[1]
        return self.grid[row][col]

    def is_draw(self):
        if self.move_count < ROWS * COLS:
            return False
        if self.check_win():
            return False
        return True

    def is_game_over(self):
        if self.check_win():
            return True
        return self.is_draw()

    def copy(self):
        new_board = Board()
        for row in range(ROWS):
            for col in range(COLS):
                new_board.grid[row][col] = self.grid[row][col]
        new_board.current_player = self.current_player
        new_board.last_move = self.last_move
        new_board.move_count = self.move_count
        return new_board
