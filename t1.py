"""Lanciatore di T1: funziona anche in modalità isolata (python -I), da qualsiasi cartella.

    python t1.py <comando> [opzioni]      (equivale a: python -m t1_system ...)
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
os.chdir(HERE)

from t1_system.__main__ import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main())
