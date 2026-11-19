#!/usr/bin/env python3
"""Start FontPL po pełnej ścieżce: python /sciezka/FontPL/run_fontpl.py sprawdz font.ttf"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from fontpl.cli import main  # noqa: E402

sys.exit(main())
