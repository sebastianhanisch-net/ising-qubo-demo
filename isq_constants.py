"""Konstanten: Regler-Grenzen, feste Annahmen, Farben und Voreinstellungen.

Komplexität am Reglermaximum (n = 20): Aufzählung aller 2^20 Belegungen samt Umrechnung, Gleichheitsprüfung und Bahnen (Halbierung, ein Matrixprodukt, 8 MB je Feld). Der Prüfer gegen
die Kantenliste prüft bei n bis 18 alle Belegungen, darüber 20.000 Zufallsbelegungen. Der Stapel (viele Instanzen je Klick) läuft live nur bis n = 18 und 100 Instanzen; n = 19 und 20 stehen nur
als eingefrorene Tabelle da. Zeiten stehen weder hier noch in der App noch in der README (sie hängen von Rechner und Last ab; die Cloud ist langsamer als ein Arbeitsplatzrechner)."""

# --- Beispiele und Zufallsinstanzen (Versuch 1) ----------------------------------------------------------------------------------------------
BEISPIELE = {
    "fuenfeck": "Beispiel 1: Max-Cut auf dem Fünfeck",
    "fuenfeck_gewichtet": "Beispiel 2: Max-Cut auf dem Fünfeck, Gewichte 1 bis 5",
    "k6": "Beispiel 3: Max-Cut auf dem vollständigen Graphen K₆",
    "zahlen": "Beispiel 4: Zahlenpartition (5, 4, 3, 2, 1)",
    "mis_fuenfeck": "Beispiel 5: unabhängige Menge auf dem Fünfeck",
}
ZUFALL = {
    "maxcut": "Max-Cut auf einem Zufallsgraphen",
    "npp": "Zahlenpartition mit Zufallszahlen",
    "mis": "Unabhängige Menge auf einem Zufallsgraphen",
    "qubo": "Zufalls-QUBO",
}
INSTANZEN = {**BEISPIELE, **ZUFALL}  # Schlüssel -> Anzeigename
DEFAULT_INSTANZ = "fuenfeck"

FALLEN = {
    "richtig": "Richtig umgerechnet",
    "abbildung": "Falsche Abbildung x = (1 − s) / 2",
    "vorzeichen": "Vorzeichen vertauscht (die größte statt der kleinsten Energie wird gesucht)",
    "doppelt": "Kopplungen J doppelt gezählt",
}
DEFAULT_FALLE = "richtig"

N_MIN, N_MAX, DEFAULT_N = 3, 20, 8  # Aufzählung aller 2^n Belegungen bis n = 20 live
P_WERTE = (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9)
DEFAULT_P = 0.5
W_WERTE = (1, 3, 10, 100)  # Kantengewichte 1..W (beim Zufalls-QUBO Beträge 1..W)
DEFAULT_W = 1
B_MIN, B_MAX, DEFAULT_B = 4, 20, 8  # Zahlen aus 1..2^b; B_MAX = 20: die float64-Rechnung weicht erst ab etwa b = 24 ab (gemessen), b <= 20 hält Abstand dazu
SEED_MAX, DEFAULT_SEED = 999999, 9000  # Abstimm-Seeds ab 9000, getrennt von den Mess-Seeds ab 100000
PRUEF_N_VOLL = 18  # bis hierhin der Prüfer gegen die Definition für ALLE 2^n Belegungen, darüber 20.000 Zufallsbelegungen
PRUEF_STICHPROBE = 20000
GRUNDZUSTAENDE_ZEIGEN = 12

# --- Viele Max-Cut-Graphen (Versuch 2) -------------------------------------------------------------------------------------------------------
N2_MIN, N2_MAX, DEFAULT_N2 = 10, 20, 14
N2_LIVE_MAX = 18  # n = 19 und 20 nur als eingefrorene Tabelle (siehe Kopf dieser Datei)
P2_WERTE = (0.1, 0.2, 0.3, 0.5, 0.7, 0.9)  # die Zellen der eingefrorenen Tabelle
DEFAULT_P2 = 0.5  # nicht 0,9: sonst wäre die Voreinstellung „Spiegelung herausgerechnet“ dieselbe Einstellung wie der Start und nicht von ihm zu unterscheiden
M_MIN, M_MAX, M_SCHRITT, DEFAULT_M = 10, 100, 10, 100
SEED2_MAX, DEFAULT_SEED2 = 99999, 1
MESS_REIHE_PRESETS = 100001  # Zufalls-Seed einer Instanz in den Voreinstellungen: mix_seed(100001, n, round(100 p), W, Zufalls-Seed, Nummer)
MIN_ZUSAMMENHAENGEND = 20  # darunter wird kein Anteil angegeben

