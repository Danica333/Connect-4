// game.js: makes the game page work. This is JavaScript, the language web
// browsers run. It draws the board, and when you click a column it sends the
// game so far to python_worker.js, which runs your Python code (web_game.py
// and the connect4 package) right here in the browser. The worker plays your
// move and the computer's reply, then sends back the new board.
//
// A few JavaScript basics, compared with Python:
//   const x = 5;   a name that never changes      let x = 5;   one that can
//   function f(a) { ... }   is like   def f(a): ...
//   ===  is like Python's ==      !==  is like !=      ||  is or     &&  is and
//   null is like Python's None. Lines end with ; and blocks use { } instead of indents.

const ROWS = 6;
const COLS = 7;
const EMPTY = 0;
const YOU = 1;       // player 1 (X), same numbers as board.py
const COMPUTER = 2;  // player 2 (O)

// Parts of the page, found by their id="..." in index.html.
const boardElement = document.getElementById("board");
const statusElement = document.getElementById("status");
const levelElement = document.getElementById("level");
const newGameButton = document.getElementById("new-game");

// The page elements for the board, filled in by buildBoard():
// columnButtons[col] and cellElements[row][col].
const columnButtons = [];
const cellElements = [];

// The current game.
let grid = [];          // grid[row][col], same layout as board.py: row 0 is the top
let moves = [];         // every column played so far, in order
let waiting = false;    // true while the computer is thinking
let gameOver = false;
let gameNumber = 0;     // goes up by 1 for each new game (see play())

// The Python side. Loading it takes a few seconds, so clicks wait until it's ready.
let pythonReady = false;
let nextRequestId = 1;
// Moves sent to the worker and not answered yet: request id -> what to do with the answer.
const pendingRequests = {};
let worker = null;
try {
  worker = new Worker("python_worker.js");
} catch (error) {
  // Browsers refuse to start a worker on a page opened straight from a file
  // (a file:// address). It has to come from a web server, even a local one.
  worker = null;
}

// Runs whenever the worker sends a message back.
function handleWorkerMessage(event) {
  const message = event.data;
  if (message.type === "ready") {
    pythonReady = true;
    draw(null, []);
    showStatus("Your turn: click a column.");
  } else if (message.type === "failed") {
    showStatus("Couldn't load the computer player. " + message.message);
  } else {
    const pending = pendingRequests[message.id];
    delete pendingRequests[message.id];
    if (message.type === "result") {
      pending.resolve(message.state);
    } else {
      pending.reject(new Error(message.message));
    }
  }
}

if (worker !== null) {
  worker.onmessage = handleWorkerMessage;
  // Runs if the worker itself crashes, e.g. Pyodide couldn't be downloaded.
  worker.onerror = function () {
    if (!pythonReady) {
      showStatus("Couldn't load the computer player. Check your internet connection and reload the page.");
    }
  };
}

// Make the 7 column buttons, each holding 6 cells. Runs once, when the page opens.
function buildBoard() {
  for (let row = 0; row < ROWS; row++) {
    cellElements.push([]);
  }
  for (let col = 0; col < COLS; col++) {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "column";
    button.setAttribute("aria-label", "Column " + col);
    // When this column is clicked, play it.
    button.addEventListener("click", function () {
      play(col);
    });
    for (let row = 0; row < ROWS; row++) {
      const cell = document.createElement("div");
      cell.className = "cell";
      button.appendChild(cell);
      cellElements[row].push(cell);
    }
    columnButtons.push(button);
    boardElement.appendChild(button);
  }
}

// Return a grid with every cell EMPTY, like Board() in board.py.
function emptyGrid() {
  const newGrid = [];
  for (let row = 0; row < ROWS; row++) {
    const cells = [];
    for (let col = 0; col < COLS; col++) {
      cells.push(EMPTY);
    }
    newGrid.push(cells);
  }
  return newGrid;
}

