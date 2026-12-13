"""Die beiden Reiter: Modularität als Spin-Form (Newman) und die Rosenberg-Ersetzung eines Produkts aus drei Variablen. Reine Funktionen mit exakten Brüchen."""

import itertools
from fractions import Fraction

MOD_KANTEN = [(0, 1), (0, 2), (1, 2), (3, 4), (3, 5), (4, 5), (2, 3)]  # zwei Dreiecke, verbunden durch die Kante 2-3
MOD_N = 6


def modularitaet_definition(n, kanten, x) -> Fraction:
    """Newman: Summe über die beiden Gruppen von (Anteil der Kanten innerhalb) - (Anteil der Kantenenden in der Gruppe)^2."""
    m = len(kanten)
    grad = [sum(1 for e in kanten if i in e) for i in range(n)]
    q = Fraction(0)
    for gruppe in (0, 1):
        innen = [i for i in range(n) if x[i] == gruppe]
        if not innen:
            continue
        e_c = Fraction(sum(1 for i, j in kanten if x[i] == gruppe and x[j] == gruppe), m)
        a_c = Fraction(sum(grad[i] for i in innen), 2 * m)
        q += e_c - a_c * a_c
    return q


def modularitaet_spin(n, kanten, x) -> Fraction:
    """Spin-Form s^T B s / (4 m) mit B_ij = A_ij - k_i k_j / (2 m); B hat Zeilen- und Spaltensumme 0, also kein Feld."""
    m = len(kanten)
    grad = [sum(1 for e in kanten if i in e) for i in range(n)]
    adj = [[0] * n for _ in range(n)]
    for i, j in kanten:
        adj[i][j] = adj[j][i] = 1
    s = [2 * v - 1 for v in x]
    summe = sum((Fraction(adj[i][j]) - Fraction(grad[i] * grad[j], 2 * m)) * s[i] * s[j] for i in range(n) for j in range(n))
    return summe / (4 * m)


def beste_zweiteilungen(n=MOD_N, kanten=MOD_KANTEN) -> tuple:
    """(größte Modularität, Liste aller Belegungen x mit dieser Modularität) über alle 2^n Zweiteilungen."""
    beste, liste = None, []
    for x in itertools.product((0, 1), repeat=n):
        q = modularitaet_definition(n, kanten, x)
        if beste is None or q > beste:
            beste, liste = q, [x]
        elif q == beste:
            liste.append(x)
    return beste, liste


def rosenberg_strafe(x, y, w) -> int:
    """Strafterm für w = x y: 0 genau dann, wenn w = x y, sonst mindestens 1."""
    return x * y - 2 * x * w - 2 * y * w + 3 * w


def rosenberg_zeilen(M) -> list:
    """Für alle (x, y, z): gewollt -x y z gegen das Minimum über w von (-w z + M * Strafe(x, y, w)); Rückgabe Liste (x, y, z, gewollt, erreicht, stimmt, ws),
    `ws` = die Werte von w, die das Minimum erreichen."""
    M = Fraction(M).limit_denominator(100)
    zeilen = []
    for x, y, z in itertools.product((0, 1), repeat=3):
        werte = {w: -w * z + M * rosenberg_strafe(x, y, w) for w in (0, 1)}
        erreicht = min(werte.values())
        ws = tuple(w for w in (0, 1) if werte[w] == erreicht)
        zeilen.append((x, y, z, -x * y * z, float(erreicht), float(erreicht) == -x * y * z, ws))
    return zeilen


def verdict_rosenberg(M, zeilen) -> tuple:
    """(Art, Text): stimmt die kleinste Energie in allen 8 Zeilen, und ist das Minimum bei w = x y eindeutig?"""
    falsch = sum(1 for z in zeilen if not z[5])
    if falsch:
        return "error", f"Mit M = {str(M).replace('.', ',')} stimmt die kleinste Energie in {falsch} von {len(zeilen)} Zeilen nicht: die Ersetzung ist falsch."
    mehrdeutig = sum(1 for x, y, z, _, _, _, ws in zeilen if ws != (x * y,))
    if mehrdeutig:
        return "warning", (f"Mit M = {str(M).replace('.', ',')} stimmt die kleinste Energie in allen {len(zeilen)} Zeilen, aber in {mehrdeutig} Zeilen erreicht auch ein falsches w das Minimum: "
                           "ein Löser könnte w ≠ x y ausgeben.")
    return "success", f"Mit M = {str(M).replace('.', ',')} stimmt die kleinste Energie in allen {len(zeilen)} Zeilen, und das Minimum liegt immer bei w = x y."
