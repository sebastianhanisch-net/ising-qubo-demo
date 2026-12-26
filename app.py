"""Aus einem Problem wird eine Matrix - interaktive Konzept-Demo
Sebastian Hanisch - Operations Research und Machine Learning

QUBO und Ising als zwei Schreibweisen derselben Funktion: Umrechnung samt Fallen, nachgerechnet für alle 2^n Belegungen, und die Frage, wie oft der beste Zustand
mehr als einen Grundzustand hat, der nicht bloß ein Spiegelbild ist (Max-Cut, Zahlenpartition).

Lauffähig mit: streamlit run app.py
"""

import streamlit as st

# ruff: noqa: E402  (die Hilfsimporte stehen absichtlich hinter dem ersten Aufruf von modul_frisch)
import modul_frisch

modul_frisch.aktualisieren(__file__)  # vor den Hilfsimporten: nach einem Update neu laden, bevor einzelne Namen importiert werden

import isq_constants as C
import isq_evaluation as EV
import isq_model as M
import isq_reiter as RT
import isq_texte as TX
from isq_layout import dunkles_design, kopf_css
from isq_presets import (
    bounds,
    init_session_state_defaults,
    load_permalink_settings,
    randomize_seed,
    sidebar_presets,
    sync_query_params,
)
from isq_visualization import build_anteil_b, build_anteil_p, build_graph, build_matrizen

modul_frisch.aktualisieren(__file__)  # zweiter Aufruf: Stand der eben erst geladenen Hilfsmodule merken

st.set_page_config(page_title="Aus einem Problem wird eine Matrix – Sebastian Hanisch", layout="wide")


@st.cache_data(show_spinner=False)
def _analyse(instanz, n, p, Wg, b, seed, falle):
    return EV.analysiere(instanz, n, p, Wg, b, seed, falle)


@st.cache_data(show_spinner=False)
def _stapel(n, p, Wg, m, seed):
    return EV.maxcut_stapel_oder_tabelle(n, p, Wg, m, seed)


@st.cache_data(show_spinner=False)
def _npp(n, b, m, seed):
    return EV.npp_stapel(n, b, m, seed)


@st.cache_data(show_spinner=False)
def _groesse(n, p, k):
    return EV.groesse_tabelle(n, p, k)


@st.cache_data(show_spinner=False)
def _modularitaet_beste():
    return RT.beste_zweiteilungen()


def zeige(verdikt):
    """Verdikt (Art, Text) als farbiger Kasten."""
    getattr(st, verdikt[0])(verdikt[1])


# Fester Kopf: nur der Titel bleibt beim Scrollen oben (Stylesheet in isq_layout.py).
st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title("🧩 Aus einem Problem wird eine Matrix")
st.markdown(TX.EINLEITUNG)

# erklaerseite:einfach:start (erzeugt von tools/set_demo_explainer.py (Website-Repo) aus tools/content/explainers/problem-als-matrix-erklaert.json, nicht von Hand ändern)
with st.expander("💬 In einfachen Worten"):
    st.markdown(
        """
Die Demo schreibt Aufgaben als Tabelle, genauer als Matrix: eine Zahl je Ja/Nein-Entscheidung und eine je Paar von Entscheidungen. Das heißt **QUBO**. Das **Ising-Modell** aus der Physik schreibt dieselbe Funktion mit Plus und Minus statt Ja und Nein. Die Demo rechnet nach, dass beide Schreibweisen für jede Belegung dieselbe Energie ergeben, und zeigt drei typische Fehler bei der Umrechnung. Dann zählt sie, wie oft der beste Zustand nicht eindeutig ist. Das Spiegelbild einer besten Lösung, bei dem alle Entscheidungen vertauscht sind, zählt dabei nicht mit, andere Gleichstände schon. Die Messungen gelten für zufällig erzeugte, erfundene Aufgaben, nicht für andere Netze.

[Ausführlich und verständlich erklärt, mit Fachteil](https://sebastianhanisch.net/problem-als-matrix-erklaert.html)
        """
    )
