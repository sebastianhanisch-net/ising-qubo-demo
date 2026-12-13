"""Die Werkzeuge im Repo: `tools/isq_make_tables.py --check` rechnet die kleinen Zellen der eingefrorenen Datei neu und findet keine Abweichung; die README-Blöcke lassen sich neu einsetzen."""

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_check_rechnet_die_kleinen_zellen_neu_und_findet_nichts():
    env = {**os.environ, "OMP_NUM_THREADS": "1", "PYTHONUTF8": "1"}
    res = subprocess.run([sys.executable, str(ROOT / "tools" / "isq_make_tables.py"), "--check"], capture_output=True, text=True, encoding="utf-8", env=env, cwd=ROOT, timeout=170, stdin=subprocess.DEVNULL)
    assert res.returncode == 0, res.stdout + res.stderr
    assert "0 Fehler (davon 0 abweichende Zeilen" in res.stdout, res.stdout


def test_readme_fill_ist_idempotent():
    sys.path.insert(0, str(ROOT / "tools"))
    import isq_readme_fill as F

    text = (ROOT / "README.md").read_text(encoding="utf-8")
    assert F.einsetzen(text) == text