# --- Zahlenpartition mit vielen Instanzen (Versuch 3) ----------------------------------------------------------------------------------------
N3_MIN, N3_MAX, DEFAULT_N3 = 8, 18, 14
DEFAULT_B3 = 10  # nicht 8: sonst wäre die Voreinstellung „kleine Zahlen“ dieselbe Einstellung wie der Start
M3_MIN, M3_MAX, M3_SCHRITT, DEFAULT_M3 = 10, 100, 10, 100

# --- Größe der Matrix (Versuch 4) ------------------------------------------------------------------------------------------------------------
N4_MIN, N4_MAX, DEFAULT_N4 = 3, 30, 6
K4_MIN, K4_MAX, DEFAULT_K4 = 2, 6, 3

# --- Reiter ----------------------------------------------------------------------------------------------------------------------------------
MOD_KNOTEN = 6
DEFAULT_MOD_GRUPPE = (0, 1, 2)
ROSENBERG_M = (0.5, 1, 2)
DEFAULT_ROSENBERG_M = 2

COLOR_JA = "#2F6B65"
COLOR_NEIN = "#C0504D"
COLOR_GRAU = "rgba(150,150,150,0.55)"
COLOR_LINIE = "#4c78a8"
W_FARBE = {1: "#4c78a8", 3: "#72b7b2", 10: "#f58518", 100: "#e45756"}

# --- Voreinstellungen ------------------------------------------------------------------------------------------------------------------------
# Jede Voreinstellung nennt ALLE Regler (fehlt einer, gilt sein Standardwert). Titel und Verdikt sind in tests/test_presets.py nachgerechnet; die Titel standen vor dem Lauf fest.
_STD = {
    "instanz": DEFAULT_INSTANZ, "falle": DEFAULT_FALLE, "n": DEFAULT_N, "p": DEFAULT_P, "W": DEFAULT_W, "b": DEFAULT_B, "seed": DEFAULT_SEED,
    "n2": DEFAULT_N2, "p2": DEFAULT_P2, "W2": DEFAULT_W, "m": DEFAULT_M, "spiegelung": True, "vergleich": False, "W2b": 100, "seed2": DEFAULT_SEED2, "seed2b": 2,
    "n3": DEFAULT_N3, "b3": DEFAULT_B3, "m3": DEFAULT_M3, "seed3": DEFAULT_SEED2, "n4": DEFAULT_N4, "p4": DEFAULT_P, "k4": DEFAULT_K4,
}


def _preset(**kw):
    return {**_STD, **kw}