# erklaerseite:einfach:end

with st.expander("So funktioniert Aus einem Problem wird eine Matrix", expanded=True):
    st.markdown(TX.SO_FUNKTIONIERT)

st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Szenario zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()  # Schnellstart oben, das aktive Preset ist hervorgehoben
    st.header("⚙️ Einstellungen")
    st.markdown("**Versuch 1: Instanz und Fehler**")
    instanz = st.selectbox("Aufgabe", list(C.INSTANZEN), key="instanz_select", format_func=C.INSTANZEN.get, help="Fünf feste Beispiele zum Nachrechnen oder eine Zufallsinstanz.")
    zufall = instanz in C.ZUFALL
    art = EV.ART[instanz]
    falle = st.selectbox("Umrechnung", list(C.FALLEN), key="falle_select", format_func=C.FALLEN.get, help="Richtig, oder einer von drei typischen Fehlern; der Prüfer zählt, was er anrichtet.")
    n = st.slider("Zahl der Variablen n", *bounds("n_slider"), key="n_slider", help="Wirkt nur bei Zufallsinstanzen; die festen Beispiele haben ihre Größe.")
    p = st.selectbox("Kantenwahrscheinlichkeit bzw. Dichte p", C.P_WERTE, key="p_select", format_func=EV.pdez, disabled=not (zufall and art in ("maxcut", "mis", "qubo")),
                     help="Bei Max-Cut und unabhängiger Menge die Kantenwahrscheinlichkeit, beim Zufalls-QUBO der Anteil besetzter Matrixeinträge.")
    Wg = st.selectbox("Gewichte 1 bis W", C.W_WERTE, key="w_select", disabled=not (zufall and art in ("maxcut", "qubo")), help="Kantengewichte bzw. Beträge der Matrixeinträge, gleichverteilt von 1 bis W.")
    b = st.slider("Bits b der Zahlen (1 bis 2^b)", *bounds("b_slider"), key="b_slider", help="Wirkt nur bei der Zahlenpartition als Zufallsinstanz; größer als 20 wird nicht gerechnet (die float64-Rechnung weicht ab etwa b = 24 nachweislich ab; b ≤ 20 hält Abstand dazu).")
    seed = st.number_input("Zufalls-Seed der Instanz", *bounds("seed_input"), key="seed_input", step=1, disabled=not zufall)
    st.button("🎲 Neue Instanz generieren", width="stretch", on_click=randomize_seed, help="Wirkt nur bei Zufallsinstanzen.")

    st.markdown("**Versuch 2: viele Max-Cut-Graphen**")
    n2 = st.slider("Knoten n", *bounds("n2_slider"), key="n2_slider", help="Bis n = 18 wird live gerechnet; n = 19 und 20 stehen nur in der eingefrorenen Tabelle.")
    live2 = n2 <= C.N2_LIVE_MAX
    p2 = st.selectbox("Kantenwahrscheinlichkeit p", C.P2_WERTE, key="p2_select", format_func=EV.pdez)
    W2 = st.selectbox("Gewichte 1 bis W", C.W_WERTE, key="w2_select")
    m = st.slider("Zahl der Graphen m", *bounds("m_slider"), key="m_slider", step=C.M_SCHRITT, help="Wirkt nur bis n = 18; darüber zählt die eingefrorene Tabelle.")
    spiegelung = st.toggle("Spiegelung herausrechnen", key="spiegelung_toggle", help="Gezählt wird nur, was nicht bloß ein Spiegelbild ist (Bahnen > 1), unter den zusammenhängenden Graphen.")
    seed2 = st.number_input("Zufalls-Seed der Graphen", *bounds("seed2_input"), key="seed2_input", step=1, disabled=not live2)
    vergleich = st.toggle("Mit einer zweiten Einstellung vergleichen", key="vergleich_toggle", disabled=not live2)
    W2b = st.selectbox("Zweite Einstellung: Gewichte 1 bis W", C.W_WERTE, key="w2b_select", disabled=not (live2 and vergleich))
    seed2b = st.number_input("Zweite Einstellung: Zufalls-Seed", *bounds("seed2b_input"), key="seed2b_input", step=1, disabled=not (live2 and vergleich))

    st.markdown("**Versuch 3: Zahlenpartition**")
    n3 = st.slider("Zahlen n", *bounds("n3_slider"), key="n3_slider")
    b3 = st.slider("Bits b (Zahlen aus 1 bis 2^b)", *bounds("b3_slider"), key="b3_slider")
    m3 = st.slider("Zahl der Instanzen m", *bounds("m3_slider"), key="m3_slider", step=C.M3_SCHRITT)
    seed3 = st.number_input("Zufalls-Seed der Zahlen", *bounds("seed3_input"), key="seed3_input", step=1)

    st.markdown("**Versuch 4: Größe der Matrix**")
    n4 = st.slider("Knoten n", *bounds("n4_slider"), key="n4_slider")
    p4 = st.selectbox("Kantenwahrscheinlichkeit p", C.P_WERTE, key="p4_select", format_func=EV.pdez)
    k4 = st.slider("Farben k", *bounds("k4_slider"), key="k4_slider")

