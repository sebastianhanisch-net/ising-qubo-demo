"""Die Zahlen der Kernbotschaft, der Befundtabellen und der Grenzen aus README und App-Text, neu gerechnet aus der eingefrorenen Datei (eigene Schleifen, nicht die Funktionen aus isq_texte)
oder aus den Modulen. Verbale Folgerungen stehen nur dort im Test, wo sie als Zahlenregel ausgedrückt sind; Zahlen zur Literatur prüft kein Test.
Laufzeiten stehen nirgends; plattformabhängige Dinge werden nicht behauptet."""

import json
import math
import re
from pathlib import Path

import numpy as np
import pytest

import isq_constants as C
import isq_daten as D
import isq_evaluation as EV
import isq_model as M
import isq_texte as TX
import isq_wahrheit as W

ROOT = Path(__file__).resolve().parent.parent
README = (ROOT / "README.md").read_text(encoding="utf-8")
DATEN = json.loads((ROOT / "isq_eingefroren.json").read_text(encoding="utf-8"))


def _dez(x, s=2):
    return f"{x:.{s}f}".replace(".", ",")


def _block(name):
    m = re.search(rf"<!-- BEGIN {name} -->\n(.*?)\n<!-- END {name} -->", README, re.S)
    assert m, name
    return m.group(1)


def test_readme_bloecke_sind_wortgleich_mit_den_texten_der_app():
    assert _block("kernbotschaft") == TX.kernbotschaft()
    assert _block("tabelle_maxcut_n") == TX.tabelle_maxcut_n()
    assert _block("tabelle_maxcut_p") == TX.tabelle_maxcut_p()
    assert _block("tabelle_nullgewinn") == TX.tabelle_nullgewinn()
    assert _block("tabelle_npp") == TX.tabelle_npp()
    assert _block("grenzen") == TX.grenzen_tabelle().strip()
    assert _block("annahmen") == TX.annahmen_grenzen().strip()
    assert "@" not in TX.grenzen_tabelle() + TX.annahmen_grenzen()  # jede Marke ist ersetzt


def test_messdatei_meta_und_aufbau():
    assert DATEN["meta"]["reihe"] == 100701 and DATEN["meta"]["fehler"] == 0 and DATEN["meta"]["pruefungen"] > 0
    assert "100701" in README and "Messreihe 100701" in README
    zellen = {(z["n"], z["p"], z["W"]) for z in DATEN["maxcut"]}
    assert zellen == {(n, p, w) for n in (12, 14, 16, 18, 19, 20) for p in (0.1, 0.2, 0.3, 0.5, 0.7, 0.9) for w in (1, 3, 10, 100)}
    for z in DATEN["maxcut"]:  # je Zelle 100 Graphen, bei n = 19 und 20 je 60 (README, App-Unterschrift)
        assert z["N"] == (60 if z["n"] >= 19 else 100), z
        assert z["unzusammenhaengend"] + z["zusammenhaengend"] == z["N"] and z["g_mind_2"] == z["N"]
        assert z["entartet_zusammenhaengend"] <= z["entartet"] <= z["N"]
    assert {z["n"]: z["N"] for z in DATEN["npp"]} == {10: 300, 14: 200, 18: 100, 20: 60}  # Unterschrift in Versuch 3
    assert all(z["b"] <= 20 for z in DATEN["npp"])


