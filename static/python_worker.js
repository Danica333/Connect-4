importScripts("https://cdn.jsdelivr.net/npm/pyodide@0.29.5/pyodide.js");

let playTurn = null;

async function setUp() {
  const pyodide = await loadPyodide();

  const response = await fetch("python_files.json");
  if (!response.ok) {
    throw new Error("python_files.json is missing. Run python build_site.py first.");
  }
  const files = await response.json();

  for (const path in files) {
    const folder = path.substring(0, path.lastIndexOf("/"));
    if (folder !== "") {
      pyodide.FS.mkdirTree(folder);
    }
    pyodide.FS.writeFile(path, files[path]);
  }

  pyodide.runPython("import sys\nsys.path.insert(0, '.')\nimport web_game");
  playTurn = pyodide.pyimport("web_game").play_turn_json;
}

const ready = setUp();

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