sync_query_params({
    "instanz_select": instanz, "falle_select": falle, "n_slider": int(n), "p_select": p, "w_select": int(Wg), "b_slider": int(b), "seed_input": int(seed),
    "n2_slider": int(n2), "p2_select": p2, "w2_select": int(W2), "m_slider": int(m), "spiegelung_toggle": spiegelung, "vergleich_toggle": vergleich,
    "w2b_select": int(W2b), "seed2_input": int(seed2), "seed2b_input": int(seed2b), "n3_slider": int(n3), "b3_slider": int(b3), "m3_slider": int(m3), "seed3_input": int(seed3),
    "n4_slider": int(n4), "p4_select": p4, "k4_slider": int(k4),
})

# --- Versuch 1 -----------------------------------------------------------------------------------------------------------------------------------

st.markdown("## 🎯 Versuch 1: Vom Problem zur Matrix")
befund = None
try:
    befund = _analyse(instanz, int(n), float(p), int(Wg), int(b), int(seed), falle)
except EV.InstanzFehler as e:
    st.warning(str(e))
if befund is not None:
    st.caption(f"{befund.beschreibung}; {befund.n} Variablen.")
    k1, k2, k3, k4_ = st.columns(4)
    k1.metric("Variablen", befund.n)
    k2.metric("Kleinste Energie", f"{befund.emin:g}".replace(".", ","))
    k3.metric("Grundzustände g", befund.g)
    k4_.metric("Bahnen (Spiegelungen herausgerechnet)", befund.bahnen)
    zeige(EV.verdict_instanz(befund))
    st.plotly_chart(build_matrizen(befund.Q, befund.h, befund.J), width="stretch", key="matrizen_chart")
    st.caption(f"Konstante: QUBO c = {befund.c:g}, Ising c' = {befund.cc:g}. Auf der Diagonale des rechten Bildes steht das Feld h; die Kopplungen J stehen oberhalb.".replace(".", ","))
    if befund.kanten is not None and befund.art in ("maxcut", "mis") and befund.grundzustaende:
        idx = 1
        if len(befund.grundzustaende) > 1:
            idx = st.slider("Grundzustand zeigen (Nr.)", 1, len(befund.grundzustaende))
        x = befund.grundzustaende[idx - 1]
        st.plotly_chart(build_graph(befund.n, befund.kanten, x, befund.art), width="stretch", key="graph_chart")
        st.caption("Max-Cut: die beiden Farben sind die beiden Seiten, durchgezogene Linien sind geschnittene Kanten. Unabhängige Menge: farbig sind die gewählten Knoten." if befund.art == "maxcut"
                   else "Farbig sind die gewählten Knoten; Kanten, deren beide Enden gewählt wären, gäbe es in einem Grundzustand nicht.")
    if befund.grundzustaende:
        zeilen = [{"Nr.": i + 1, "x (0/1 je Variable)": "".join(str(v) for v in x_)} for i, x_ in enumerate(befund.grundzustaende)]
        st.markdown(f"**Grundzustände** (die ersten {len(zeilen)} von {befund.g}):")
        st.dataframe(zeilen, hide_index=True, width="stretch")

