"""
build_site.py: put everything the website needs into one folder, site/,
ready to try on this computer or to upload to a free web host (see README.md).

Run it: python build_site.py

Run it again after changing your Python game code or anything in static/,
so site/ has the latest version. site/ is deleted and rebuilt every time,
so don't edit or keep your own files in it.
"""

import json
import os
import shutil

# The folder this makes.
SITE_FOLDER = "site"
# The web page's own files (HTML, CSS, JavaScript), copied as they are.
WEB_FOLDER = "static"
# The file in site/ that holds all the Python code (see python_worker.js).
BUNDLE_NAME = "python_files.json"


def python_files():
    """Return the path of every .py file in the connect4 package, plus web_game.py."""
    paths = []
    # os.walk visits a folder and all the folders inside it. For each one it
    # gives the folder's path, the folders in it, and the files in it.
    for folder, subfolders, files in os.walk("connect4"):
        for name in files:
            if name.endswith(".py"):
                path = os.path.join(folder, name)
                # Windows writes paths with \, but the browser expects /.
                paths.append(path.replace("\\", "/"))
    paths.sort()
    paths.append("web_game.py")
    return paths


def main():
    # Work in the project folder (where this file is), wherever the terminal is.
    os.chdir(os.path.dirname(os.path.abspath(__file__)))

    # Start from a fresh copy of static/, so no old files are left behind.
    if os.path.exists(SITE_FOLDER):
        shutil.rmtree(SITE_FOLDER)
    shutil.copytree(WEB_FOLDER, SITE_FOLDER)

    # Put all the Python files into one JSON file: {"connect4/board.py": "<the code>", ...}
    bundle = {}
    for path in python_files():
        with open(path, encoding="utf-8") as file:
            bundle[path] = file.read()
    with open(os.path.join(SITE_FOLDER, BUNDLE_NAME), "w", encoding="utf-8") as file:
        json.dump(bundle, file)

    print(f"Built {SITE_FOLDER}/: the web page plus {len(bundle)} Python files.")
    print()
    print("Try it on this computer:")
    print(f"    python -m http.server 8000 --directory {SITE_FOLDER}")
    print("then open http://localhost:8000 (press Ctrl+C in the terminal to stop).")
    print()
    print(f"Share it: upload everything inside {SITE_FOLDER}/ to a web host.")
    print('See "Share the website" in README.md.')


# Only runs when you run this file directly (python build_site.py).
if __name__ == "__main__":
    main()