def test_kernbotschaft_zahlen_aus_den_rohzellen():
    """Eigene Schleifen: gepoolter Anteil je n und W bei p >= 0,2 (Zelle für Zelle summiert)."""
    anteile = {1: [], 100: []}
    nenner = []
    for Wg in (1, 100):
        for n in (12, 14, 16, 18, 19, 20):
            k = m = 0
            for z in DATEN["maxcut"]:
                if z["W"] == Wg and z["n"] == n and z["p"] >= 0.2:
                    k += z["entartet_zusammenhaengend"]
                    m += z["zusammenhaengend"]
            anteile[Wg].append(k / m)
            if Wg == 1:
                nenner.append(m)
    text = TX.kernbotschaft()
    assert f"bei {_dez(min(anteile[1]))} bis {_dez(max(anteile[1]))} der zusammenhängenden" in text
    assert f"je {min(nenner)} bis {max(nenner)} Graphen" in text
    assert f"nur bei etwa {_dez(min(anteile[100]))} bis {_dez(max(anteile[100]))}" in text  # zwei Stellen: bei Zählern von 2 bis 12 sind drei Stellen zu scharf
    assert _dez(min(anteile[100])) == "0,01" and _dez(max(anteile[100])) == "0,03"
    klein = [z["bahnen_gt_1"] / z["N"] for z in DATEN["npp"] if z["b"] / z["n"] <= 0.62]
    assert f"mindestens {_dez(min(klein))} je Zelle" in text
    gross = [(z["bahnen_gt_1"], z["N"], z["n"], z["b"]) for z in DATEN["npp"] if z["b"] / z["n"] >= 1.35]
    a, m, n, b = max(gross, key=lambda e: e[0] / e[1])
    assert f"höchstens etwa {_dez(a / m)} je Zelle ({a} von {m} bei n = {n}, b = {b}; Standardfehler {_dez(_se(a, m))})" in text
    assert (a, m, n, b) == (6, 300, 10, 14)
    assert sorted({e[2] for e in gross}) == [10, 14] and "gemessen nur für n = 10 und 14" in text  # b/n >= 1,4 gibt es wegen b <= 20 nur für n = 10 und 14


def _se(k, m):
    """Agresti-Coull-Standardfehler, eigene Formel."""
    qa = (k + 2) / (m + 4)
    return math.sqrt(qa * (1 - qa) / (m + 4))


def test_kernbotschaft_nennt_pooling_streuung_und_zellenspanne():
    """Befund 1: die Spanne 0,65 bis 0,76 gilt je n über p = 0,2; 0,3; 0,5; 0,7; 0,9 gepoolt, die Endpunkte sind Zufallswerte (Standardfehler), die Zellen streuen weiter."""
    text = TX.kernbotschaft()
    assert "je n, gepoolt über p = 0,2; 0,3; 0,5; 0,7; 0,9" in text and "gepoolt über p = 0,2; 0,3; 0,5; 0,7; 0,9;" in README
    assert sorted({z["p"] for z in DATEN["maxcut"] if z["p"] >= 0.2}) == [0.2, 0.3, 0.5, 0.7, 0.9]
    assert sorted({z["n"] for z in DATEN["maxcut"]}) == [12, 14, 16, 18, 19, 20] and "n = 12, 14, 16, 18, 19 und 20" in text
    for Wg in (1, 100):
        se = []
        for n in (12, 14, 16, 18, 19, 20):
            zs = [z for z in DATEN["maxcut"] if z["W"] == Wg and z["n"] == n and z["p"] >= 0.2]
            se.append(_se(sum(z["entartet_zusammenhaengend"] for z in zs), sum(z["zusammenhaengend"] for z in zs)))
        assert f"Standardfehler je Wert höchstens {_dez(max(se))}" in text if Wg == 1 else f"(Standardfehler höchstens {_dez(max(se))})" in text
    zellen = [z["entartet_zusammenhaengend"] / z["zusammenhaengend"] for z in DATEN["maxcut"] if z["W"] == 1 and z["p"] >= 0.2]
    assert len(zellen) == 30 and f"zwischen {_dez(min(zellen))} und {_dez(max(zellen))}" in text
    assert (_dez(min(zellen)), _dez(max(zellen))) == ("0,59", "0,84")  # die Zellen streuen weiter als die gepoolten Werte (0,65 bis 0,76)


def test_prueffumfang_der_umrechnung_stimmt_mit_der_zahl_der_pruefungen_in_der_messdatei():
    """Befund 5: aus den Zellen der Datei neu gezählt, welche Prüfungen es gab; die Summe ist `meta.pruefungen`. Die Matrixprüfung der Zahlenpartition gab es nur für die ersten
    3 Instanzen je Zelle mit n <= 14 (60 Prüfungen), die Zellen mit n = 18 und 20 hatten keine."""
    mc = DATEN["maxcut"]
    je_instanz = 3 * sum(z["N"] for z in mc)  # QUBO = Ising (umgerechnet und direkt), Feld null, g >= 2 und durch 2^k teilbar: je Instanz drei Prüfungen
    definition = 2 * len(mc)  # Gleichheit mit dem Schnitt der Kantenliste: die ersten 2 Instanzen je Zelle
    nullgewinn = sum(z["nullgewinn"] for z in mc)  # je Instanz mit Nullgewinn-Knoten eine weitere (Bahnen > 1)
    npp = DATEN["npp"]
    npp_teilsummen = sum(z["N"] for z in npp)  # „g gerade“, ohne Matrix
    npp_matrix = sum(3 for z in npp if z["n"] <= 14)
    assert npp_matrix == 60
    mis = sum(2 * z["N"] for z in DATEN["mis"])
    qubo = sum(2 * z["N"] for z in DATEN["qubo"])
    assert je_instanz + definition + nullgewinn + npp_teilsummen + npp_matrix + mis + qubo == DATEN["meta"]["pruefungen"] == 52534
    assert "ersten 3 Instanzen je Zelle mit n = 10 und 14" in README and "Zellen mit n = 18 und 20 gar nicht" in README
    assert sorted({z["n"] for z in npp if z["n"] <= 14}) == [10, 14]
    quelle = (ROOT / "tools" / "isq_make_tables.py").read_text(encoding="utf-8")
    assert "matrix_pruefen=(t < 3 and n <= 14 and b <= 20)" in quelle and "definition_pruefen=t < 2" in quelle


