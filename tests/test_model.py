"""isq_model: Handbeispiele H1 bis H10 und H12 (von Hand nachrechenbare Fälle des Plans), Eigenschaften der Umrechnung, Erzeuger, Randfälle.

Die Erwartungswerte sind Handrechnungen (Matrixeinträge, Grundzustandszahlen), nicht Ausgaben des Codes."""
import numpy as np
import pytest

import isq_entartung as ENT
import isq_model as M
import isq_wahrheit as W

C5 = [(0, 1, 1), (1, 2, 1), (2, 3, 1), (3, 4, 1), (4, 0, 1)]


def _x(nummer, n):
    return tuple((nummer >> i) & 1 for i in range(n))


# ------------------------------------------------------------------------------------------------------------ H1 bis H3: Max-Cut
def test_h1_matrix_und_ising_des_fuenfecks():
    Q = M.maxcut_qubo(5, C5)
    assert all(Q[i, i] == -2 for i in range(5))  # Diagonale: minus gewichteter Grad
    assert [Q[0, 1], Q[1, 2], Q[2, 3], Q[3, 4], Q[0, 4]] == [2, 2, 2, 2, 2]  # die Kante 4-0 steht als Eintrag (0, 4)
    assert Q[0, 2] == Q[0, 3] == Q[1, 3] == Q[1, 4] == Q[2, 4] == 0
    h, J, c = M.qubo_zu_ising(Q)
    assert np.all(h == 0) and c == -2.5
    assert all(J[min(i, j), max(i, j)] == 0.5 for i, j, _ in C5) and np.count_nonzero(J) == 5


def test_h1_grundzustaende_bahnen_und_nullgewinn():
    r = ENT.maxcut_auswerten(5, C5, definition_pruefen=True)
    assert (r["emin"], r["g"], r["komponenten"], r["bahnen"]) == (-4.0, 10, 1, 5)
    assert r["abw_umgerechnet"] == r["abw_direkt"] == r["abw_definition"] == 0
    bits = M.zustaende_bits(r["grundzustaende"], 5)
    maske = ENT.nullgewinn_maske(5, C5, bits)
    assert np.all(maske.sum(axis=1) == 2)  # genau 2 Nullgewinn-Knoten: die Enden der einen ungeschnittenen Kante
    for zeile, x in zip(maske, bits):
        ungeschnitten = [(i, j) for i, j, _ in C5 if x[i] == x[j]]
        assert len(ungeschnitten) == 1 and sorted(np.flatnonzero(zeile)) == sorted(ungeschnitten[0])


def test_h1_falle_x_gleich_eins_minus_s_bleibt_unbemerkt():
    Q = M.maxcut_qubo(5, C5)
    E = M.energien_qubo(Q)
    gespiegelt = E[np.arange(32) ^ 31]  # Belegung x -> 1 - x
    assert M.abweichungen(E, gespiegelt) == 0


def test_h1_fallen_vorzeichen_und_doppeltes_j():
    Q = M.maxcut_qubo(5, C5)
    E = M.energien_qubo(Q)
    assert M.abweichungen(E, M.energien_qubo(-Q)) == 30  # +Schnitt statt -Schnitt: nur die 2 Belegungen ohne Schnitt stimmen
    h, J, c = M.qubo_zu_ising(Q)
    assert M.abweichungen(E, M.energien_ising(h, 2 * J, c)) == 32  # J doppelt: Zusatz sum_Kanten s_i s_j / 2 ist bei 5 Kanten nie 0


def test_h2_gewichtet_hat_nur_die_spiegelung():
    kanten = [(0, 1, 1), (1, 2, 2), (2, 3, 3), (3, 4, 4), (4, 0, 5)]
    r = ENT.maxcut_auswerten(5, kanten, definition_pruefen=True)
    assert (r["emin"], r["g"], r["bahnen"], r["nullgewinn"]) == (-14.0, 2, 1, False)
    assert r["abw_definition"] == 0
    gs = M.zustaende_bits(r["grundzustaende"], 5)
    assert all(x[0] == x[1] for x in gs)  # die leichteste Kante bleibt ungeschnitten


def test_h3_k6_entartet_ohne_nullgewinn_knoten():
    k6 = [(i, j, 1) for i in range(6) for j in range(i + 1, 6)]
    r = ENT.maxcut_auswerten(6, k6)
    assert (r["emin"], r["g"], r["bahnen"], r["nullgewinn"]) == (-9.0, 20, 10, False)  # C(6,3) = 20
    assert all(x.sum() == 3 for x in M.zustaende_bits(r["grundzustaende"], 6))