st.markdown("---")

# --- Kernfrage und Versuch 2 ------------------------------------------------------------------------------------------------------------------------

st.markdown("## ❓ Kernfrage: Wie oft gibt es mehr als einen Grundzustand?")
st.info(TX.kernbotschaft())
try:
    with st.spinner(f"Rechne Graphen mit je 2^{int(n2)} Belegungen (live bis n = {C.N2_LIVE_MAX}, darüber die eingefrorene Tabelle) …"):
        r1 = _stapel(int(n2), float(p2), int(W2), int(m), int(seed2))
        r2 = _stapel(int(n2), float(p2), int(W2b), int(m), int(seed2b)) if (vergleich and live2) else None
except EV.InstanzFehler as e:
    st.warning(str(e))
    r1 = r2 = None
if r1 is not None:
    zeige(EV.verdict_bahnen(int(n2), float(p2), int(W2), r1["m"], r1["zusammenhaengend"], r1["bahnen_gt_1"], spiegelung, r1["g_mind_2"]))
    if r1["live"]:
        st.caption(f"Live gerechnet: {r1['m']} Graphen, Zufalls-Seed {int(seed2)}.")
    else:
        st.caption("Eingefrorene Tabelle (100 Graphen je Zelle, bei n = 19 und 20 je 60; Messreihe 100701); Graphenzahl und Zufalls-Seed gelten hier nicht.")
    if r2 is not None and spiegelung:
        if min(r1["zusammenhaengend"], r2["zusammenhaengend"]) >= C.MIN_ZUSAMMENHAENGEND:
            zeige(EV.verdict_vergleich(r1["bahnen_gt_1"], r1["zusammenhaengend"], r2["bahnen_gt_1"], r2["zusammenhaengend"], f"Gewichte 1 bis {int(W2)} (Zufalls-Seed {int(seed2)})",
                                       f"Gewichte 1 bis {int(W2b)} (Zufalls-Seed {int(seed2b)})"))
        else:
            st.warning(f"Vergleich nicht möglich: zusammenhängende Graphen {r1['zusammenhaengend']} und {r2['zusammenhaengend']}, nötig sind mindestens {C.MIN_ZUSAMMENHAENGEND} je Seite.")
    elif r2 is not None:
        st.info("Der Vergleich zweier Einstellungen zählt nur Bahnen > 1 unter den zusammenhängenden Graphen: „Spiegelung herausrechnen“ einschalten.")
    st.plotly_chart(build_anteil_p(int(n2), r1 if r1["live"] else None, float(p2), int(W2)), width="stretch", key="anteil_p_chart")
    st.caption("Linien: eingefrorene Tabelle (je Zelle 100 Graphen, bei n = 19 und 20 je 60), Balken zwei Standardfehler, Zellen mit weniger als 20 zusammenhängenden Graphen fehlen. Stern: gerade gerechnet.")

st.markdown("---")

# --- Versuch 3 -----------------------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Versuch 3: Zahlenpartition, viele oder eine Zerlegung")
st.caption(f"Zahlenpartition: n verschiedene Zufallszahlen aus 1 bis 2^b in zwei Gruppen gleicher Summe teilen. Angezeigt wird κ = b/n = {EV.dez(b3 / n3)}.")
if (1 << int(b3)) < int(n3):
    st.info(f"Aus den Zahlen 1 bis 2^{int(b3)} = {1 << int(b3)} lassen sich keine {int(n3)} verschiedenen ziehen: b mindestens {M.b_minimum(int(n3))} wählen oder n verkleinern.")
