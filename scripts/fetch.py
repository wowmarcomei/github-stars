#!/usr/bin/env python3
"""Dry-run wrapper. Weekly writes go through scripts/sync.py."""
import subprocess
import sys
from pathlib import Path

script = Path(__file__).with_name("sync.py")
raise SystemExit(subprocess.call([sys.executable, str(script), "--check", *sys.argv[1:]]))
