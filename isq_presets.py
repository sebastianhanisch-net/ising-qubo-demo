"""Permalink (Begrenzen), Voreinstellungen und Zufalls-Seed-Button (Standardmuster aus dem Demo-Portfolio; Auswahlfeld statt Knöpfen, weil es viele Voreinstellungen gibt)."""

import random
from dataclasses import dataclass

import streamlit as st

import isq_constants as C

LEER = "(eigene Einstellung)"


@dataclass(frozen=True)
class SettingSpec:
    url_param: str
    caster: type
    default: object
    lo: float | None = None
    hi: float | None = None
    werte: tuple = ()  # bei diskreten Reglern die erlaubten Werte
    schritt: int = 1  # Schrittweite des Reglers (Werte aus der Adresszeile werden darauf gerastet)


def _wahr(text) -> bool:
    return str(text).strip().lower() in ("1", "true", "ja", "wahr")


SETTING_SPECS = {
    "instanz_select": SettingSpec("inst", str, C.DEFAULT_INSTANZ, werte=tuple(C.INSTANZEN)),
    "falle_select": SettingSpec("falle", str, C.DEFAULT_FALLE, werte=tuple(C.FALLEN)),
    "n_slider": SettingSpec("n", int, C.DEFAULT_N, C.N_MIN, C.N_MAX),
    "p_select": SettingSpec("p", float, C.DEFAULT_P, werte=C.P_WERTE),
    "w_select": SettingSpec("W", int, C.DEFAULT_W, werte=C.W_WERTE),
    "b_slider": SettingSpec("b", int, C.DEFAULT_B, C.B_MIN, C.B_MAX),
    "seed_input": SettingSpec("seed", int, C.DEFAULT_SEED, 0, C.SEED_MAX),
    "n2_slider": SettingSpec("n2", int, C.DEFAULT_N2, C.N2_MIN, C.N2_MAX),
    "p2_select": SettingSpec("p2", float, C.DEFAULT_P2, werte=C.P2_WERTE),
    "w2_select": SettingSpec("W2", int, C.DEFAULT_W, werte=C.W_WERTE),
    "m_slider": SettingSpec("m", int, C.DEFAULT_M, C.M_MIN, C.M_MAX, schritt=C.M_SCHRITT),
    "spiegelung_toggle": SettingSpec("sp", _wahr, True, werte=(True, False)),
    "vergleich_toggle": SettingSpec("vgl", _wahr, False, werte=(True, False)),
    "w2b_select": SettingSpec("W2b", int, 100, werte=C.W_WERTE),
    "seed2_input": SettingSpec("seed2", int, C.DEFAULT_SEED2, 0, C.SEED2_MAX),
    "seed2b_input": SettingSpec("seed2b", int, 2, 0, C.SEED2_MAX),
    "n3_slider": SettingSpec("n3", int, C.DEFAULT_N3, C.N3_MIN, C.N3_MAX),
    "b3_slider": SettingSpec("b3", int, C.DEFAULT_B3, C.B_MIN, C.B_MAX),
    "m3_slider": SettingSpec("m3", int, C.DEFAULT_M3, C.M3_MIN, C.M3_MAX, schritt=C.M3_SCHRITT),
    "seed3_input": SettingSpec("seed3", int, C.DEFAULT_SEED2, 0, C.SEED2_MAX),
    "n4_slider": SettingSpec("n4", int, C.DEFAULT_N4, C.N4_MIN, C.N4_MAX),
    "p4_select": SettingSpec("p4", float, C.DEFAULT_P, werte=C.P_WERTE),
    "k4_slider": SettingSpec("k4", int, C.DEFAULT_K4, C.K4_MIN, C.K4_MAX),
}
PRESET_KEYS = {
    "instanz": "instanz_select", "falle": "falle_select", "n": "n_slider", "p": "p_select", "W": "w_select", "b": "b_slider", "seed": "seed_input",
    "n2": "n2_slider", "p2": "p2_select", "W2": "w2_select", "m": "m_slider", "spiegelung": "spiegelung_toggle", "vergleich": "vergleich_toggle",
    "W2b": "w2b_select", "seed2": "seed2_input", "seed2b": "seed2b_input", "n3": "n3_slider", "b3": "b3_slider", "m3": "m3_slider", "seed3": "seed3_input",
    "n4": "n4_slider", "p4": "p4_select", "k4": "k4_slider",
}


