"""Eingefrorene Messtabellen (`isq_eingefroren.json`, erzeugt von `tools/isq_make_tables.py`) und ihre Auswertung: Nachschlagen und Pooling.

Nichts wird hier gerechnet, was die Datei nicht schon enthält; Zellen sind (n, p, W) bei Max-Cut und (n, b) bei der Zahlenpartition."""

import json
from functools import lru_cache
from pathlib import Path

DATEI = Path(__file__).resolve().parent / "isq_eingefroren.json"


@lru_cache(maxsize=1)
def lade() -> dict:
    return json.loads(DATEI.read_text(encoding="utf-8"))


def maxcut_zelle(n: int, p: float, W: int) -> dict | None:
    for z in lade()["maxcut"]:
        if z["n"] == n and z["p"] == p and z["W"] == W:
            return z
    return None


def maxcut_zellen(n=None, p=None, W=None, p_min=None) -> list:
    return [z for z in lade()["maxcut"] if (n is None or z["n"] == n) and (p is None or z["p"] == p) and (W is None or z["W"] == W)
            and (p_min is None or z["p"] >= p_min)]


def gepoolt(zellen: list) -> tuple:
    """(entartet unter zusammenhängenden, zusammenhängend) über die Zellen."""
    return sum(z["entartet_zusammenhaengend"] for z in zellen), sum(z["zusammenhaengend"] for z in zellen)


def npp_zelle(n: int, b: int) -> dict | None:
    for z in lade()["npp"]:
        if z["n"] == n and z["b"] == b:
            return z
    return None


def npp_zellen(n=None) -> list:
    return [z for z in lade()["npp"] if n is None or z["n"] == n]


def kappa50(n: int) -> float | None:
    """Lage des Übergangs: erstes b/n, ab dem der Anteil „mehr als eine Zerlegung“ unter 0,5 fällt (lineare Interpolation zwischen den Zellen, nur b <= 20; grob, das Raster ist 0,1 bis 0,2 breit).
    None, wenn der Anteil in der ersten Zelle schon unter 0,5 liegt oder nie darunter fällt."""
    zellen = sorted(npp_zellen(n), key=lambda z: z["b"])
    xs = [z["b"] / n for z in zellen]
    ys = [z["bahnen_gt_1"] / z["N"] for z in zellen]
    if ys[0] < 0.5:
        return None
    for i in range(1, len(xs)):
        if ys[i] < 0.5 <= ys[i - 1]:
            return xs[i - 1] + (ys[i - 1] - 0.5) / (ys[i - 1] - ys[i]) * (xs[i] - xs[i - 1])
    return None