# ------------------------------------------------------------------------------------------------------------ H4: Zahlenpartition
def test_h4_zahlenpartition_5_4_3_2_1():
    a = (5, 4, 3, 2, 1)
    Q, c = M.npp_qubo(a)
    assert [Q[i, i] for i in range(5)] == [-200, -176, -144, -104, -56] and c == 225
    assert (Q[0, 1], Q[0, 4], Q[3, 4]) == (160, 40, 16)
    h, J, cc = M.qubo_zu_ising(Q, c)
    assert np.all(h == 0) and cc == 55 and all(J[i, j] == 2 * a[i] * a[j] for i in range(5) for j in range(i + 1, 5))
    r = ENT.npp_auswerten(a, matrix_pruefen=True)
    assert (r["kleinster_unterschied"], r["g"], r["bahnen"]) == (1, 6, 3)
    assert r["abw_definition"] == r["abw_umgerechnet"] == r["abw_direkt"] == 0
    # die drei Zerlegungen von Hand: Seite ohne die 5 ist {4,3,1}, {4,3} oder {4,2,1} (Summe 7 gegen 8)
    ad = W.npp_betrag_aller(a)
    zerl = set()
    for k in np.flatnonzero(ad == 1):
        s = {i for i in range(5) if (int(k) >> i) & 1}
        zerl.add(frozenset(s if 0 not in s else set(range(5)) - s))
    assert zerl == {frozenset({1, 2, 4}), frozenset({1, 2}), frozenset({1, 3, 4})}


def test_h4b_perfekte_zerlegung_nur_die_spiegelung():
    r = ENT.npp_auswerten((6, 5, 4, 3, 2))
    assert (r["kleinster_unterschied"], r["g"], r["bahnen"]) == (0, 2, 1)


# ------------------------------------------------------------------------------------------------------------ H5: unabhängige Menge
def test_h5_unabhaengige_menge_hat_ein_feld_und_keine_spiegelung():
    kanten = [(i, (i + 1) % 5) for i in range(5)]
    Q = M.mis_qubo(5, kanten, 2.0)
    h, J, c = M.qubo_zu_ising(Q)
    assert np.all(h == 0.5) and c == 0 and np.count_nonzero(J) == 5 and np.all(J[np.nonzero(J)] == 0.5)
    hd, Jd, cd = M.mis_ising_direkt(5, kanten, 2.0)
    assert np.array_equal(hd, h) and np.array_equal(Jd, J) and cd == c
    E = M.energien_qubo(Q)
    emin, gi = M.grundzustaende(E)
    assert (emin, len(gi)) == (-2, 5)
    bits = M.zustaende_bits(gi, 5)
    assert all(W.ist_unabhaengig(kanten, x) and x.sum() == 2 for x in bits)
    assert not any(((gi == (31 ^ k)).any()) for k in gi)  # kein Spiegelbild ist Grundzustand
    # Fehlabbildung x = (1-s)/2: 0 von 5 gelesenen Zuständen unabhängig, die Energie ändert sich in 32 von 32 Belegungen
    gelesen = 1 - bits
    assert sum(W.ist_unabhaengig(kanten, x) for x in gelesen) == 0
    assert M.abweichungen(E, E[np.arange(32) ^ 31]) == 32


def test_h5_a_gleich_1_hat_einen_unzulaessigen_grundzustand():
    kanten = [(i, (i + 1) % 5) for i in range(5)]
    emin, gi = M.grundzustaende(M.energien_qubo(M.mis_qubo(5, kanten, 1.0)))
    assert emin == -2
    assert any(not W.ist_unabhaengig(kanten, _x(int(k), 5)) for k in gi)


# ------------------------------------------------------------------------------------------------------------ H6 bis H10
def test_h6_freie_variable_verdoppelt_g():
    Q = np.zeros((4, 4))
    Q[0, 0], Q[1, 1], Q[2, 2], Q[0, 1] = -1, -1, 3, 2
    r = ENT.qubo_auswerten(Q)
    assert (r["emin"], r["g"], r["f"], r["bereinigt"]) == (-1.0, 4, 1, 2)