def test_pruefer_vergleicht_umrechnung_immer_ganz_und_die_definition_ab_n_19_an_der_stichprobe():
    """Methodik: QUBO, umgerechneter und direkter Ising in allen 2^n Belegungen (auch n = 19), die Definition des Max-Cut ab n = 19 nur an 20.000 Zufallsbelegungen."""
    b18 = EV.analysiere("maxcut", 18, 0.5, 1, 8, 9000, "richtig")
    b19 = EV.analysiere("maxcut", 19, 0.5, 1, 8, 9000, "richtig")
    assert b18.definition_geprueft == 1 << 18 and b19.definition_geprueft == C.PRUEF_STICHPROBE < 1 << 19
    assert b19.abw_umgerechnet == 0 and b19.abw_direkt == 0 and b19.abw_definition == 0 and b19.pruefung_ok
    z = EV.analysiere("npp", 20, 0.5, 1, 20, 9000, "richtig")
    assert z.definition_geprueft == 1 << 20  # Zahlenpartition: die Definition immer an allen Belegungen
    assert "nur die Definition des Max-Cut" in README and "ab n = 19 an 20.000 Zufallsbelegungen" in README


def test_entscheidungsregeln_vor_dem_lauf():
    """Die Regeln aus dem Kopf von tools/isq_make_tables.py, ausgewertet auf der Datei."""
    zellen = [z for z in DATEN["maxcut"] if z["p"] >= 0.2 and z["n"] >= 12]
    w1 = [z["entartet_zusammenhaengend"] / z["zusammenhaengend"] for z in zellen if z["W"] == 1]
    assert len(w1) == 30 and min(w1) >= 0.05  # Kernbotschaft nur, wenn keine Zelle unter 0,05 liegt
    w100 = [z["entartet_zusammenhaengend"] / z["zusammenhaengend"] for z in zellen if z["W"] == 100 and z["n"] >= 16]
    assert max(w100) < 0.10  # Gegenlage gilt in allen Zellen mit n >= 16
    for z in zellen:
        assert z["zusammenhaengend"] >= C.MIN_ZUSAMMENHAENGEND  # keine Zelle mit zu wenigen Graphen im Gepoolten


def test_nullgewinn_anteile_je_p():
    """Befund 3: bei dünnen Graphen kommt der Nullgewinn-Knoten in fast allen Fällen vor, bei p = 0,9 nicht (Vorabregel: Anteil mindestens 0,9)."""
    je_p = {}
    for z in DATEN["maxcut"]:
        if z["W"] == 1:
            e, g = je_p.get(z["p"], (0, 0))
            je_p[z["p"]] = (e + z["entartet"], g + z["nullgewinn_unter_entarteten"])
    anteil = {p: g / e for p, (e, g) in je_p.items()}
    assert anteil[0.2] >= 0.9 and anteil[0.9] < 0.5  # die 0,9-Regel gilt nur bei dünnen Graphen
    assert anteil[0.3] < 0.9  # nach der Vorabregel „mindestens 0,9“ trifft sie bei p = 0,3 NICHT zu (339/366 gegen 346/387)
    assert all(anteil[p] >= 0.7 for p in (0.1, 0.2, 0.3, 0.5, 0.7))
    assert _dez(anteil[0.9]) == "0,35" and _dez(anteil[0.2]) == "0,93" and _dez(anteil[0.3]) == "0,89"
    assert f"{_dez(anteil[0.3], 3)}" == "0,894"
    assert "in 0,93 bzw. 0,89 der Graphen mit Bahnen > 1 vor, bei p = 0,9 nur in gut einem Drittel (0,35)" in README
    assert "trifft nur bei p = 0,2 zu mit 0,93; bei p = 0,3 liegt der Anteil mit 0,894 knapp darunter" in README
    assert "nur bei p = 0,2 und 0,3 zu" not in README and "**erklärt**" not in README  # Ursache nur als Deutung, hinreichend nicht notwendig
    assert "hinreichend für Bahnen > 1, aber nicht notwendig" in README and "eine Deutung, keine Messung" in README
    for p, (e, g) in je_p.items():
        assert f"| {_dez(p, 1)} | {e} | {g}/{e} = {_dez(g / e)} |" in README


