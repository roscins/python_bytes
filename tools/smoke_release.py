"""Check that an unzipped release starts.

Usage:
    python tools/smoke_release.py dist/python-bytes-v0.9-beta.zip

The zip is unpacked into a new temporary folder, which is also used as the
home folder, so nothing of yours is read or written. The game is started with
--plain and with --accessible, begins a new game, shows the map and quits.
"""

import os
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

# Start a new game (Enter takes the offered choice), look at the map, leave.
TYPED_LINES = "\nmap\n:quit\n"
MODES = ["--plain", "--accessible"]
TIME_LIMIT_SECONDS = 120


def start_game(game_folder, home_folder, mode):
    """Play the typed lines in the unzipped game; return a list of problems."""
    save_path = home_folder / f"save{mode}.json"
    environment = dict(os.environ, HOME=str(home_folder), USERPROFILE=str(home_folder),
                       PYTHONUTF8="1")
    # The game must find its own files, not those of the source folder.
    environment.pop("PYTHONPATH", None)
    result = subprocess.run(
        [sys.executable, "play.py", mode, "--save", str(save_path)],
        cwd=game_folder, env=environment, input=TYPED_LINES, capture_output=True,
        encoding="utf-8", errors="replace", timeout=TIME_LIMIT_SECONDS)
    problems = []
    if result.returncode != 0:
        problems.append(f"{mode}: exit code {result.returncode}\n{result.stderr}")
    if "Goodbye, technician." not in result.stdout:
        problems.append(f"{mode}: the game did not say goodbye\n{result.stdout[-2000:]}")
    if not save_path.is_file():
        problems.append(f"{mode}: no save file was written")
    return problems


def smoke_test(zip_path):
    """Unpack the zip and start the game in every mode; return a list of problems."""
    with tempfile.TemporaryDirectory() as folder:
        unpacked = Path(folder) / "unpacked"
        home = Path(folder) / "home"
        home.mkdir()
        with zipfile.ZipFile(zip_path) as release:
            release.extractall(unpacked)
        folders = list(unpacked.iterdir())
        if len(folders) != 1:
            return ["the zip must hold exactly one folder"]
        problems = []
        for mode in MODES:
            problems.extend(start_game(folders[0], home, mode))
        return problems


def main(argv=None):
    """Test the zip named on the command line; return 0 if it starts, else 1."""
    arguments = sys.argv[1:] if argv is None else argv
    if len(arguments) != 1:
        print("usage: python tools/smoke_release.py RELEASE.zip")
        return 2
    problems = smoke_test(Path(arguments[0]))
    for problem in problems:
        print(problem)
    if problems:
        return 1
    print("The release starts.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