def test_h7_modularitaet_als_spinform():
    kanten = [(0, 1), (0, 2), (1, 2), (3, 4), (3, 5), (4, 5), (2, 3)]
    n, m = 6, 7
    A = np.zeros((n, n))
    for i, j in kanten:
        A[i, j] = A[j, i] = 1
    k = A.sum(axis=1)
    B = A - np.outer(k, k) / (2 * m)
    assert B.sum() == pytest.approx(0, abs=1e-12)  # kein Feld
    beste = (-1, [])
    for nummer in range(64):
        x = np.array(_x(nummer, n))
        s = 2 * x - 1
        q_spin = float(s @ B @ s) / (4 * m)
        q_def = 0.0
        for gruppe in (0, 1):
            in_g = [i for i in range(n) if x[i] == gruppe]
            e_c = sum(1 for i, j in kanten if i in in_g and j in in_g) / m
            a_c = sum(k[i] for i in in_g) / (2 * m)
            q_def += e_c - a_c * a_c
        assert q_spin == pytest.approx(q_def, abs=1e-12)
        if q_def > beste[0] + 1e-12:
            beste = (q_def, [nummer])
        elif abs(q_def - beste[0]) < 1e-12:
            beste[1].append(nummer)
    assert beste[0] == pytest.approx(5 / 14) and sorted(beste[1]) == [7, 56]  # zwei Dreiecke und ihre Spiegelung


def test_h8_rosenberg():
    def pen(x, y, w):
        return x * y - 2 * x * w - 2 * y * w + 3 * w

    for x in (0, 1):
        for y in (0, 1):
            for w in (0, 1):
                assert (pen(x, y, w) == 0) == (w == x * y) and pen(x, y, w) >= 0
    for x in (0, 1):
        for y in (0, 1):
            for z in (0, 1):
                assert min(-w * z + 2 * pen(x, y, w) for w in (0, 1)) == -x * y * z  # M = 2
    assert min(-w * 1 + 0.5 * pen(1, 0, w) for w in (0, 1)) == -0.5  # M = 1/2 ist zu klein (statt 0)


def test_h9_faerbung_des_dreiecks_hat_neun_variablen_und_18_kopplungen():
    from isq_groesse import faerbung_qubo

    Q, c = faerbung_qubo(3, [(0, 1), (0, 2), (1, 2)], 3, A=2.0)
    assert len(Q) == 9 and np.count_nonzero(np.triu(Q, 1)) == 18
    emin, gi = M.grundzustaende(M.energien_qubo(Q))
    assert (emin, len(gi)) == (-6.0, 6) and c == 6.0  # c = n A; 3! = 6 zulässige Färbungen


def test_h10_hin_und_zurueck():
    rng = np.random.default_rng(0)
    for _ in range(100):
        n = int(rng.integers(2, 9))
        Q = np.triu(rng.integers(-9, 10, (n, n)).astype(float))
        c = float(rng.integers(-5, 6))
        h, J, cc = M.qubo_zu_ising(Q, c)
        assert M.abweichungen(M.energien_qubo(Q, c), M.energien_ising(h, J, cc)) == 0
        Q2, c2 = M.ising_zu_qubo(h, J, cc)
        assert np.array_equal(Q2, Q) and c2 == c


def test_untere_dreiecksseite_wird_addiert():
    Q = np.zeros((3, 3))
    Q[0, 1], Q[2, 0] = -3, 5
    Qu = np.zeros((3, 3))
    Qu[0, 1], Qu[0, 2] = -3, 5
    assert np.array_equal(M.energien_qubo(Q), M.energien_qubo(Qu))
    h, J, c = M.qubo_zu_ising(Q)
    h2, J2, c2 = M.qubo_zu_ising(Qu)
    assert np.array_equal(h, h2) and np.array_equal(J, J2) and c == c2


# ------------------------------------------------------------------------------------------------------------ H12 und Matrixgrenze
def test_h12_float64_ist_bis_b_20_exakt_und_darueber_nicht():
    def abweichend(a):
        Q, c = M.npp_qubo(a) if max(a) <= (1 << 20) else _npp_ohne_grenze(a)
        E = M.energien_qubo(Q, c)
        d = W.npp_betrag_aller(a)
        exakt = np.array([int(v) * int(v) for v in d], dtype=object)
        return sum(1 for e, w in zip(E, exakt) if int(e) != w or e != float(w))

    klein = (1048573, 786431, 524287, 262139, 1000003, 654321, 99991)  # b = 20, n = 7
    gross = tuple(v * 1024 + 517 for v in klein)  # b = 30
    assert max(klein) < 2 ** 20 and max(gross) < 2 ** 30
    assert abweichend(klein) == 0
    assert abweichend(gross) > 0  # float64 weicht ab: darum der Matrixprüfer nur bis b = 20


def _npp_ohne_grenze(a):
    n, A = len(a), sum(a)
    Q = np.zeros((n, n))
    for i in range(n):
        Q[i, i] = 4.0 * a[i] * a[i] - 4.0 * A * a[i]
        for j in range(i + 1, n):
            Q[i, j] = 8.0 * a[i] * a[j]
    return Q, float(A) ** 2


