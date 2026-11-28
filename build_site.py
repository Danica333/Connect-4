import json
import os
import shutil

SITE_FOLDER = "site"
WEB_FOLDER = "static"
BUNDLE_NAME = "python_files.json"


def python_files():
    paths = []
    for folder, subfolders, files in os.walk("connect4"):
        for name in files:
            if name.endswith(".py"):
                path = os.path.join(folder, name)
                paths.append(path.replace("\\", "/"))
    paths.sort()
    paths.append("web_game.py")
    return paths


def main():
    os.chdir(os.path.dirname(os.path.abspath(__file__)))

    if os.path.exists(SITE_FOLDER):
        shutil.rmtree(SITE_FOLDER)
    shutil.copytree(WEB_FOLDER, SITE_FOLDER)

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


if __name__ == "__main__":
    main()
