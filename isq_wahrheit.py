"""Wahrheit aus der Definition des Problems, nie aus der Matrix Q: Schnitt aus der Kantenliste, |2 * Teilsumme - Summe|, unabhängige Mengen über
Nachbarschaftsmasken. Diese Datei wird von den anderen Stücken der Linie nicht kopiert (sie braucht eigene Prüfer für ihre Probleme).

Zustandsnummer k: Bit i von k ist x_i (wie in `isq_model`). Ganzzahlig (int64): Schnittgewichte und Teilsummen bleiben für n <= 22 und b <= 20 weit unter 2^63."""

import numpy as np

from isq_rng import SplitMix64


def schnitt(kanten, x) -> int:
    """Gewicht der Kanten, deren Enden verschieden belegt sind (eine einzelne Belegung x als Folge von 0 und 1)."""
    return sum(w for i, j, w in kanten if x[i] != x[j])


def schnitt_aller(n: int, kanten) -> np.ndarray:
    """Schnittgewicht jeder der 2^n Belegungen aus der Kantenliste (Bitoperationen auf der Zustandsnummer)."""
    k = np.arange(1 << n, dtype=np.int64)
    s = np.zeros(1 << n, dtype=np.int64)
    for i, j, w in kanten:
        s += w * (((k >> i) ^ (k >> j)) & 1)
    return s


def schnitt_nummern(nummern: np.ndarray, kanten) -> np.ndarray:
    """Schnittgewicht für ausgewählte Zustandsnummern (Stichprobe bei n über der Aufzählungsgrenze)."""
    k = np.asarray(nummern, dtype=np.int64)
    s = np.zeros(len(k), dtype=np.int64)
    for i, j, w in kanten:
        s += w * (((k >> i) ^ (k >> j)) & 1)
    return s


def zufalls_nummern(rng: SplitMix64, n: int, zahl: int) -> np.ndarray:
    """`zahl` gleichverteilte Zustandsnummern in 0..2^n - 1 (mit Zurücklegen)."""
    return np.array([rng.below(1 << n) for _ in range(zahl)], dtype=np.int64)


def npp_betrag_aller(a) -> np.ndarray:
    """|2 * Teilsumme - Summe| für alle 2^n Teilmengen (int64, Verdopplung der Teilsummen); Index k: Bit i = 1 heißt a_i in der Teilmenge."""
    s = np.zeros(1, dtype=np.int64)
    for v in a:
        s = np.concatenate([s, s + v])
    return np.abs(2 * s - sum(a))


def mis_groessen(n: int, kanten):
    """(Größe je Belegung oder -1, wenn nicht unabhängig; alpha = größte unabhängige Menge). Unabhängigkeit über Nachbarschaftsmasken."""
    k = np.arange(1 << n, dtype=np.int64)
    nachbarn = [0] * n
    for e in kanten:
        nachbarn[e[0]] |= 1 << e[1]
        nachbarn[e[1]] |= 1 << e[0]
    ok = np.ones(1 << n, dtype=bool)
    groesse = np.zeros(1 << n, dtype=np.int64)
    for i in range(n):
        ok &= ~((((k >> i) & 1) == 1) & ((k & nachbarn[i]) != 0))
        groesse += (k >> i) & 1
    groesse = np.where(ok, groesse, -1)
    return groesse, int(groesse.max())


def ist_unabhaengig(kanten, x) -> bool:
    """Eine einzelne Belegung x: keine Kante hat beide Enden in der Menge."""
    return all(not (x[e[0]] and x[e[1]]) for e in kanten)