def test_matrixpruefer_der_zahlenpartition_verweigert_b_ueber_20():
    with pytest.raises(ValueError):
        M.npp_qubo([3, (1 << 20) + 1])
    M.npp_qubo([3, 1 << 20])  # Grenze eingeschlossen


# ------------------------------------------------------------------------------------------------------------ Erzeuger und Randfälle
def test_erzeuger_sind_reproduzierbar_und_hangen_am_seed():
    a = M.gnp_kanten(M.instanz_rng(1, 2, 3), 10, 0.5, 5)
    assert a == M.gnp_kanten(M.instanz_rng(1, 2, 3), 10, 0.5, 5)
    assert a != M.gnp_kanten(M.instanz_rng(1, 2, 4), 10, 0.5, 5)
    assert all(1 <= w <= 5 and i < j for i, j, w in a)


def test_zahlen_verschieden_sind_verschieden_und_pruefen_den_bereich():
    z = M.zahlen_verschieden(M.instanz_rng(7), 16, 4)  # alle 16 Zahlen aus 1..16
    assert sorted(z) == list(range(1, 17))
    with pytest.raises(ValueError):
        M.zahlen_verschieden(M.instanz_rng(7), 17, 4)
    assert M.b_minimum(16) == 4 and M.b_minimum(17) == 5 and M.b_minimum(1) == 1 and M.b_minimum(8) == 3


def test_zufalls_qubo_dichte_und_betraege():
    Q = M.zufalls_qubo(M.instanz_rng(1), 12, 1.0, 10)
    assert np.all(np.tril(Q, -1) == 0) and np.count_nonzero(Q) == 78  # Dichte 1: alle 12 * 13 / 2 Einträge der oberen Dreiecksmatrix
    assert 1 <= np.abs(Q[np.triu_indices(12)]).min() and np.abs(Q).max() <= 10
    assert np.count_nonzero(M.zufalls_qubo(M.instanz_rng(1), 12, 0.0, 10)) == 0


def test_bisektion_qubo_gegen_definition():
    kanten = [(0, 1, 1), (1, 2, 1), (2, 3, 1), (3, 4, 1), (4, 5, 1), (0, 5, 1), (0, 3, 1)]
    A = 3.0
    Q, c = M.bisektion_qubo(6, kanten, A)
    E = M.energien_qubo(Q, c)
    for k in range(64):
        x = _x(k, 6)
        erwartet = W.schnitt(kanten, x) + A * (sum(x) - 3) ** 2
        assert E[k] == erwartet
    with pytest.raises(ValueError):
        M.bisektion_qubo(5, kanten, A)


@pytest.mark.parametrize("n", [1, 2, 3])
def test_randfaelle_kleine_n(n):
    for kanten in ([], [(0, 1, 1)] if n >= 2 else []):
        r = ENT.maxcut_auswerten(n, kanten, definition_pruefen=True)
        assert r["abw_umgerechnet"] == r["abw_direkt"] == r["abw_definition"] == 0 and r["teilbar"]
        assert r["bahnen"] == 1  # nur Spiegelungen der Komponenten


def test_leerer_und_vollstaendiger_graph():
    r0 = ENT.maxcut_auswerten(4, [])
    assert (r0["g"], r0["komponenten"], r0["bahnen"], r0["nullgewinn"]) == (16, 4, 1, False)  # jede Belegung ist Grundzustand, alles Spiegelungen einzelner Knoten
    k4 = [(i, j, 1) for i in range(4) for j in range(i + 1, 4)]
    r4 = ENT.maxcut_auswerten(4, k4)
    assert (r4["emin"], r4["g"], r4["bahnen"]) == (-4.0, 6, 3)


def test_aufzaehlung_verweigert_zu_grosse_n_und_ising_diagonale():
    with pytest.raises(ValueError):
        M.energien_qubo(np.zeros((M.N_AUFZAEHLUNG_MAX + 1, M.N_AUFZAEHLUNG_MAX + 1)))
    with pytest.raises(ValueError):
        M.energien_ising(np.zeros(3), np.eye(3))


def test_stichprobe_der_wahrheit_stimmt_mit_der_aufzaehlung_ueberein():
    kanten = M.gnp_kanten(M.instanz_rng(5), 12, 0.5, 3)
    alle = W.schnitt_aller(12, kanten)
    nummern = W.zufalls_nummern(M.instanz_rng(6), 12, 500)
    assert np.array_equal(W.schnitt_nummern(nummern, kanten), alle[nummern])
