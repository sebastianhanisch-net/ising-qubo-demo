"""Randfälle, an denen Kernroutinen erfahrungsgemäß brechen (DEMO-PLAYBOOK §12): kleinste und größte Reglerwerte, Graphen ohne Kanten, ein Knoten, Gleichstände, Grenzen inklusive."""

import numpy as np
import pytest

import isq_constants as C
import isq_entartung as ENT
import isq_evaluation as EV
import isq_groesse as G
import isq_model as M


def test_graph_ohne_kanten_hat_nur_bahn_eins():
    r = ENT.maxcut_auswerten(4, [])
    assert (r["g"], r["komponenten"], r["bahnen"]) == (16, 4, 1)  # alle 16 Belegungen sind gleich gut, jeder Knoten ist eine Komponente
    b = EV.analysiere("maxcut", 3, 0.1, 1, 8, 0)
    assert b.g % (2 ** b.komponenten) == 0 and b.bahnen >= 1


def test_ein_einziger_isolierter_knoten_und_zwei_knoten():
    assert ENT.maxcut_auswerten(1, [])["g"] == 2
    r = ENT.maxcut_auswerten(2, [(0, 1, 1)])
    assert (r["g"], r["bahnen"]) == (2, 1)


def test_zwei_verschiedene_zahlen_kleinster_fall():
    r = ENT.npp_auswerten([1, 2])
    assert (r["g"], r["bahnen"]) == (2, 1)  # nur 1 gegen 2 (Unterschied 1), mit Spiegelung


def test_alle_zufallsarten_an_den_reglerrandern():
    for instanz in C.ZUFALL:
        for n in (C.N_MIN, C.N_MAX):
            for p in (C.P_WERTE[0], C.P_WERTE[-1]):
                for Wg in (C.W_WERTE[0], C.W_WERTE[-1]):
                    b = C.B_MAX if n == C.N_MAX else C.B_MIN
                    if instanz == "npp" and (1 << b) < n:
                        with pytest.raises(EV.InstanzFehler):
                            EV.analysiere(instanz, n, p, Wg, b, C.DEFAULT_SEED)
                        continue
                    res = EV.analysiere(instanz, n, p, Wg, b, C.DEFAULT_SEED)
                    assert res.pruefung_ok and res.abw_umgerechnet == 0 and (res.abw_direkt or 0) == 0 and (res.abw_definition or 0) == 0, (instanz, n, p, Wg, b)


def test_zu_wenige_zahlen_fuer_b_ist_ein_hinweis_und_genau_genug_geht():
    with pytest.raises(EV.InstanzFehler, match="verschiedenen"):
        EV.analysiere("npp", 20, 0.5, 1, 4, 9000)
    assert EV.analysiere("npp", 16, 0.5, 1, 4, 9000).g >= 2  # 2^4 = 16 Zahlen für 16 Plätze: es gibt genau eine Menge


def test_grenze_20_zusammenhaengende_ist_inklusive():
    assert EV.verdict_bahnen(14, 0.9, 1, 100, 20, 10, True)[1].count("von 20") == 1
    assert "zu wenige" in EV.verdict_bahnen(14, 0.9, 1, 100, 19, 10, True)[1]


def test_stapel_kleinste_groesse_und_reihenfolge_unabhaengig_vom_nachbar():
    r = EV.maxcut_stapel(C.N2_MIN, 0.9, 1, C.M_MIN, 1)
    assert r["m"] == 10 and 0 <= r["bahnen_gt_1"] <= r["zusammenhaengend"] <= 10
    r2 = EV.maxcut_stapel(C.N2_MIN, 0.9, 1, C.M_MIN, 1)
    assert r == r2  # reproduzierbar
    a = EV.maxcut_stapel(10, 0.9, 1, 20, 1)
    b = EV.maxcut_stapel(10, 0.9, 1, 10, 1)
    assert a["bahnen_gt_1"] >= b["bahnen_gt_1"]  # die ersten 10 Graphen sind in beiden dieselben


def test_eingefrorene_zelle_fehlt_nur_ausserhalb_der_tabelle():
    assert EV.maxcut_stapel_oder_tabelle(20, 0.9, 1, 50, 1)["live"] is False
    with pytest.raises(EV.InstanzFehler):
        EV.maxcut_stapel_oder_tabelle(20, 0.4, 1, 50, 1)


def test_groesse_kleinste_und_groesste_einstellung():
    for n, p, k in ((C.N4_MIN, 0.1, C.K4_MIN), (C.N4_MAX, 0.9, C.K4_MAX)):
        kanten, zeilen = EV.groesse_tabelle(n, p, k)
        assert EV.verdict_groesse(zeilen)[0] == "success", (n, p, k)


def test_faerbung_dreieck_ist_h9():
    kanten = [(0, 1, 1), (0, 2, 1), (1, 2, 1)]
    Q, c = G.faerbung_qubo(3, kanten, 3)
    assert G.zaehle(Q) == (9, 18) and c == 6.0
    E = M.energien_qubo(Q, c)
    emin, gs = M.grundzustaende(E)
    assert emin == 0 and len(gs) == 6  # 3! zulässige Färbungen


def test_zufalls_qubo_ohne_eintraege_hat_alle_variablen_frei():
    Q = np.zeros((4, 4))
    assert M.freie_variablen(Q) == 4
    r = EV.analysiere("qubo", 3, 0.1, 1, 8, 9000)
    assert r.g % (2 ** r.freie) == 0