else:
    with st.spinner(f"Rechne {int(m3)} Instanzen mit je 2^{int(n3)} Belegungen …"):
        r3 = _npp(int(n3), int(b3), int(m3), int(seed3))
    zeige(EV.verdict_zerlegungen(int(n3), int(b3), r3["m"], r3["bahnen_gt_1"], r3["median"]))
    st.plotly_chart(build_anteil_b(r3, int(n3), int(b3)), width="stretch", key="anteil_b_chart")
    st.caption("Linien: eingefrorene Tabelle (nur b bis 20; n = 10: 300 Instanzen je Zelle, n = 14: 200, n = 18: 100, n = 20: 60). Stern: gerade gerechnet. Unter die Hälfte sinkt der Anteil für alle vier n zwischen b/n = 0,78 und 0,93; ob sich diese Stelle mit n verschiebt, zeigt das Raster nicht.")

st.markdown("---")

# --- Versuch 4 -----------------------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Versuch 4: Wie groß wird die Matrix?")
kanten4, zeilen4 = _groesse(int(n4), float(p4), int(k4))
zeige(EV.verdict_groesse(zeilen4))
st.dataframe(
    [{"Problem": name, "Variablen (gezählt)": v, "Kopplungen (gezählt)": kp, "Variablen (Formel)": vf, "Kopplungen (Formel)": kf} for name, v, kp, vf, kf in zeilen4],
    hide_index=True, width="stretch",
)
st.caption(f"Derselbe Zufallsgraph für Max-Cut und Färbung (fester Zufalls-Seed {C.DEFAULT_SEED}): {int(n4)} Knoten, {len(kanten4)} Kanten. Zahlenpartition mit den Zahlen 1 bis {int(n4)}. "
           "Eine Kopplung ist ein Eintrag oberhalb der Diagonale, der nicht null ist.")
st.markdown(
    "Rundreise und Rucksack werden hier nicht gezählt. Nur zur Größenordnung, nach eigener Herleitung (nicht gerechnet, Literatur nicht eingesehen): Bei der üblichen Kodierung braucht die Rundreise mit n Orten n² Variablen (je Ort und Position eine); "
    "beim Rucksack mit n Gegenständen und Kapazität C sind es bei der kompakten Kodierung mit binärem Schlupf etwa n + ⌊log₂ C⌋ + 1 Variablen. Die Übersetzung dieser beiden Aufgaben gehört zu Stück 5 der Reihe „Ising und QUBO“."
)

st.markdown("---")

# --- Reiter -------------------------------------------------------------------------------------------------------------------------------------

tab_mod, tab_ros = st.tabs(["Modularität als Ising", "Rosenberg-Ersetzung"])
with tab_mod:
    st.markdown(
        "Die **Modularität** (Newman) misst, wie gut eine Zweiteilung eines Graphen Gemeinschaften trifft. Mit Spins $s_i = \\pm 1$ ist sie $Q = s^\\top B s / (4m)$ mit $B_{ij} = A_{ij} - k_i k_j / (2m)$: "
        "ein Ising ohne Feld. Hier: zwei Dreiecke, verbunden durch eine Kante (6 Knoten, 7 Kanten); alle 64 Zweiteilungen sind nachgerechnet."
    )
    gruppe = st.multiselect("Knoten in Gruppe 1", list(range(RT.MOD_N)), default=list(C.DEFAULT_MOD_GRUPPE), key="mod_gruppe")
    xg = [1 if i in gruppe else 0 for i in range(RT.MOD_N)]
    q_def = RT.modularitaet_definition(RT.MOD_N, RT.MOD_KANTEN, xg)
    q_spin = RT.modularitaet_spin(RT.MOD_N, RT.MOD_KANTEN, xg)
    beste, liste = _modularitaet_beste()
    st.plotly_chart(build_graph(RT.MOD_N, [(i, j, 1) for i, j in RT.MOD_KANTEN], xg, "maxcut"), width="stretch", key="mod_graph")
    if q_def == q_spin:
        st.success(f"Modularität dieser Teilung: {EV.dez(float(q_def), 4)} nach der Definition, ebenso nach der Spin-Form. Größte Modularität über alle 64 Teilungen: {EV.dez(float(beste), 4)}, "
                   f"erreicht von {len(liste)} Belegungen (die Spiegelung eingeschlossen).")
    else:
        st.error("Definition und Spin-Form weichen ab: das darf nicht vorkommen.")
