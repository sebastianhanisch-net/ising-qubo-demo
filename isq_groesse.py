"""Wie groß wird die Matrix? Variablen und Kopplungen je Problem, live aus der aufgestellten Matrix gezählt und gegen die Formel gehalten.

Eine Kopplung ist ein Eintrag oberhalb der Diagonale, der nicht null ist. Die Färbung steht hier nur zur Größenzählung (Variable x_{v,c}: Knoten v hat Farbe c);
Rundreise und Rucksack erscheinen in der App nur als Formelzeile mit dem Verweis auf das Stück zu den Übersetzungskosten."""

import numpy as np

import isq_model as M


def zaehle(Q) -> tuple:
    """(Variablen, Kopplungen) einer Matrix: Zahl der Zeilen und Zahl der Einträge über der Diagonale (nach Addition der Spiegelpaare), die nicht null sind."""
    Q = np.asarray(Q)
    U = np.triu(Q, 1) + np.tril(Q, -1).T
    return len(Q), int(np.count_nonzero(U))


def faerbung_qubo(n: int, kanten, k: int, A: float = 2.0):
    """Knotenfärbung mit k Farben: E = A sum_v (sum_c x_vc - 1)^2 + A sum_{(u,v)} sum_c x_uc x_vc, ohne die Konstante n A (die steht als zweiter Rückgabewert).
    Variable x_{v,c} hat die Nummer v * k + c. Rückgabe (Q, n A)."""
    nv = n * k
    Q = np.zeros((nv, nv))
    for v in range(n):
        for c in range(k):
            Q[v * k + c, v * k + c] = -A  # (sum x - 1)^2 = sum x^2 + 2 sum_{c<c'} x x' - 2 sum x + 1 mit x^2 = x
            for c2 in range(c + 1, k):
                Q[v * k + c, v * k + c2] += 2.0 * A
    for e in kanten:
        u, v = min(e[0], e[1]), max(e[0], e[1])
        for c in range(k):
            Q[u * k + c, v * k + c] += A
    return Q, float(A) * n


def formel_maxcut(n: int, m: int) -> tuple:
    """Max-Cut: n Variablen, m Kopplungen (eine je Kante)."""
    return n, m


def formel_npp(n: int) -> tuple:
    """Zahlenpartition: n Variablen, n (n - 1) / 2 Kopplungen (jedes Paar, denn alle a_i a_j sind positiv)."""
    return n, n * (n - 1) // 2


def formel_faerbung(n: int, m: int, k: int) -> tuple:
    """Färbung: n k Variablen, n k (k - 1) / 2 + m k Kopplungen (je Knoten ein Paar je zwei Farben, je Kante eine je Farbe)."""
    return n * k, n * (k * (k - 1) // 2) + m * k


def groessen_zeile(n: int, kanten, k: int, A: float = 2.0) -> list:
    """Drei Zeilen der Größentabelle (Problem, Variablen gezählt, Kopplungen gezählt, Variablen nach Formel, Kopplungen nach Formel) für denselben Graphen."""
    m = len(kanten)
    zeilen = []
    Q = M.maxcut_qubo(n, kanten)
    zeilen.append(("Max-Cut", *zaehle(Q), *formel_maxcut(n, m)))
    if n >= 1:
        a = list(range(1, n + 1))
        Qn, _ = M.npp_qubo(a)
        zeilen.append(("Zahlenpartition", *zaehle(Qn), *formel_npp(n)))
    Qf, _ = faerbung_qubo(n, kanten, k, A)
    zeilen.append((f"Färbung mit {k} Farben", *zaehle(Qf), *formel_faerbung(n, m, k)))
    return zeilen
