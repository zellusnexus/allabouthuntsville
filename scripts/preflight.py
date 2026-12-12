#!/usr/bin/env python3
"""Run offline release checks from a clean or candidate checkout."""
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]
py=sys.executable
for name,args in (
    ("site_navigation.py",["--check"]),("test-navigation.py",[]),
    ("build-events.py",["--check"]),("build-not-found.py",["--check"]),("build-resources.py",["--check"]),("build-category-picks.py",["--check"]),("build-directory.py",["--check"]),("build-business.py",["--check"]),("test-business.py",[]),("build-index.py",["--check"]),
    ("test-directory-guides.py",[]),("test-directory-pipeline.py",[]),("test-event-pipeline.py",[]),("test-editor-review.py",[])):
    subprocess.run([py,"-B","scripts/"+name,*args],cwd=ROOT,check=True)
for name in ("search","draft","home","calendar","event-picks","directory-filters"):
    subprocess.run(["node",f"scripts/test-{name}.cjs"],cwd=ROOT,check=True)
print("Preflight passed. No network operations or publication.")
