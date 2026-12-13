"""Orakel-Tests gegen die Definition: reines Python mit exakten Brüchen, ohne numpy und ohne die Auflistung der Module (isq_model rechnet mit Halbierung und Matrixprodukt).

Geprüft wird jede Größe aus den Annahmen neu: QUBO-Energie durch Einsetzen von x = (1+s)/2, Schnitt durch Zählen der Kanten, Zahlenpartition durch Aufsummieren der Teilmenge,
Grundzustände und Bahnen durch Aufzählen. Ein Prüfer mit derselben Funktion wie das Modul würde Definitionsfehler nicht finden."""

import itertools
import random
from fractions import Fraction as F

import numpy as np
import pytest

import isq_entartung as ENT
import isq_model as M


def e_qubo(Q, c, x):
    n = len(x)
    return F(c) + sum(F(Q[i][j]) * x[i] * x[j] for i in range(n) for j in range(i, n))


def e_ising(h, J, c, s):
    n = len(s)
    return F(c) + sum(F(h[i]) * s[i] for i in range(n)) + sum(F(J[i][j]) * s[i] * s[j] for i in range(n) for j in range(i + 1, n))


def zufallsgraph(rng, n, p, W):
    return [(i, j, rng.randint(1, W)) for i in range(n) for j in range(i + 1, n) if rng.random() < p]


def komponenten_bfs(n, kanten):
    nachbarn = {i: set() for i in range(n)}
    for i, j, _ in kanten:
        nachbarn[i].add(j)
        nachbarn[j].add(i)
    gesehen, zahl = set(), 0
    for start in range(n):
        if start in gesehen:
            continue
        zahl += 1
        stapel = [start]
        while stapel:
            v = stapel.pop()
            if v in gesehen:
                continue
            gesehen.add(v)
            stapel.extend(nachbarn[v] - gesehen)
    return zahl


def schnitt(kanten, x):
    return sum(w for i, j, w in kanten if x[i] != x[j])


def test_umrechnung_durch_einsetzen_fuer_alle_belegungen():
    for seed in range(40):
        rng = random.Random(seed)
        n = rng.randint(2, 7)
        Q = [[rng.randint(-5, 5) if j >= i else 0 for j in range(n)] for i in range(n)]
        c = rng.randint(-3, 3)
        h, J, cc = M.qubo_zu_ising(np.array(Q, dtype=float), float(c))
        for x in itertools.product((0, 1), repeat=n):
            s = [2 * v - 1 for v in x]
            assert e_qubo(Q, c, x) == e_ising(h, J, cc, s), (seed, x)
        Q2, c2 = M.ising_zu_qubo(h, J, cc)
        assert np.array_equal(Q2, np.array(Q, dtype=float)) and c2 == c, seed


def test_energien_der_module_gleich_der_schleife():
    for seed in range(20):
        rng = random.Random(100 + seed)
        n = rng.randint(2, 8)
        Q = [[rng.randint(-9, 9) if j >= i else 0 for j in range(n)] for i in range(n)]
        E = M.energien_qubo(np.array(Q, dtype=float), 2.0)
        for k in range(1 << n):
            x = [(k >> i) & 1 for i in range(n)]
            assert E[k] == e_qubo(Q, 2, x), (seed, k)


def test_maxcut_energie_ist_minus_schnitt_und_ising_ohne_feld():
    for seed in range(40):
        rng = random.Random(200 + seed)
        n = rng.randint(2, 8)
        kanten = zufallsgraph(rng, n, rng.choice([0.2, 0.5, 0.9]), rng.choice([1, 3, 100]))
        Q = M.maxcut_qubo(n, kanten)
        h, J, cc = M.qubo_zu_ising(Q)
        assert not h.any()
        for x in itertools.product((0, 1), repeat=n):
            s = [2 * v - 1 for v in x]
            assert e_qubo(Q, 0, x) == -schnitt(kanten, x) == e_ising(h, J, cc, s), (seed, x)


def test_zahlenpartition_energie_ist_das_quadrat_der_differenz():
    for seed in range(30):
        rng = random.Random(300 + seed)
        n = rng.randint(2, 8)
        a = rng.sample(range(1, 2 ** rng.randint(max(3, (n - 1).bit_length()), 12) + 1), n)
        Q, c = M.npp_qubo(a)
        for x in itertools.product((0, 1), repeat=n):
            diff = sum(a[i] * (1 if x[i] else -1) for i in range(n))
            assert e_qubo(Q, c, x) == diff * diff, (seed, x)


def test_unabhaengige_menge_energie():
    for seed in range(30):
        rng = random.Random(400 + seed)
        n = rng.randint(2, 8)
        kanten = zufallsgraph(rng, n, 0.4, 1)
        A = 2
        Q = M.mis_qubo(n, kanten, float(A))
        for x in itertools.product((0, 1), repeat=n):
            innen = sum(1 for i, j, _ in kanten if x[i] and x[j])
            assert e_qubo(Q, 0, x) == -sum(x) + A * innen, (seed, x)


