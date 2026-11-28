# Connect Four AI: Undergrad Research Project

## About me
- This is my first coding project and my first time using Claude Code.
- I'm new to Claude and VS code, so explain new concepts when they come up.

## The project
- Building a Connect Four player that combines rule-based strategy with a neural network.
- Self-directed undergrad research; I want to understand all of the code.
- The rule-based player's strategy plan is in docs/strategy.md.

## How to help me
- I write the code. Give hints and explanations before full solutions.
- Only write code for me when I explicitly ask.
- When reviewing my code, point out problems and let me try to fix them first.
- Keep explanations short and use simple examples.
- Ask before creating, deleting, or changing files.

## Project info
- Language: Python, edited in VS Code on Windows (PowerShell terminal)
- Game rules: connect4/board.py. Players: connect4/players/ (each has choose_move(board) -> column)
- Board convention: grid[row][col], row 0 = top, 0 = empty, 1 = player 1 (X), 2 = player 2 (O)
- Play a game: `python play.py`
- Run tests: `python -m pytest -v` (tests/test_board.py was written by Claude as the spec for board.py)