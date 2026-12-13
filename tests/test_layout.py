"""Layout (DEMO-PLAYBOOK §2): fester Kopf, Schnellstart oben in der Seitenleiste als Auswahlfeld, aktive Voreinstellung angezeigt.

Die Anzeige ist zustandslos (`aktives_preset` vergleicht jeden Regler aus SETTING_SPECS mit der Voreinstellung). Der Test unten stellt sicher, dass wirklich JEDER Regler der Seitenleiste dort steht
und seine Änderung die Voreinstellung aufhebt: sonst bliebe sie trotz Änderung angezeigt."""

import os
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import isq_constants as C
import isq_presets as P

APP = str(Path(__file__).resolve().parent.parent / "app.py")
TIMEOUT = int(os.environ.get("APPTEST_TIMEOUT", "300"))
REGLER_ARTEN = ("slider", "number_input", "select_slider", "selectbox", "radio", "toggle", "checkbox", "text_input")


def _app() -> AppTest:
    at = AppTest.from_file(APP, default_timeout=TIMEOUT)
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    return at


def _regler(at, key):
    for art in REGLER_ARTEN:
        try:
            return getattr(at.sidebar, art)(key=key)
        except KeyError:
            continue
    raise AssertionError(f"Regler {key} steht nicht in der Seitenleiste")


def _anderer_wert(widget, spec):
    """Ein gültiger Wert, der vom aktuellen verschieden ist."""
    if spec.werte:
        return next(v for v in spec.werte if v != widget.value)
    schritt = max(spec.schritt, 1)
    return widget.value + schritt if widget.value + schritt <= spec.hi else widget.value - schritt


def test_schnellstart_steht_oben_in_der_seitenleiste_und_nicht_im_hauptbereich():
    at = _app()
    auswahl = at.sidebar.selectbox(key="preset_select")
    assert list(auswahl.options) == [P.LEER, *C.PRESETS]
    assert at.sidebar.selectbox[0].key == "preset_select"  # das erste Element der Seitenleiste
    assert not [s for s in at.main.selectbox if s.key == "preset_select"]
    assert "Schnellstart" in at.sidebar.header[0].value


def test_titel_steht_im_festen_kopf():
    at = _app()
    assert "st-key-kopf" in " ".join(h.proto.body for h in at.get("html"))
    assert at.title[0].value


def test_beim_start_ist_die_erste_voreinstellung_angezeigt():
    assert _app().sidebar.selectbox(key="preset_select").value == next(iter(C.PRESETS))


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_gewaehlte_voreinstellung_setzt_jeden_regler_und_bleibt_angezeigt(name):
    at = _app()
    at.sidebar.selectbox(key="preset_select").select(name).run()
    assert not at.exception, [str(e) for e in at.exception]
    assert at.sidebar.selectbox(key="preset_select").value == name
    for key, state_key in P.PRESET_KEYS.items():
        assert _regler(at, state_key).value == C.PRESETS[name][key], (name, key)
    at.run()
    assert at.sidebar.selectbox(key="preset_select").value == name


def test_jeder_regler_der_seitenleiste_steht_in_setting_specs():
    at = _app()
    schluessel = {w.key for art in REGLER_ARTEN for w in getattr(at.sidebar, art) if w.key} - {"preset_select"}
    assert schluessel == set(P.SETTING_SPECS), sorted(schluessel ^ set(P.SETTING_SPECS))


@pytest.mark.parametrize("state_key", list(P.SETTING_SPECS))
def test_jede_reglerhandlung_hebt_die_voreinstellung_auf(state_key):
    at = _app()
    spec = P.SETTING_SPECS[state_key]
    start = at.sidebar.selectbox(key="preset_select").value
    w = _regler(at, state_key)
    at.session_state[state_key] = _anderer_wert(w, spec)  # auch deaktivierte Regler: AppTest verweigert deren Bedienung
    at.run()
    assert not at.exception, (state_key, [str(e) for e in at.exception])
    gezeigt = at.sidebar.selectbox(key="preset_select").value
    assert gezeigt != start, state_key  # die Voreinstellung vom Start ist aufgehoben
    if gezeigt != P.LEER:  # der neue Zustand kann genau einer anderen Voreinstellung entsprechen; dann stimmt jeder Regler mit ihr überein
        for key, sk in P.PRESET_KEYS.items():
            assert _regler(at, sk).value == C.PRESETS[gezeigt][key], (state_key, gezeigt, key)
