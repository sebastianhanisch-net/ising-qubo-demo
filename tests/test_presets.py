"""Voreinstellungen: Vollständigkeit, gültige Werte, und jede Aussage in Name und Hilfstext ist nachgerechnet (die Titel standen vor der Messung fest)."""

import math

import pytest

import isq_constants as C
import isq_evaluation as EV
import isq_presets as P

NAMEN = list(C.PRESETS)


def test_jede_voreinstellung_hat_hilfe_und_alle_schluessel():
    assert set(C.PRESETS) == set(C.PRESET_HELP)
    for name, preset in C.PRESETS.items():
        assert set(preset) == set(P.PRESET_KEYS), name
        assert C.PRESET_HELP[name]


def test_die_werte_liegen_in_den_reglergrenzen():
    for name, preset in C.PRESETS.items():
        for key, state_key in P.PRESET_KEYS.items():
            spec = P.SETTING_SPECS[state_key]
            assert P.begrenze(spec, preset[key]) == preset[key], (name, key)


def test_die_erste_voreinstellung_ist_die_standardeinstellung():
    erste = C.PRESETS[NAMEN[0]]
    for key, state_key in P.PRESET_KEYS.items():
        assert erste[key] == P.SETTING_SPECS[state_key].default, key


def test_keine_zwei_voreinstellungen_haben_dieselben_einstellungen():
    """Sonst zeigte das Auswahlfeld immer nur die erste von beiden."""
    gesehen = {}
    for name, preset in C.PRESETS.items():
        schluessel = tuple(sorted(preset.items()))
        assert schluessel not in gesehen, (name, gesehen.get(schluessel))
        gesehen[schluessel] = name


def test_setting_specs_decken_jeden_schluessel():
    assert set(P.PRESET_KEYS.values()) == set(P.SETTING_SPECS)


def test_begrenze_rastet_und_klemmt():
    spec = P.SETTING_SPECS["m_slider"]
    assert P.begrenze(spec, 47) == 50 and P.begrenze(spec, 1) == 10 and P.begrenze(spec, 1000) == 100
    assert P.begrenze(P.SETTING_SPECS["p_select"], 0.55) is None and P.begrenze(P.SETTING_SPECS["p_select"], 0.5) == 0.5


def _a(name):
    pr = C.PRESETS[name]
    return EV.analysiere(pr["instanz"], pr["n"], pr["p"], pr["W"], pr["b"], pr["seed"], pr["falle"])


def test_beispiele_zeigen_was_name_und_hilfe_sagen():
    b = _a(NAMEN[0])
    assert (b.g, b.bahnen, b.nullgewinn_lo, b.nullgewinn_hi) == (10, 5, 2, 2) and "10 Grundzustände, 5 Bahnen, in jedem genau 2" in C.PRESET_HELP[NAMEN[0]]
    b = _a(NAMEN[1])
    assert (b.g, b.bahnen) == (2, 1) and "nur noch 2 Grundzustände" in C.PRESET_HELP[NAMEN[1]]
    b = _a(NAMEN[2])
    assert (b.g, b.bahnen, b.nullgewinn_lo) == (20, 10, None) and "20 Grundzustände, 10 Bahnen" in C.PRESET_HELP[NAMEN[2]]
    b = _a(NAMEN[3])
    assert (b.g, b.bahnen, b.kleinster_unterschied) == (6, 3, 1) and "6 Grundzustände, 3 verschiedene" in C.PRESET_HELP[NAMEN[3]] and sum(b.zahlen) == 15
    b = _a(NAMEN[4])
    assert b.g == 5 and b.alpha == 2 and all(v == 0.5 for v in b.h) and "5 Grundzustände" in C.PRESET_HELP[NAMEN[4]]


def test_fallen_zeigen_was_name_und_hilfe_sagen():
    b = _a(NAMEN[5])
    assert b.abw_falle == 0 and b.gelesen_echt == b.g and EV.verdict_instanz(b)[0] == "warning" and "in keiner Belegung" in C.PRESET_HELP[NAMEN[5]]
    b = _a(NAMEN[6])
    assert b.abw_falle == 32 and b.gelesen_echt == 0 and b.gelesen_unabhaengig == 0 and "in allen Belegungen" in C.PRESET_HELP[NAMEN[6]]
    assert EV.verdict_instanz(b)[0] == "error"


