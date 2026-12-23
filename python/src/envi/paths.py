from pathlib import Path


# The envi repository: this file is python/src/envi/paths.py in it.
ENVI_DIR = Path(__file__).resolve().parents[3]

BASH_DIR = ENVI_DIR / "bash"
