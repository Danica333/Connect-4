# Connect Four AI

An undergrad research project: a Connect Four player that combines rule-based
strategy with a neural network.

## Getting started

**Set up your computer:** install Python and VS Code's Python extension,
create a virtual environment (`.venv`), then run
`python -m pip install -r requirements.txt`.

## Project layout

```
slopject/
├── README.md               you are here
├── CLAUDE.md               instructions for Claude Code
├── requirements.txt        Python packages this project needs
├── pytest.ini              settings for the test runner
├── play.py                 play a game in the terminal (run this file)
├── web_game.py             the Python side of the website (runs inside the browser)
├── build_site.py           makes site/, the website ready to try or share (run this file)
├── app.py                  the old, server-based website (no longer works with static/)
├── static/                 the web page: index.html, style.css, game.js, python_worker.js
├── site/                   the finished website, made by build_site.py (upload this)
├── generate_data.py        makes training examples for the neural network
├── train.py                trains the neural network on those examples
├── .vscode/                VS Code settings for this project
├── docs/
│   └── strategy.md         the rule-based player's strategy
├── connect4/               the main code (a Python "package")
│   ├── board.py            the game rules
│   └── players/
│       ├── human_player.py   you, typing moves
│       ├── random_player.py  picks random legal moves
│       ├── rule_player.py    follows docs/strategy.md
│       ├── minimax_player.py looks several moves ahead (also the network's teacher)
│       ├── neural_player.py  the neural network, and a player that uses it
│       ├── hybrid_player.py  rules for wins/blocks, the network for everything else
│       └── difficulty_player.py  the easy/medium/hard computer opponent in play.py
├── tests/
│   └── test_board.py       automatic checks for board.py
├── data/                   training examples (made by generate_data.py, not saved in Git)
└── checkpoints/            the trained network (made by train.py, not saved in Git)
```

## Everyday commands

Run these in the VS Code terminal (**Ctrl+`**), from the `slopject` folder:

| What | Command |
|---|---|
| Play a game | `python play.py` |
| Build the website (again after any code change) | `python build_site.py` |
| Try the website on this computer | `python -m http.server 8000 --directory site`, then open http://localhost:8000 |
| Run all tests | `python -m pytest` |
| Run tests for one file, with more detail | `python -m pytest tests/test_board.py -v` |
| Make training examples (about 10 minutes) | `python generate_data.py` |
| Train the neural network (after making examples) | `python train.py` |

Or use VS Code's buttons: the **▶ Run** button (top right) runs the open file,
and the **Testing** panel (beaker icon, left side) runs tests.

## Share the website

The website needs no server: your Python game code runs inside each
visitor's browser, using Pyodide (Python for web pages). So any free host for
plain files works. With GitHub Pages:

1. Run `python build_site.py`.
2. Sign in at github.com (a free account is enough), click **+** (top right),
   then **New repository**. Give it a name such as `connect-four`, choose
   **Public**, and click **Create repository**.
3. On the new repository's page, click **uploading an existing file**. Drag in
   the 5 files from INSIDE the `site` folder (not the folder itself), then
   click **Commit changes**.
4. Go to **Settings**, then **Pages**. Under "Branch", choose **main** and
   **/ (root)**, then click **Save**.
5. After a minute or two, the Pages settings show your site's address, like
   `https://your-name.github.io/connect-four/`. Share that link.

To update the website later, run `python build_site.py` again and upload the
files again (they replace the old ones). Everything in the repository is
public: that's the 5 website files, which include your game code, but not
your training data or trained network.