def init_session_state_defaults():
    for state_key, spec in SETTING_SPECS.items():
        if state_key not in st.session_state:
            st.session_state[state_key] = spec.default


def bounds(state_key):
    spec = SETTING_SPECS[state_key]
    return spec.lo, spec.hi


def begrenze(spec: SettingSpec, value):
    """Wert auf die Reglergrenzen bzw. die erlaubten Werte bringen; None, wenn nichts Passendes."""
    if spec.werte:
        return value if value in spec.werte else None
    if spec.schritt > 1 and spec.lo is not None:
        value = int(spec.lo) + round((value - spec.lo) / spec.schritt) * spec.schritt
    if spec.lo is not None:
        value = max(spec.lo, value)
    if spec.hi is not None:
        value = min(spec.hi, value)
    return value


def load_permalink_settings():
    """Einmal je Sitzung: Werte aus der Adresszeile übernehmen, auf die Reglergrenzen begrenzt."""
    if "permalink_loaded" in st.session_state:
        return
    qp = st.query_params
    for state_key, spec in SETTING_SPECS.items():
        if spec.url_param in qp:
            try:
                value = begrenze(spec, spec.caster(qp[spec.url_param]))
            except (ValueError, TypeError):
                continue
            if value is not None:
                st.session_state[state_key] = value
    st.session_state["permalink_loaded"] = True


def sync_query_params(values):
    """`values`: {state_key: aktueller Wert}; die Adresszeile spiegelt die Konfiguration."""
    try:
        for state_key, value in values.items():
            st.query_params[SETTING_SPECS[state_key].url_param] = str(value)
    except Exception:
        pass


def apply_preset(name):
    """Setzt JEDEN Regler (auch den, zu dem die Voreinstellung nichts sagt, auf seinen Standardwert)."""
    for key, state_key in PRESET_KEYS.items():
        st.session_state[state_key] = C.PRESETS[name].get(key, SETTING_SPECS[state_key].default)


def aktives_preset():
    """Name der Voreinstellung, deren Werte GENAU den aktuellen Einstellungen entsprechen, sonst None.

    Zustandslos: verglichen wird jeder Regler aus SETTING_SPECS (eine Voreinstellung ohne Eintrag für einen Regler meint dessen Standardwert) mit dem Session State.
    Ein später ergänzter Regler braucht nur seinen Eintrag in SETTING_SPECS, dann hebt auch seine Änderung die Markierung auf (tests/test_layout.py prüft das für jeden Regler)."""
    preset_key_of = {state_key: key for key, state_key in PRESET_KEYS.items()}
    for name, preset in C.PRESETS.items():
        if all(
            st.session_state.get(state_key, spec.default) == preset.get(preset_key_of.get(state_key), spec.default)
            for state_key, spec in SETTING_SPECS.items()
        ):
            return name
    return None


def _preset_gewaehlt():
    name = st.session_state.get("preset_select")
    if name in C.PRESETS:
        apply_preset(name)


def sidebar_presets():
    """Schnellstart oben in der Seitenleiste als Auswahlfeld (16 Voreinstellungen); es zeigt die aktive und springt auf „eigene Einstellung“, sobald ein Regler geändert wird."""
    st.header("🎯 Schnellstart")
    st.caption("Ein Beispiel laden; danach bleiben alle Regler frei.")
    aktiv = aktives_preset()
    st.session_state["preset_select"] = aktiv or LEER
    st.selectbox("Beispiel", [LEER, *C.PRESETS], key="preset_select", on_change=_preset_gewaehlt, label_visibility="collapsed")
    if aktiv:
        st.caption(C.PRESET_HELP.get(aktiv, ""))


def randomize_seed():
    st.session_state["seed_input"] = random.randint(0, C.SEED_MAX)