def test_befund_3_zaehlt_alle_graphen_befund_1_und_2_nur_zusammenhaengende():
    """Die Zähleinheit im Kopf der Befunde: nicht „immer zusammenhängende Graphen“. Bei p = 0,1 sind 226 Graphen entartet, aber nur 12 zusammenhängend."""
    mc = [z for z in DATEN["maxcut"] if z["W"] == 1 and z["p"] == 0.1]
    alle, zus = sum(z["entartet"] for z in mc), sum(z["entartet_zusammenhaengend"] for z in mc)
    assert alle == 226 and zus < alle and "| 0,1 | 226 | " in README
    assert "in Befund 1 und 2 unter den **zusammenhängenden** Graphen, in Befund 3 unter **allen** Graphen" in README
    assert "hier immer Bahnen > 1 unter den" not in README


def test_p_01_hat_fast_nur_unzusammenhaengende_graphen():
    zus = sum(z["zusammenhaengend"] for z in DATEN["maxcut"] if z["p"] == 0.1 and z["W"] == 1)
    n_ = sum(z["N"] for z in DATEN["maxcut"] if z["p"] == 0.1 and z["W"] == 1)
    assert f"nur {zus} von {n_} Graphen (Gewichte 1) zusammenhängend" in TX.annahmen_grenzen() and zus / n_ < 0.05
    for z in DATEN["maxcut"]:
        if z["p"] == 0.1:  # in diesen Zellen sind es zu wenige für einen Anteil
            assert z["zusammenhaengend"] < C.MIN_ZUSAMMENHAENGEND, z


def test_streuung_der_anteile():
    mc_min, se_max = 10 ** 9, 0.0
    for z in DATEN["maxcut"]:
        if z["p"] >= 0.2:
            k, m = z["entartet_zusammenhaengend"], z["zusammenhaengend"]
            qa = (k + 2) / (m + 4)
            se_max = max(se_max, math.sqrt(qa * (1 - qa) / (m + 4)))
            mc_min = min(mc_min, m)
    assert f"Standardfehler höchstens etwa {_dez(se_max)}" in TX.grenzen_tabelle() and 0.07 < se_max < 0.08  # streng gelesen ist „höchstens 0,07“ zu knapp (0,074) and f"in der kleinsten Zelle sind {mc_min} Graphen" in TX.grenzen_tabelle()
    assert mc_min >= C.MIN_ZUSAMMENHAENGEND


def test_uebergang_der_zahlenpartition_liegt_zwischen_0_8_und_0_9_und_raster_ist_bis_0_2_breit():
    for n in (10, 14, 18, 20):
        zs = sorted((z for z in DATEN["npp"] if z["n"] == n), key=lambda z: z["b"])
        kappa = [z["b"] / n for z in zs]
        anteil = [z["bahnen_gt_1"] / z["N"] for z in zs]
        gekreuzt = [i for i in range(1, len(zs)) if anteil[i - 1] >= 0.5 > anteil[i]]
        assert len(gekreuzt) == 1, n
        i = gekreuzt[0]
        k50 = kappa[i - 1] + (anteil[i - 1] - 0.5) / (anteil[i - 1] - anteil[i]) * (kappa[i] - kappa[i - 1])
        assert 0.8 <= k50 <= 0.9, (n, k50)
        assert D.kappa50(n) == pytest.approx(k50)
        im_uebergang = [k for k in kappa if 0.55 <= k <= 1.3]
        assert all(b - a <= 0.2 + 1e-9 for a, b in zip(im_uebergang, im_uebergang[1:])), n


