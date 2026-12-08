import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_doctor_runs_and_reports_safety_controls():
    env = dict(os.environ, POPPYVILLE_DOCTOR_SKIP_TESTS="1")
    r = subprocess.run([sys.executable, str(ROOT / "scripts/doctor.py")], capture_output=True, text=True, env=env, timeout=120)
    assert "Poppyville setup check" in r.stdout
    assert "Publishing safety (pause ON, automation OFF)" in r.stdout
    assert "OK   Project folder complete" in r.stdout
    assert r.returncode in (0, 1)
