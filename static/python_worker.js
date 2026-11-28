// python_worker.js: runs your Python game code in the background of the page.
//
// It's a "web worker": JavaScript that runs separately from the page, so the
// page doesn't freeze while the computer thinks. It loads Pyodide (Python for
// web browsers), copies your Python files into it, and then, each time game.js
// sends it a move, calls play_turn_json() in web_game.py and sends back the answer.

// Load Pyodide from a public CDN (a website that hosts code libraries).
// The first visit downloads about 10 MB; after that the browser keeps a copy.
importScripts("https://cdn.jsdelivr.net/npm/pyodide@0.29.5/pyodide.js");

let playTurn = null;  // web_game.play_turn_json, once everything has loaded

async function setUp() {
  const pyodide = await loadPyodide();

  // python_files.json holds all your Python files in one download, made by
  // build_site.py. It looks like {"connect4/board.py": "<the code>", ...}.
  const response = await fetch("python_files.json");
  if (!response.ok) {
    throw new Error("python_files.json is missing. Run python build_site.py first.");
  }
  const files = await response.json();

  // Copy each file into Pyodide's own pretend disk, keeping the folders.
  for (const path in files) {
    const folder = path.substring(0, path.lastIndexOf("/"));
    if (folder !== "") {
      pyodide.FS.mkdirTree(folder);
    }
    pyodide.FS.writeFile(path, files[path]);
  }

  // Let Python find the copied files, then import web_game.
  pyodide.runPython("import sys\nsys.path.insert(0, '.')\nimport web_game");
  playTurn = pyodide.pyimport("web_game").play_turn_json;
}

const ready = setUp();

// A Python error message includes the whole traceback. Keep just its last
// line, e.g. "ValueError: Column 7 is not a legal move".
function shortMessage(error) {
  const lines = String(error.message || error).trim().split("\n");
  return lines[lines.length - 1];
}

ready.then(
  function () {
    postMessage({ type: "ready" });
  },
  function (error) {
    postMessage({ type: "failed", message: shortMessage(error) });
  }
);

// game.js sends: { id, moves, column, level }. Reply with the new game, or an error.
onmessage = async function (event) {
  const request = event.data;
  try {
    await ready;
    const answer = playTurn(JSON.stringify(request));
    postMessage({ type: "result", id: request.id, state: JSON.parse(answer) });
  } catch (error) {
    postMessage({ type: "error", id: request.id, message: shortMessage(error) });
  }
};