def test_anzeigetexte_nennen_die_konstanten_richtig():
    assert C.PRUEF_N_VOLL == 18 and C.PRUEF_STICHPROBE == 20000 and C.N2_LIVE_MAX == 18 and C.N3_MAX == 18 and C.MIN_ZUSAMMENHAENGEND == 20
    assert "bis n = 18 an allen 2ⁿ Belegungen geprüft, ab n = 19 an 20.000 Zufallsbelegungen" in README
    assert (1 << 30) == 1073741824 and "1.073.741.824" in TX.grenzen_tabelle()
    assert C.B_MAX == 20 and C.N_MAX == 20 and C.MESS_REIHE_PRESETS == 100001


def test_mit_strafgewicht_eins_hat_das_fuenfeck_einen_unzulaessigen_grundzustand():
    kanten = [(i, (i + 1) % 5, 1) for i in range(5)]
    for A, erwartet in ((1.0, True), (2.0, False)):
        E = M.energien_qubo(M.mis_qubo(5, kanten, A))
        _, gs = M.grundzustaende(E)
        unzulaessig = any(not W.ist_unabhaengig(kanten, x) for x in M.zustaende_bits(gs, 5))
        assert unzulaessig is erwartet, A
    assert "Mit A = 1 hat dasselbe Fünfeck einen Grundzustand, der keine unabhängige Menge ist" in README


def test_float64_grenze_der_matrixrechnung():
    assert M.B_MATRIX_MAX == 20 and M.N_AUFZAEHLUNG_MAX == 22
    with pytest.raises(ValueError):
        M.npp_qubo([2 ** 20 + 1, 3])


def _npp_float64_abweichungen(n, b, t=0):
    """Zahl der Belegungen, in denen die float64-Aufzählung des QUBO vom exakten Quadrat der Teilsumme (int64) abweicht; Q ohne die Sperre b <= 20 aufgestellt."""
    a = M.zahlen_verschieden(M.instanz_rng(9999, n, b, t), n, b)
    A = sum(a)
    Q = np.zeros((n, n))
    for i in range(n):
        Q[i, i] = 4.0 * a[i] * a[i] - 4.0 * A * a[i]
        for j in range(i + 1, n):
            Q[i, j] = 8.0 * a[i] * a[j]
    E = M.energien_qubo(Q, float(A) ** 2)
    d = W.npp_betrag_aller(a).astype(np.int64)
    return int(np.count_nonzero(E != (d * d).astype(np.float64)))


def test_zahlenpartition_halbwertsstelle_liegt_fuer_jedes_n_zwischen_078_und_093():
    """Text: „für n = 10, 14, 18 und 20 jeweils zwischen zwei Rasterpunkten im Bereich b/n = 0,78 bis 0,93 unter die Hälfte (Abstand dort 0,10 bis 0,14)“."""
    zellen = D.npp_zellen()
    assert sorted({z["n"] for z in zellen}) == [10, 14, 18, 20]
    for n in (10, 14, 18, 20):
        reihe = sorted((z["b"] / z["n"], z["bahnen_gt_1"] / z["N"]) for z in zellen if z["n"] == n)
        i = next(k for k, (_, anteil_) in enumerate(reihe) if anteil_ < 0.5)
        unten, oben = reihe[i - 1][0], reihe[i][0]
        assert all(anteil_ < 0.5 for _, anteil_ in reihe[i:])
        assert 0.775 <= unten < oben <= 0.935 and 0.095 <= oben - unten <= 0.145, n
    satz = "zwischen zwei Rasterpunkten im Bereich b/n = 0,78 bis 0,93"
    assert satz in TX.annahmen_grenzen() and satz in README


def test_float64_weicht_erst_ab_etwa_b_24_ab_und_b_20_haelt_abstand():
    """Grenzen-Tabelle: „weicht nach Messung mit 14 und 20 Zahlen erst ab etwa b = 24 ab“ (Zufalls-Seed-Reihe 9999, erste Instanz je Zeile; mit 7 Zahlen erst ab etwa b = 26)."""
    for n in (14, 20):
        for b in (20, 21, 22, 23):
            assert _npp_float64_abweichungen(n, b) == 0, (n, b)
        assert _npp_float64_abweichungen(n, 24) > 0, n
    assert _npp_float64_abweichungen(7, 24) == 0 and _npp_float64_abweichungen(7, 26) > 0  # mit 7 Zahlen später als mit 14 und 20
    assert "mit 7 Zahlen erst ab etwa b = 26" in TX.grenzen_tabelle() and "mit 7 Zahlen erst ab etwa b = 26" in README
    assert "erst ab etwa b = 24 ab" in TX.grenzen_tabelle() and "erst ab etwa b = 24 ab" in README
    assert "float64 ist dann nicht mehr exakt" not in README and "darüber nicht mehr exakt" not in README