with tab_ros:
    st.markdown(
        "Ein Produkt aus **drei** Variablen ($-xyz$) ist kein QUBO-Term. Rosenberg ersetzt $xy$ durch eine neue Variable $w$ und straft Abweichungen: "
        "$-wz + M\\,(xy - 2xw - 2yw + 3w)$. Der Strafterm ist 0 genau für $w = xy$, sonst mindestens 1."
    )
    mm = st.select_slider("Strafgewicht M", options=list(C.ROSENBERG_M), value=C.DEFAULT_ROSENBERG_M, key="ros_m")
    zr = RT.rosenberg_zeilen(mm)
    zeige(RT.verdict_rosenberg(mm, zr))
    st.dataframe([{"x": x_, "y": y_, "z": z_, "gewollt −xyz": gw, "kleinste Energie über w": er, "w im Minimum": ", ".join(str(v) for v in ws), "stimmt": "ja" if ok else "nein"}
                  for x_, y_, z_, gw, er, ok, ws in zr], hide_index=True, width="stretch")

st.markdown("---")

# --- Grenzen -------------------------------------------------------------------------------------------------------------------------------------

st.subheader("🚧 Wo die Annahmen enden")
st.markdown(TX.grenzen_tabelle())

with st.expander("⚠️ Annahmen, Grenzen und bekannte Probleme"):
    st.markdown(TX.annahmen_grenzen())

with st.expander("📐 Mathematische Formulierung"):
    # erklaerseite:lesehilfe:start (erzeugt von tools/set_demo_explainer.py (Website-Repo) aus tools/content/explainers/problem-als-matrix-erklaert.json, nicht von Hand ändern)
    st.markdown(
        r"""
**Lesehilfe.** Gegeben ist ein Problem (ein Graph, Zahlen, eine Matrix). Gesucht sind seine Grundzustände, die Belegungen mit der kleinsten Energie, und wie viele es gibt.

| Symbol | Bedeutung |
|---|---|
| $x_i \in \{0,1\}$, $s_i \in \{-1,+1\}$ | Ja/Nein-Entscheidung und Spin; $x = (1+s)/2$ |
| $Q_{ij}$, $c$ | Matrix und Konstante des QUBO (obere Dreiecksmatrix) |
| $h_i$, $J_{ij}$, $c'$ | Feld, Kopplungen und Konstante des Ising |
| $g$ | Zahl der Grundzustände im Raum aller $2^n$ Belegungen |
| $k$ | Zahl der Zusammenhangskomponenten (ein Knoten ohne Kante zählt als eine) |
| $w_{ij}$ | Gewicht der Kante $\{i,j\}$ (1 bis $W$) |
| $a_i$, $A$ | Zahlen der Zahlenpartition und ihre Summe |

[Schritt für Schritt erklärt, mit Herleitung und Literatur](https://sebastianhanisch.net/problem-als-matrix-erklaert.html#fachleute)
        """
    )
    # erklaerseite:lesehilfe:end
    st.markdown(TX.MATHE)

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html)."
)