def test_grundzustaende_bahnen_und_nullgewinn_gegen_aufzaehlung():
    """Reine Aufzählung: g, Zahl der Komponenten (Breitensuche), Bahnen = g / 2^Komponenten; Nullgewinn-Satz an 200 Zufallsgraphen mit isolierten Knoten."""
    mit_nullgewinn = 0
    for seed in range(200):
        rng = random.Random(500 + seed)
        n = rng.randint(2, 9)
        kanten = zufallsgraph(rng, n, rng.choice([0.15, 0.3, 0.6, 0.9]), rng.choice([1, 1, 3]))
        zustaende = list(itertools.product((0, 1), repeat=n))
        werte = {x: schnitt(kanten, x) for x in zustaende}
        beste = max(werte.values())
        gs = [x for x in zustaende if werte[x] == beste]
        komp = komponenten_bfs(n, kanten)
        assert len(gs) % (2 ** komp) == 0
        bahnen = len(gs) // 2 ** komp
        grad = [sum(1 for e in kanten if v in e[:2]) for v in range(n)]
        hat_nullgewinn = any(grad[v] > 0 and schnitt(kanten, x[:v] + (1 - x[v],) + x[v + 1:]) == beste for x in gs for v in range(n))
        if hat_nullgewinn:
            mit_nullgewinn += 1
            assert bahnen > 1, (seed, kanten)  # der Satz: ein Knoten mit Kante und Flip-Gewinn null in einem Grundzustand erzwingt eine zweite Bahn
        r = ENT.maxcut_auswerten(n, kanten)
        assert (r["g"], r["komponenten"], r["bahnen"]) == (len(gs), komp, bahnen), seed
    assert mit_nullgewinn >= 20  # der Satz wird an vielen Fällen geprüft, nicht nur leer


def test_nullgewinn_satz_gilt_nicht_ohne_die_gradbedingung():
    """Gegenbeispiel H11: eine Kante plus ein isolierter Knoten: g = 4, Bahnen 1; der isolierte Knoten hat Flip-Gewinn null, aber keine zweite Bahn."""
    kanten = [(0, 1, 1)]
    zustaende = list(itertools.product((0, 1), repeat=3))
    beste = max(schnitt(kanten, x) for x in zustaende)
    gs = [x for x in zustaende if schnitt(kanten, x) == beste]
    assert len(gs) == 4 and komponenten_bfs(3, kanten) == 2 and len(gs) // 4 == 1
    r = ENT.maxcut_auswerten(3, kanten)
    assert (r["g"], r["komponenten"], r["bahnen"]) == (4, 2, 1)
    maske = ENT.nullgewinn_maske(3, kanten, M.zustaende_bits(r["grundzustaende"], 3))
    assert not maske[:, 2].any()  # der isolierte Knoten zählt nicht als Nullgewinn-Knoten


def test_zahlenpartition_zerlegungen_gegen_aufzaehlung():
    for seed in range(30):
        rng = random.Random(600 + seed)
        n = rng.randint(3, 9)
        b = rng.randint(max(2, (n - 1).bit_length()), 9)
        a = rng.sample(range(1, 2 ** b + 1), n)
        diffs = {x: abs(sum(a[i] * (1 if x[i] else -1) for i in range(n))) for x in itertools.product((0, 1), repeat=n)}
        beste = min(diffs.values())
        g = sum(1 for d in diffs.values() if d == beste)
        r = ENT.npp_auswerten(a)
        assert (r["g"], r["bahnen"]) == (g, g // 2), seed


def test_matrixpruefer_verweigert_zu_grosse_zahlen():
    with pytest.raises(ValueError):
        M.npp_qubo([2 ** 21, 1, 2])
    Q, c = M.npp_qubo([2 ** 20, 1, 2])  # genau an der Grenze geht es noch
    assert c == (2 ** 20 + 3) ** 2


def test_unabhaengige_menge_hat_ein_feld_und_keine_spiegelung():
    kanten = [(i, (i + 1) % 5, 1) for i in range(5)]
    h, J, _ = M.qubo_zu_ising(M.mis_qubo(5, kanten, 2.0))
    assert np.all(h == 0.5)  # h_i = -1/2 + A * Grad / 4 = -1/2 + 2 * 2 / 4
    E = M.energien_qubo(M.mis_qubo(5, kanten, 2.0))
    _, gs = M.grundzustaende(E)
    assert all((int(k) ^ 31) not in set(gs.tolist()) for k in gs)  # das Spiegelbild eines Grundzustands ist keiner