def test_voreinstellung_zahlenpartition_kein_fall_gilt_nur_fuer_100_instanzen():
    """Der Titel sagt „in 100 Instanzen kein Fall“; die Messtabelle derselben Zelle (n = 10, b = 14) zeigt 6 von 300."""
    name = "Zahlenpartition mit b/n = 1,4: in 100 Instanzen kein Fall"
    pr = C.PRESETS[name]
    assert (pr["n3"], pr["b3"], pr["m3"]) == (10, 14, 100)
    zelle = [z for z in DATEN["npp"] if z["n"] == 10 and z["b"] == 14][0]
    assert (zelle["bahnen_gt_1"], zelle["N"]) == (6, 300) and "in 100 Instanzen" in C.PRESET_HELP[name]


def test_so_funktioniert_behauptet_keine_lehrbuchallaussage_und_keine_neuheit():
    assert "Lehrbuch" not in TX.SO_FUNKTIONIERT and "Neu gemessen" not in TX.SO_FUNKTIONIERT
    assert "ist Standardwissen (zum Beispiel Lucas 2014)" in TX.SO_FUNKTIONIERT and "Hier wird gemessen" in TX.SO_FUNKTIONIERT


def test_literatur_phasenuebergang_nennt_die_andere_groesse():
    assert "(Gl. (11)); hier wird dagegen „mehr als eine beste Zerlegung“ gemessen, eine andere Größe" in TX.MATHE
    assert "nicht die hier gemessene Größe („mehr als eine beste Zerlegung“)" in README


def test_plattformaussage_nur_so_weit_geprueft():
    assert "bitgleich" not in TX.annahmen_grenzen() and "nachgerechnet nur unter Windows" in TX.annahmen_grenzen()
    assert "ist auf jeder Plattform gleich" not in README and "nachgerechnet wurde nur unter Windows" in README


def test_readme_beispiele_fuenfeck():
    kanten = [(i, (i + 1) % 5, 1) for i in range(5)]
    Q = M.maxcut_qubo(5, kanten)
    h, J, c = M.qubo_zu_ising(Q)
    assert (Q[0, 0], Q[0, 1], c) == (-2, 2, -2.5) and J[0, 1] == 0.5 and not h.any()
    for text in ("Q_ii = −2", "Q_ij = +2", "J = 1/2", "c′ = −5/2", "**10 Grundzustände, 5 Bahnen**"):
        assert text in README
    E = M.energien_qubo(Q)
    emin, gs = M.grundzustaende(E)
    assert emin == -4 and len(gs) == 10


def test_so_funktioniert_text_stimmt_mit_der_rechnung():
    kanten = [(i, (i + 1) % 5, 1) for i in range(5)]
    h, J, c = M.qubo_zu_ising(M.maxcut_qubo(5, kanten))
    assert c == -2.5 and "$c = -5/2$" in TX.SO_FUNKTIONIERT and "$J = 1/2$ je Kante" in TX.SO_FUNKTIONIERT
    assert "10 Grundzustände (5 Bahnen)" in TX.SO_FUNKTIONIERT


def test_testzahl_in_der_readme_steht_nicht_im_test():
    assert re.search(r"\b\d+ Tests\b", README)  # die Zahl pflegt tools/readme_test_counts.py; hier nur, dass sie existiert


def test_keine_marken_und_keine_laufzeiten_im_text():
    for text in (README, TX.EINLEITUNG, TX.SO_FUNKTIONIERT, TX.MATHE, TX.grenzen_tabelle(), TX.annahmen_grenzen()):
        assert "TODO" not in text
    assert not re.search(r"\b\d+[,.]?\d* ?(s|Sekunden|ms)\b(?! ?\w*-?Seed)", TX.EINLEITUNG + TX.grenzen_tabelle() + TX.annahmen_grenzen())
