"""End-to-end-Test mit Streamlits AppTest: lädt app.py mit den Standardeinstellungen, wählt jede Voreinstellung, fährt jeden Regler an seine Grenzen (einzeln, alle Minima, alle Maxima),
stellt jede Aufgabe und jede Fehlerart ein und prüft, dass nie ein Python-Fehler auftritt (insbesondere StreamlitDuplicateElementId und Slider mit min == max)."""

import itertools
import os

import pytest
from streamlit.testing.v1 import AppTest

import isq_constants as C
import isq_presets as P

APP_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app.py")
TIMEOUT = int(os.environ.get("APPTEST_TIMEOUT", "300"))
ARTEN = ("slider", "number_input", "selectbox", "toggle")


def _app() -> AppTest:
    at = AppTest.from_file(APP_PATH, default_timeout=TIMEOUT)
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    return at


def _regler(at, key):
    for art in ARTEN:
        try:
            return getattr(at.sidebar, art)(key=key)
        except KeyError:
            continue
    raise AssertionError(key)


def _setze(at, key, wert):
    """Wert eines Reglers setzen, auch eines deaktivierten (AppTest verweigert die Bedienung deaktivierter Regler, ein Browser ebenfalls)."""
    at.session_state[key] = wert


def _lauf(at, was):
    at.run()
    assert not at.exception, (was, [str(e) for e in at.exception])


def test_app_laedt_ohne_fehler_und_hat_die_pflichtteile():
    at = _app()
    titel = [m.value for m in at.markdown]
    assert any("Kernfrage" in t for t in titel) and any("Wo die Annahmen enden" in s.value for s in at.subheader)
    assert [e.label for e in at.expander] and any("Mathematische Formulierung" in e.label for e in at.expander)
    assert any("Annahmen, Grenzen und bekannte Probleme" in e.label for e in at.expander)
    assert at.get("plotly_chart")  # Diagramme sind da


def test_jeder_knopf_ohne_fehler():
    labels = [b.label for b in _app().button]
    assert labels
    for i, label in enumerate(labels):
        at = _app()
        at.button[i].click()
        _lauf(at, label)


def test_jeder_slider_an_min_und_max_einzeln():
    keys = [s.key for s in _app().sidebar.slider]
    for key in keys:
        for rand in ("min", "max"):
            at = _app()
            w = _regler(at, key)
            w.set_value(int(w.min if rand == "min" else w.max))
            _lauf(at, (key, rand))


def test_jeder_slider_alle_minima_und_alle_maxima_gleichzeitig():
    for rand in ("min", "max"):
        at = _app()
        for key in [s.key for s in at.sidebar.slider]:
            w = _regler(at, key)
            w.set_value(int(w.min if rand == "min" else w.max))
        _lauf(at, rand)


def test_jede_auswahl_der_seitenleiste_ohne_fehler():
    for sb in _app().sidebar.selectbox:
        if sb.key == "preset_select":
            continue
        for wert in P.SETTING_SPECS[sb.key].werte:
            at = _app()
            _setze(at, sb.key, wert)
            _lauf(at, (sb.key, wert))


def test_jede_aufgabe_mit_jeder_fehlerart():
    for instanz, falle in itertools.product(C.INSTANZEN, C.FALLEN):
        at = _app()
        _setze(at, "instanz_select", instanz)
        _setze(at, "falle_select", falle)
        _lauf(at, (instanz, falle))
        assert at.sidebar.selectbox(key="preset_select").value in (P.LEER, *C.PRESETS)


@pytest.mark.parametrize("instanz", list(C.ZUFALL))
def test_zufallsinstanz_am_reglerrand(instanz):
    for n, p, Wg, b in ((C.N_MIN, 0.1, 1, C.B_MIN), (C.N_MAX, 0.9, 100, C.B_MAX), (C.N_MAX, 0.1, 100, C.B_MIN), (C.N_MIN, 0.9, 1, C.B_MAX)):
        at = _app()
        _setze(at, "instanz_select", instanz)
        _setze(at, "n_slider", n)
        _setze(at, "p_select", p)
        _setze(at, "w_select", Wg)
        _setze(at, "b_slider", b)
        _lauf(at, (instanz, n, p, Wg, b))


def test_zahlenpartition_ohne_genug_verschiedene_zahlen_zeigt_hinweis():
    at = _app()
    _setze(at, "instanz_select", "npp")
    _setze(at, "n_slider", 20)
    _setze(at, "b_slider", 4)
    _lauf(at, "npp 20 4")
    assert any("verschiedenen ziehen" in w.value for w in at.warning)
    at = _app()
    _setze(at, "n3_slider", 18)
    _setze(at, "b3_slider", 4)
    _lauf(at, "npp 18 4")
    assert any("verschiedenen ziehen" in i.value for i in at.info)


def test_versuch_2_alle_n_auch_die_nicht_in_der_tabelle():
    for n2 in range(C.N2_MIN, C.N2_MAX + 1):
        at = _app()
        _setze(at, "n2_slider", n2)
        _setze(at, "vergleich_toggle", True)
        _setze(at, "spiegelung_toggle", False)
        _lauf(at, n2)


def test_versuch_2_eingefroren_ab_n_19_ist_live_nicht_rechnend():
    at = _app()
    _setze(at, "n2_slider", 20)
    _lauf(at, 20)
    assert _regler(at, "seed2_input").disabled and _regler(at, "vergleich_toggle").disabled and _regler(at, "w2b_select").disabled
    assert any("Eingefrorene Tabelle" in c.value for c in at.caption)


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_jede_voreinstellung_laeuft(name):
    at = _app()
    at.sidebar.selectbox(key="preset_select").select(name)
    _lauf(at, name)


def test_permalink_laedt_werte_und_begrenzt_sie():
    at = AppTest.from_file(APP_PATH, default_timeout=TIMEOUT)
    at.query_params["n2"] = "999"
    at.query_params["m"] = "47"
    at.query_params["p2"] = "0.55"  # kein Tabellenwert: ignoriert
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    assert _regler(at, "n2_slider").value == C.N2_MAX and _regler(at, "m_slider").value == 50 and _regler(at, "p2_select").value == C.DEFAULT_P2
