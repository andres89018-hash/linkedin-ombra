#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Andrés Valero (https://soyandresvalero.com)
"""Zero-friction root launcher for linkedin-ombra (no PYTHONPATH setup required)."""

from __future__ import annotations

import sys
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from ombra.cli import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
