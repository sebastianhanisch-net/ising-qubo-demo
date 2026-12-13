"""Setzt die Texte mit Zahlen (Kernbotschaft, Befundtabellen, Grenzen) aus `isq_texte.py` in die README ein, zwischen die Marken `<!-- BEGIN name -->` und `<!-- END name -->`.

Aufruf (aus dem Demo-Ordner; Python des Test-venv, mit `< /dev/null`):  python tools/isq_readme_fill.py
`tests/test_claims.py` prüft, dass die Blöcke der README wortgleich den Funktionen entsprechen."""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import isq_texte as TX  # noqa: E402


def bloecke() -> dict:
    return {
        "kernbotschaft": TX.kernbotschaft(),
        "tabelle_maxcut_n": TX.tabelle_maxcut_n(),
        "tabelle_maxcut_p": TX.tabelle_maxcut_p(),
        "tabelle_nullgewinn": TX.tabelle_nullgewinn(),
        "tabelle_npp": TX.tabelle_npp(),
        "grenzen": TX.grenzen_tabelle().strip(),
        "annahmen": TX.annahmen_grenzen().strip(),
    }


def einsetzen(text: str) -> str:
    for name, inhalt in bloecke().items():
        muster = re.compile(rf"(<!-- BEGIN {name} -->\n).*?(\n?<!-- END {name} -->)", re.S)
        text, n = muster.subn(lambda m: m.group(1) + inhalt + "\n" + "<!-- END " + name + " -->", text)
        assert n == 1, name
    return text


if __name__ == "__main__":
    datei = ROOT / "README.md"
    datei.write_text(einsetzen(datei.read_text(encoding="utf-8")), encoding="utf-8", newline="\n")
    print("README.md aktualisiert")
