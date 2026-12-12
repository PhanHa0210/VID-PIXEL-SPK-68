"""Install project dependencies in local virtual environments."""

import argparse
import os
from pathlib import Path
import subprocess
import venv


ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / ".tools"
DEPS = (
    ("chipgen", "https://github.com/888wing/8bit-music-generator.git", None,
     "skills/chipgen/scripts/chipgen.js"),
    ("sfx-tool", "https://github.com/OpenRootdev/sfx-tool.git",
     "b99862427f3ec39c9a99e95cf89116d800021379", "bin/sfx-tool.js"),
)


def python_in(folder):
    return folder / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def install_python(folder, requirements):
    if not python_in(folder).is_file():
        venv.EnvBuilder(with_pip=True).create(folder)
    subprocess.run([str(python_in(folder)), "-m", "pip", "install", "-r", str(ROOT / requirements)], check=True)


def install_tools():
    TOOLS.mkdir(exist_ok=True)
    for folder, url, revision, entry in DEPS:
        target = TOOLS / folder
        if not target.exists():
            subprocess.run(["git", "clone", url, str(target)], check=True)
            if revision:
                subprocess.run(["git", "-C", str(target), "checkout", "--detach", revision], check=True)
        if not (target / entry).is_file():
            raise FileNotFoundError(target / entry)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--voice", action="store_true", help="Install optional VieNeu-TTS in a separate environment.")
    args = parser.parse_args()
    install_python(ROOT / ".venv", "requirements.txt")
    install_tools()
    if args.voice:
        install_python(ROOT / ".vieneu-runtime", "requirements-voice.txt")


if __name__ == "__main__":
    main()
