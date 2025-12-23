"""
Helpers to run the PacketSniffer capture and processing scripts
from the main project. Provides lightweight wrappers to run the
existing scripts and to load the produced CSV for downstream
analysis in the Streamlit app.

This module purposely keeps things simple and uses subprocess to
invoke the provided scripts in `PacketSniffer/`.
"""
import subprocess
import sys
import os
import pandas as pd
from typing import Tuple


def run_script(script_rel_path: str, cwd: str = None, timeout: int = 600) -> Tuple[int, str, str]:
    """
    Run a Python script and return (returncode, stdout, stderr).

    Args:
        script_rel_path: script path relative to project root or absolute
        cwd: working directory to run in (defaults to project root)
        timeout: seconds to wait before terminating the script
    """
    if not os.path.isabs(script_rel_path):
        script_path = os.path.abspath(script_rel_path)
    else:
        script_path = script_rel_path

    if not os.path.exists(script_path):
        return (1, '', f"Script not found: {script_path}")

    cmd = [sys.executable, script_path]

    try:
        proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout)
        return (proc.returncode, proc.stdout, proc.stderr)
    except subprocess.TimeoutExpired as e:
        return (2, e.stdout or '', f"Timeout: {e}")
    except Exception as e:
        return (3, '', str(e))


def load_capture_csv(csv_path: str):
    """Load the NSL-KDD CSV produced by the capture script into a DataFrame."""
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"CSV not found: {csv_path}")
    df = pd.read_csv(csv_path)
    return df


def find_project_root(start_path: str = None) -> str:
    """Return the project root (directory that contains app.py)."""
    if start_path is None:
        start_path = os.path.abspath(os.getcwd())
    cur = start_path
    while True:
        if os.path.exists(os.path.join(cur, 'app.py')):
            return cur
        parent = os.path.dirname(cur)
        if parent == cur:
            # reached filesystem root
            return start_path
        cur = parent