// Show `grid` on the page. `newCell` ([row, col], or null for none) gets the
// falling animation, and each cell in `winningCells` gets a ring.
function draw(newCell, winningCells) {
  for (let row = 0; row < ROWS; row++) {
    for (let col = 0; col < COLS; col++) {
      const cell = cellElements[row][col];
      let classes = "cell";
      if (grid[row][col] === YOU) {
        classes = classes + " you";
      } else if (grid[row][col] === COMPUTER) {
        classes = classes + " computer";
      }
      if (newCell !== null && newCell[0] === row && newCell[1] === col) {
        classes = classes + " dropping";
        // How far above its spot the piece starts falling from (style.css uses this).
        cell.style.setProperty("--rows-above", row + 1);
      }
      for (const winning of winningCells) {
        if (winning[0] === row && winning[1] === col) {
          classes = classes + " winning";
        }
      }
      cell.className = classes;
    }
  }
  // A column can't be clicked once it's full or the game is over.
  for (let col = 0; col < COLS; col++) {
    columnButtons[col].disabled = gameOver || grid[0][col] !== EMPTY;
  }
  boardElement.classList.toggle("waiting", waiting || !pythonReady);
}

function showStatus(message) {
  statusElement.textContent = message;
}

function newGame() {
  gameNumber = gameNumber + 1;
  grid = emptyGrid();
  moves = [];
  waiting = false;
  gameOver = false;
  draw(null, []);
  if (pythonReady) {
    const level = levelElement.options[levelElement.selectedIndex].text;
    showStatus("New game on " + level + ". Your turn: click a column.");
  }
}

// Wait `milliseconds` before going on (used with await, see play()).
function pause(milliseconds) {
  return new Promise(function (resolve) {
    setTimeout(resolve, milliseconds);
  });
}

// Send the game so far and your move to the worker, and return its answer.
// A Promise is a value that arrives later; `await` waits for it without
// freezing the page.
function sendMove(col) {
  return new Promise(function (resolve, reject) {
    const id = nextRequestId;
    nextRequestId = nextRequestId + 1;
    pendingRequests[id] = { resolve: resolve, reject: reject };
    worker.postMessage({ id: id, moves: moves, column: col, level: levelElement.value });
  });
}

// You clicked column `col`: show your piece, then get and show the computer's reply.
// `async` lets this function use `await`.
async function play(col) {
  if (!pythonReady || waiting || gameOver || grid[0][col] !== EMPTY) {
    return;
  }
  const thisGame = gameNumber;

  // Show your piece right away, in the lowest empty cell of the column
  // (the same search as Board.play in board.py).
  let row = ROWS - 1;
  while (grid[row][col] !== EMPTY) {
    row = row - 1;
  }
  grid[row][col] = YOU;
  waiting = true;
  draw([row, col], []);
  showStatus("The computer is thinking…");

  let result;
  try {
    // Ask Python, and also wait at least 0.4 seconds, so your piece
    // finishes falling before the computer's appears.
    const answers = await Promise.all([sendMove(col), pause(400)]);
    result = answers[0];
  } catch (error) {
    if (thisGame !== gameNumber) {
      return;
    }
    // Take your piece back off the board and explain what went wrong.
    grid[row][col] = EMPTY;
    waiting = false;
    draw(null, []);
    showStatus("Something went wrong: " + error.message);
    return;
  }

  // If a new game started while we were waiting, this answer is for the old one.
  if (thisGame !== gameNumber) {
    return;
  }

  grid = result.grid;
  moves = result.moves;
  gameOver = result.game_over;
  waiting = false;

  // Animate the computer's piece, if it played one.
  let newCell = null;
  if (result.computer_column !== null) {
    newCell = result.last_move;
  }
  draw(newCell, result.winning_cells);

  if (result.winner === YOU) {
    showStatus("You win! Click New game to play again.");
  } else if (result.winner === COMPUTER) {
    showStatus("The computer wins. Click New game to try again.");
  } else if (gameOver) {
    showStatus("It's a draw: the board is full.");
  } else {
    showStatus("The computer played column " + result.computer_column + ". Your turn.");
  }
}

// Set everything up when the page opens.
buildBoard();
newGameButton.addEventListener("click", newGame);
levelElement.addEventListener("change", newGame);  // a new level starts a new game
newGame();
if (worker === null) {
  showStatus("This page can't run when opened as a file. Run python build_site.py and follow its instructions.");
} else {
  showStatus("Loading the computer player… (the first visit can take a few seconds)");
}
