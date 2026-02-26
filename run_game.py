#!/usr/bin/env python3
"""Big Mama's Pancake House — launch script.

Run with:  python run_game.py
"""

import sys
import os

# Ensure the repo root is on the path so the package can be imported
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pancake_house.game import run_game

if __name__ == "__main__":
    run_game()