PRESETS = {
    "Fünfeck: Max-Cut (Beispiel 1)": _preset(),
    "Fünfeck mit Gewichten: nur die Spiegelung (Beispiel 2)": _preset(instanz="fuenfeck_gewichtet"),
    "Vollständiger Graph K₆: entartet ohne Einzelknoten (Beispiel 3)": _preset(instanz="k6"),
    "Zahlenpartition 5, 4, 3, 2, 1 (Beispiel 4)": _preset(instanz="zahlen"),
    "Unabhängige Menge: Fünfeck mit Feld (Beispiel 5)": _preset(instanz="mis_fuenfeck"),
    "Falle: Abbildung x = (1 − s) / 2 beim Fünfeck": _preset(falle="abbildung"),
    "Falle: dieselbe Abbildung bei der unabhängigen Menge": _preset(instanz="mis_fuenfeck", falle="abbildung"),
    "Spiegelung nicht herausgerechnet": _preset(n2=14, p2=0.9, W2=1, m=100, spiegelung=False, seed2=1),
    "Spiegelung herausgerechnet: Anteil über der Hälfte": _preset(n2=14, p2=0.9, W2=1, m=100, spiegelung=True, seed2=1),
    "Gewichte 1 bis 100: selten": _preset(n2=14, p2=0.9, W2=100, m=100, spiegelung=True, vergleich=True, W2b=1, seed2=1, seed2b=1),
    "Zu wenige zusammenhängende Graphen": _preset(n2=12, p2=0.1, W2=1, m=100, spiegelung=True, seed2=1),
    "Gleiche Einstellung, zwei Zufalls-Seeds: kein Unterschied zu erkennen": _preset(
        n2=14, p2=0.5, W2=1, m=20, spiegelung=True, vergleich=True, W2b=1, seed2=1, seed2b=2),
    "Zahlenpartition, kleine Zahlen: in allen 100 Instanzen mehrere Zerlegungen": _preset(n3=14, b3=8, m3=100, seed3=1),
    "Zahlenpartition, große Zahlen: selten": _preset(n3=14, b3=17, m3=100, seed3=1),
    "Zahlenpartition mit b/n = 1,4: in 100 Instanzen kein Fall": _preset(n3=10, b3=14, m3=100, seed3=1),
    "Matrixgröße: 10 Knoten, 4 Farben": _preset(n4=10, p4=0.5, k4=4),
}
PRESET_HELP = {
    "Fünfeck: Max-Cut (Beispiel 1)": "Max-Cut auf dem Fünfeck, richtig umgerechnet: 10 Grundzustände, 5 Bahnen, in jedem genau 2 Nullgewinn-Knoten.",
    "Fünfeck mit Gewichten: nur die Spiegelung (Beispiel 2)": "Dasselbe Fünfeck mit Kantengewichten 1 bis 5: nur noch 2 Grundzustände, das Bild und sein Spiegelbild.",
    "Vollständiger Graph K₆: entartet ohne Einzelknoten (Beispiel 3)": "20 Grundzustände, 10 Bahnen, aber kein Knoten mit Flip-Gewinn null: die Entartung ist nicht lokal.",
    "Zahlenpartition 5, 4, 3, 2, 1 (Beispiel 4)": "Summe 15 (ungerade): bester Unterschied 1, 6 Grundzustände, 3 verschiedene Zerlegungen.",
    "Unabhängige Menge: Fünfeck mit Feld (Beispiel 5)": "Hier hat der Ising ein Feld h = 1/2 ungleich 0: die Spiegelung ist keine Symmetrie, 5 Grundzustände (die 5 größten unabhängigen Mengen).",
    "Falle: Abbildung x = (1 − s) / 2 beim Fünfeck": "Falsch gelesene Abbildung beim Max-Cut: die Energie ändert sich in keiner Belegung, der Fehler bleibt unbemerkt.",
    "Falle: dieselbe Abbildung bei der unabhängigen Menge": "Dieselbe falsche Abbildung beim Feld-Problem: die Energie ändert sich in allen Belegungen, und keine der gelesenen Mengen ist unabhängig.",
    "Spiegelung nicht herausgerechnet": "100 Graphen, n = 14, p = 0,9: Jeder hat mehr als einen Grundzustand. Das ist nur die Spiegelung und sagt nichts.",
    "Spiegelung herausgerechnet: Anteil über der Hälfte": "Dieselben Graphen, nur Entartung jenseits der Spiegelung gezählt: der Anteil liegt über der Hälfte.",
    "Gewichte 1 bis 100: selten": "Mit Kantengewichten 1 bis 100 statt 1 ist die Entartung jenseits der Spiegelung selten (4 von 100 gegen 70 von 100 bei Gewichten 1).",
    "Zu wenige zusammenhängende Graphen": "Bei n = 12 und p = 0,1 ist keiner der 100 Graphen zusammenhängend: für einen Anteil gibt es zu wenige Graphen, die App nennt keinen.",
    "Gleiche Einstellung, zwei Zufalls-Seeds: kein Unterschied zu erkennen": "20 Graphen, zwei Zufalls-Seeds: 14 und 10 von 20, der Unterschied ist nicht vom Zufall zu trennen.",
    "Zahlenpartition, kleine Zahlen: in allen 100 Instanzen mehrere Zerlegungen": "Bei 14 Zahlen aus 1 bis 256 haben alle 100 Instanzen mehrere beste Zerlegungen.",
    "Zahlenpartition, große Zahlen: selten": "Bei 14 Zahlen aus 1 bis 2^17 haben 2 von 100 Instanzen mehr als eine beste Zerlegung.",
    "Zahlenpartition mit b/n = 1,4: in 100 Instanzen kein Fall": "10 Zahlen aus 1 bis 2^14: in 100 Instanzen gibt es keinen Fall mit mehreren besten Zerlegungen.",
    "Matrixgröße: 10 Knoten, 4 Farben": "Zufallsgraph mit 10 Knoten: Max-Cut braucht 10 Variablen, die Färbung mit 4 Farben 40; die Zahlen stehen in der Tabelle, gezählt aus der aufgestellten Matrix.",
}
