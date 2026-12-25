"""Build the release zip of Python Bytes.

Usage:
    python tools/build_release.py [--version v0.9-beta] [--output dist]

The zip holds one folder, python-bytes-<version>, with everything needed to
play: `python play.py` inside it starts the game. Tests, developer tools and
design notes are left out. See docs/design/release-zip.md.
"""

import argparse
import sys
import zipfile
from pathlib import Path

PROJECT_FOLDER = Path(__file__).resolve().parent.parent
DEFAULT_VERSION = "v0.9-beta"

# The folders the game reads while it runs, and the single files that go along.
GAME_FOLDERS = ["engine", "render", "grader", "runner", "levels", "art"]
GAME_FILES = ["play.py", "README.md", "LICENSE", "docs/player-handbook.md"]

# What Python or an editor leaves behind in those folders.
SKIPPED_SUFFIXES = [".pyc", ".pyo", ".swp", ".orig"]


def is_wanted(path):
    """Return True if this file, relative to the project folder, belongs in the zip."""
    if "__pycache__" in path.parts or path.suffix in SKIPPED_SUFFIXES:
        return False
    return not any(part.startswith(".") and part != ".gitkeep" for part in path.parts)


def release_files(project_folder=PROJECT_FOLDER):
    """Return the files of the release, as sorted paths relative to the project folder.

    Raises FileNotFoundError if a folder or file the game needs is missing.
    """
    found = []
    for name in GAME_FILES:
        if not (project_folder / name).is_file():
            raise FileNotFoundError(f"missing file: {name}")
        found.append(Path(name))
    for name in GAME_FOLDERS:
        folder = project_folder / name
        if not folder.is_dir():
            raise FileNotFoundError(f"missing folder: {name}")
        for path in folder.rglob("*"):
            relative = path.relative_to(project_folder)
            if path.is_file() and is_wanted(relative):
                found.append(relative)
    return sorted(found)


def build_zip(output_folder, version=DEFAULT_VERSION, project_folder=PROJECT_FOLDER):
    """Write python-bytes-<version>.zip in `output_folder` and return its path."""
    name = f"python-bytes-{version}"
    output_folder.mkdir(parents=True, exist_ok=True)
    zip_path = output_folder / f"{name}.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as release:
        for relative in release_files(project_folder):
            release.write(project_folder / relative, f"{name}/{relative.as_posix()}")
    return zip_path


def main(argv=None):
    """Build the zip from the command line and return the exit code."""
    parser = argparse.ArgumentParser(description="Build the release zip of Python Bytes.")
    parser.add_argument("--version", default=DEFAULT_VERSION, help="default: %(default)s")
    parser.add_argument("--output", default=str(PROJECT_FOLDER / "dist"), metavar="FOLDER")
    arguments = parser.parse_args(argv)
    print(build_zip(Path(arguments.output), arguments.version))
    return 0


if __name__ == "__main__":
    sys.exit(main())
