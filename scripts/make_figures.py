"""Gera as figuras em figures/. Rode antes scripts/analyze.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from sandpile.plots import main  # noqa: E402

if __name__ == "__main__":
    main()
