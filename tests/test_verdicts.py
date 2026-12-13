"""Verdikte als reine Funktionen: jeder Fall (Spiegelung drin, zu wenige Graphen, k = 0, k = mc, Zwischenwert, Vergleich mit Rauschregel) und jede Aussage an beiden Rändern."""

import isq_constants as C
import isq_evaluation as EV
import isq_reiter as RT


def test_spiegelung_nicht_herausgerechnet_sagt_nichts():
    art, text = EV.verdict_bahnen(14, 0.9, 1, 100, 100, 70, False, 100)
    assert art == "warning" and "100 von 100 Graphen" in text and "Spiegelung" in text and "sagt nichts" in text


def test_zu_wenige_zusammenhaengende_nennt_keinen_anteil():
    for mc in (0, C.MIN_ZUSAMMENHAENGEND - 1):
        art, text = EV.verdict_bahnen(12, 0.1, 1, 100, mc, 0, True)
        assert art == "warning" and "zu wenige" in text and "Anteil" not in text.replace("für einen Anteil", "")
    art, text = EV.verdict_bahnen(12, 0.1, 1, 100, C.MIN_ZUSAMMENHAENGEND, 5, True)
    assert art == "info" and "5 von 20" in text  # genau 20: erlaubt


def test_kein_fall_gefunden_nennt_die_obergrenze_der_dreierregel():
    art, text = EV.verdict_bahnen(14, 0.9, 100, 100, 100, 0, True)
    assert art == "info" and "0 von 100" in text and "kein Fall gefunden" in text and "höchstens etwa 0,030" in text


def test_alle_faelle_nennt_die_untergrenze():
    art, text = EV.verdict_bahnen(14, 0.9, 1, 100, 100, 100, True)
    assert art == "info" and "in allen 100" in text and "mindestens etwa 0,970" in text


def test_zwischenwert_mit_zwei_standardfehlern():
    art, text = EV.verdict_bahnen(14, 0.9, 1, 100, 100, 70, True)
    assert art == "info" and "70 von 100" in text and "0,70 ± 0,09" in text and "zwei Standardfehler" in text


def test_anteil_ist_nie_null_breit():
    for k, m in ((0, 20), (20, 20), (1, 1000)):
        q, se = EV.anteil(k, m)
        assert q == k / m and se > 0


def test_vergleich_rauschregel():
    art, text = EV.verdict_vergleich(14, 20, 10, 20, "A", "B")
    assert art == "info" and "nicht vom Zufall zu trennen" in text and "1,4" in text
    art, text = EV.verdict_vergleich(7, 20, 7, 20, "A", "B")
    assert art == "info" and "gleiche Zähler" in text and "nicht vom Zufall zu trennen" in text


def test_vergleich_beide_richtungen_und_zu_wenige():
    art, text = EV.verdict_vergleich(4, 100, 70, 100, "A", "B")
    assert art == "success" and "B ist größer" in text
    art, text = EV.verdict_vergleich(70, 100, 4, 100, "A", "B")
    assert art == "success" and "A ist größer" in text
    art, text = EV.verdict_vergleich(1, 19, 10, 20, "A", "B")
    assert art == "warning" and "zu wenige" in text


def test_zerlegungen_faelle():
    assert "kein Fall gefunden" in EV.verdict_zerlegungen(10, 14, 100, 0, 1)[1]
    assert "in allen 100 Instanzen" in EV.verdict_zerlegungen(14, 8, 100, 100, 16)[1] and "Median 16 Zerlegungen" in EV.verdict_zerlegungen(14, 8, 100, 100, 16)[1]
    art, text = EV.verdict_zerlegungen(14, 17, 100, 2, 1)
    assert "2 von 100" in text and "b/n = 1,21" in text and "Median 1 Zerlegung." in text


def test_groesse_stimmt_und_abweichung_ist_ein_fehler():
    zeilen = [("Max-Cut", 5, 5, 5, 5), ("Färbung", 15, 30, 15, 30)]
    assert EV.verdict_groesse(zeilen)[0] == "success"
    zeilen[1] = ("Färbung", 15, 29, 15, 30)
    art, text = EV.verdict_groesse(zeilen)
    assert art == "error" and "gezählt 15 Variablen und 29 Kopplungen" in text


def test_instanz_verdikte_faelle(fuenfeck):
    b = EV.analysiere("fuenfeck", 5, 0.5, 1, 8, 9000)
    art, text = EV.verdict_instanz(b)
    assert art == "success" and "32 von 32" in text and "10 Grundzustände" in text and "5 Bahnen" in text
    b = EV.analysiere("fuenfeck", 5, 0.5, 1, 8, 9000, "vorzeichen")
    art, text = EV.verdict_instanz(b)
    assert art == "error" and "von 32 Belegungen nicht" in text
    b = EV.analysiere("fuenfeck", 5, 0.5, 1, 8, 9000, "doppelt")
    assert EV.verdict_instanz(b)[0] == "error"


def test_rosenberg_verdikt_an_den_drei_werten():
    assert RT.verdict_rosenberg(0.5, RT.rosenberg_zeilen(0.5))[0] == "error"
    assert RT.verdict_rosenberg(1, RT.rosenberg_zeilen(1))[0] == "warning"
    assert RT.verdict_rosenberg(2, RT.rosenberg_zeilen(2))[0] == "success"