def _stapel(pr, seed_key="seed2", W_key="W2"):
    return EV.maxcut_stapel(pr["n2"], pr["p2"], pr[W_key], pr["m"], pr[seed_key])


def test_versuch_2_voreinstellungen_zeigen_was_name_und_hilfe_sagen():
    pr = C.PRESETS[NAMEN[7]]  # Spiegelung nicht herausgerechnet
    r = _stapel(pr)
    assert r["g_mind_2"] == r["m"] == 100 and not pr["spiegelung"] and "Jeder hat mehr als einen Grundzustand" in C.PRESET_HELP[NAMEN[7]]
    pr = C.PRESETS[NAMEN[8]]
    r = _stapel(pr)
    q, se = EV.anteil(r["bahnen_gt_1"], r["zusammenhaengend"])
    assert (r["bahnen_gt_1"], r["zusammenhaengend"]) == (70, 100) and q - 2 * se > 0.5 and "über der Hälfte" in C.PRESET_HELP[NAMEN[8]]
    pr = C.PRESETS[NAMEN[9]]
    r1, r2 = _stapel(pr), _stapel(pr, "seed2b", "W2b")
    assert (r1["bahnen_gt_1"], r2["bahnen_gt_1"]) == (4, 70) and EV.verdict_vergleich(4, 100, 70, 100, "A", "B")[0] == "success"
    assert "4 von 100 gegen 70 von 100" in C.PRESET_HELP[NAMEN[9]]
    pr = C.PRESETS[NAMEN[10]]
    r = _stapel(pr)
    assert r["zusammenhaengend"] == 0 and r["zusammenhaengend"] < C.MIN_ZUSAMMENHAENGEND and "keiner der 100 Graphen" in C.PRESET_HELP[NAMEN[10]]
    pr = C.PRESETS[NAMEN[11]]
    r1, r2 = _stapel(pr), _stapel(pr, "seed2b", "W2b")
    assert (r1["bahnen_gt_1"], r2["bahnen_gt_1"], r1["zusammenhaengend"], r2["zusammenhaengend"]) == (14, 10, 20, 20)
    assert "nicht vom Zufall" in EV.verdict_vergleich(14, 20, 10, 20, "A", "B")[1] and "14 und 10 von 20" in C.PRESET_HELP[NAMEN[11]]


def test_versuch_3_voreinstellungen_zeigen_was_name_und_hilfe_sagen():
    erwartet = {NAMEN[12]: 100, NAMEN[13]: 2, NAMEN[14]: 0}
    for name, k in erwartet.items():
        pr = C.PRESETS[name]
        r = EV.npp_stapel(pr["n3"], pr["b3"], pr["m3"], pr["seed3"])
        assert r["bahnen_gt_1"] == k and r["m"] == 100, name
    assert "alle 100 Instanzen" in C.PRESET_HELP[NAMEN[12]] and "2 von 100" in C.PRESET_HELP[NAMEN[13]] and "keinen Fall" in C.PRESET_HELP[NAMEN[14]]
    assert C.PRESETS[NAMEN[14]]["b3"] / C.PRESETS[NAMEN[14]]["n3"] == pytest.approx(1.4) and "b/n = 1,4" in NAMEN[14]
    assert math.isclose(C.PRESETS[NAMEN[13]]["b3"] / C.PRESETS[NAMEN[13]]["n3"], 17 / 14)


def test_groesse_voreinstellung_zeigt_zehn_und_vierzig():
    pr = C.PRESETS[NAMEN[15]]
    kanten, zeilen = EV.groesse_tabelle(pr["n4"], pr["p4"], pr["k4"])
    namen = {z[0]: z for z in zeilen}
    assert namen["Max-Cut"][1] == 10 and namen["Färbung mit 4 Farben"][1] == 40 and "40" in C.PRESET_HELP[NAMEN[15]]
