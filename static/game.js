const ROWS = 6;
const COLS = 7;
const EMPTY = 0;
const YOU = 1;
const COMPUTER = 2;

const boardElement = document.getElementById("board");
const statusElement = document.getElementById("status");
const levelElement = document.getElementById("level");
const newGameButton = document.getElementById("new-game");

const columnButtons = [];
const cellElements = [];

let grid = [];
let moves = [];
let waiting = false;
let gameOver = false;
let gameNumber = 0;

let pythonReady = false;
let nextRequestId = 1;
const pendingRequests = {};
let worker = null;
try {
  worker = new Worker("python_worker.js");
} catch (error) {
  worker = null;
}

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
  worker.onerror = function () {
    if (!pythonReady) {
      showStatus("Couldn't load the computer player. Check your internet connection and reload the page.");
    }
  };
}

function buildBoard() {
  for (let row = 0; row < ROWS; row++) {
    cellElements.push([]);
  }
  for (let col = 0; col < COLS; col++) {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "column";
    button.setAttribute("aria-label", "Column " + col);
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

function pause(milliseconds) {
  return new Promise(function (resolve) {
    setTimeout(resolve, milliseconds);
  });
}

function sendMove(col) {
  return new Promise(function (resolve, reject) {
    const id = nextRequestId;
    nextRequestId = nextRequestId + 1;
    pendingRequests[id] = { resolve: resolve, reject: reject };
    worker.postMessage({ id: id, moves: moves, column: col, level: levelElement.value });
  });
}

async function play(col) {
  if (!pythonReady || waiting || gameOver || grid[0][col] !== EMPTY) {
    return;
  }
  const thisGame = gameNumber;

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
    const answers = await Promise.all([sendMove(col), pause(400)]);
    result = answers[0];
  } catch (error) {
    if (thisGame !== gameNumber) {
      return;
    }
    grid[row][col] = EMPTY;
    waiting = false;
    draw(null, []);
    showStatus("Something went wrong: " + error.message);
    return;
  }

  if (thisGame !== gameNumber) {
    return;
  }

  grid = result.grid;
  moves = result.moves;
  gameOver = result.game_over;
  waiting = false;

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

buildBoard();
newGameButton.addEventListener("click", newGame);
levelElement.addEventListener("change", newGame);
newGame();
if (worker === null) {
  showStatus("This page can't run when opened as a file. Run python build_site.py and follow its instructions.");
} else {
  showStatus("Loading the computer player… (the first visit can take a few seconds)");
}
