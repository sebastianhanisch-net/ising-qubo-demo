"""Texte der App, die Zahlen aus der eingefrorenen Messdatei enthalten (Kernbotschaft, Befunde) und die festen Abschnitte; die README enthält dieselben Fassungen (tests/test_claims.py vergleicht sie).

Zähleinheit überall: Instanzen („k von m“); Bahnen > 1 heißt: mehr als ein Grundzustand, auch wenn alle Spiegelungen herausgerechnet sind."""

import isq_daten as D
from isq_evaluation import anteil, dez


def kennzahlen() -> dict:
    """Alle Zahlen der Kernbotschaft und der Befundtabelle, aus der eingefrorenen Datei."""
    mc = D.lade()["maxcut"]
    ns = (12, 14, 16, 18, 19, 20)

    def gepoolt(Wg, n):
        zs = [z for z in mc if z["W"] == Wg and z["n"] == n and z["p"] >= 0.2]
        return sum(z["entartet_zusammenhaengend"] for z in zs), sum(z["zusammenhaengend"] for z in zs)

    pools = {Wg: [gepoolt(Wg, n) for n in ns] for Wg in (1, 3, 10, 100)}
    anteile = {Wg: [a / b for a, b in pools[Wg]] for Wg in pools}
    zellen = {Wg: [z for z in mc if z["W"] == Wg and z["p"] >= 0.2 and z["zusammenhaengend"] >= 20] for Wg in pools}
    anz = {Wg: [z["entartet_zusammenhaengend"] / z["zusammenhaengend"] for z in zellen[Wg]] for Wg in pools}
    npp = D.lade()["npp"]
    klein = [z for z in npp if z["b"] / z["n"] <= 0.62]
    gross = [z for z in npp if z["b"] / z["n"] >= 1.35]
    return {
        "pools": pools, "anteile": anteile,
        "w1_lo": min(anteile[1]), "w1_hi": max(anteile[1]), "w1_nenner_lo": min(b for _, b in pools[1]), "w1_nenner_hi": max(b for _, b in pools[1]),
        "w100_lo": min(anteile[100]), "w100_hi": max(anteile[100]),
        "w1_se_max": max(anteil(a, b)[1] for a, b in pools[1]), "w100_se_max": max(anteil(a, b)[1] for a, b in pools[100]),
        "zellen": {Wg: len(zellen[Wg]) for Wg in zellen},
        "zellen_unter_005": {Wg: sum(1 for a in anz[Wg] if a < 0.05) for Wg in zellen},
        "zellen_unter_010": {Wg: sum(1 for a in anz[Wg] if a < 0.10) for Wg in zellen},
        "zelle_min": {Wg: min(anz[Wg]) for Wg in zellen}, "zelle_max": {Wg: max(anz[Wg]) for Wg in zellen},
        "npp_klein_min": min(z["bahnen_gt_1"] / z["N"] for z in klein), "npp_klein_zeilen": len(klein),
        "npp_gross": [(z["n"], z["b"], z["bahnen_gt_1"], z["N"]) for z in gross],
        "se_max": max(anteil(z["entartet_zusammenhaengend"], z["zusammenhaengend"])[1] for Wg in zellen for z in zellen[Wg]),
        "mc_min": min(z["zusammenhaengend"] for Wg in zellen for z in zellen[Wg]),
        "p01_zus": sum(z["zusammenhaengend"] for z in mc if z["p"] == 0.1 and z["W"] == 1), "p01_n": sum(z["N"] for z in mc if z["p"] == 0.1 and z["W"] == 1),
    }


def kernbotschaft() -> str:
    """Die Kernbotschaft mit allen Zahlen aus der Datei (App und README stehen wortgleich)."""
    k = kennzahlen()
    klein_n = sorted({z["n"] for z in D.lade()["npp"] if z["b"] / z["n"] <= 0.62})
    n_, b_, a_, m_ = max(k["npp_gross"], key=lambda e: e[2] / e[3])
    gross_n = sorted({e[0] for e in k["npp_gross"]})
    return (
        "**QUBO und Ising sind dieselbe Funktion in zwei Schreibweisen** (ein mathematischer Satz; in jeder gemessenen Max-Cut-Instanz für alle 2ⁿ Belegungen nachgerechnet, "
        "bei der Zahlenpartition für die ersten 3 Instanzen je Zelle mit n = 10 und 14). "
        "Gemessen wird, wie oft es mehrere gleich gute Lösungen gibt, die nicht bloß Spiegelbilder sind (alle Ja/Nein-Entscheidungen vertauscht; „Bahnen > 1“). "
        f"Bei Max-Cut mit lauter gleichen Kantengewichten ist das je n, gepoolt über p = 0,2; 0,3; 0,5; 0,7; 0,9, bei {dez(k['w1_lo'])} bis {dez(k['w1_hi'])} der zusammenhängenden Zufallsgraphen so "
        f"(n = 12, 14, 16, 18, 19 und 20, je {k['w1_nenner_lo']} bis {k['w1_nenner_hi']} Graphen, Standardfehler je Wert höchstens {dez(k['w1_se_max'])}; "
        f"in den einzelnen Zellen aus n und p liegt der Anteil zwischen {dez(k['zelle_min'][1])} und {dez(k['zelle_max'][1])}), "
        f"bei Gewichten 1 bis 100 nur bei etwa {dez(k['w100_lo'])} bis {dez(k['w100_hi'])} (Standardfehler höchstens {dez(k['w100_se_max'])}). "
        f"Bei der Zahlenpartition (n = {klein_n[0]} bis {klein_n[-1]}, b höchstens 20) haben fast alle Instanzen mehrere beste Zerlegungen, solange b/n höchstens etwa 0,6 beträgt "
        f"(mindestens {dez(k['npp_klein_min'])} je Zelle); ab b/n = 1,4 (gemessen nur für n = {' und '.join(str(x) for x in gross_n)}) sind es höchstens etwa {dez(a_ / m_)} je Zelle "
        f"({a_} von {m_} bei n = {n_}, b = {b_}; Standardfehler {dez(anteil(a_, m_)[1])})."
    )


EINLEITUNG = """
Viele Optimierungsaufgaben lassen sich als **Matrix** schreiben: als **QUBO** (englisch Quadratic Unconstrained Binary Optimization: Ja/Nein-Entscheidungen, Energie aus Produkten
von je zwei Entscheidungen) oder als **Ising-Modell** (Spins +1 und −1, Kopplungen und ein Feld). Beides ist dieselbe Funktion in zwei Schreibweisen; hier wird das für alle 2ⁿ
Belegungen nachgerechnet, samt den **Fallen** bei der Umrechnung. Gemessen wird, **wie oft der beste Zustand nicht eindeutig ist** (Entartung, englisch Degeneracy), abgesehen von bloßen Spiegelbildern.

Weiter unten: **🎯 Versuch 1** (vom Problem zur Matrix), die **❓ Kernfrage** (wie oft nicht eindeutig?), **🔬 Versuch 3** (Zahlenpartition), **🔬 Versuch 4** (wie groß wird die Matrix?),
zwei Reiter (Modularität, Rosenberg), **🚧 Wo die Annahmen enden** und die Expander **⚠️ Annahmen, Grenzen und bekannte Probleme** und **📐 Mathematische Formulierung**.
"""

SO_FUNKTIONIERT = r"""
1. **QUBO:** Eine Matrix $Q$ (obere Dreiecksmatrix; die Diagonale sind die linearen Terme) und Ja/Nein-Variablen $x_i \in \{0,1\}$. Gesucht ist die Belegung mit der **kleinsten** Energie:

$$E(x) = c + \sum_{i \le j} Q_{ij}\, x_i x_j$$

2. **Ising:** Spins $s_i \in \{-1,+1\}$, ein Feld $h_i$ je Spin und eine Kopplung $J_{ij}$ je Paar. Die Abbildung ist $x = (1+s)/2$ (also $x = 1$ genau dann, wenn $s = +1$):

$$E(s) = c + \sum_i h_i\, s_i + \sum_{i<j} J_{ij}\, s_i s_j$$

3. **Umrechnung:** $J_{ij} = Q_{ij}/4$ und $h_i = Q_{ii}/2 + \tfrac14 \sum_{j \ne i} Q_{ij}$. Zurück: $Q_{ij} = 4 J_{ij}$ und $Q_{ii} = 2h_i - 2 \sum_{j \ne i} J_{ij}$.
4. **Beispiel zum Nachrechnen (Fünfeck, Max-Cut):** Jede Kante gibt $Q_{ij} = +2$ und beiden Enden $-1$ auf der Diagonale (Grad 2, also $Q_{ii} = -2$). Der Ising hat $J = 1/2$ je Kante, **kein Feld** ($h = 0$) und $c = -5/2$.
   Der größte Schnitt hat Gewicht 4, die kleinste Energie ist also $-4$; es gibt 10 Grundzustände (5 Bahnen).
5. **Warum das hier eine Messung ist und nicht nur Umformung:** Dass beide Schreibweisen gleich sind, ist Standardwissen (zum Beispiel Lucas 2014). Hier wird gemessen, **wie viele gleich gute Lösungen** es gibt und wovon das abhängt.
"""

FEHLER_ERKLAERUNG = """
**Die drei Fallen** (wählbar in der Seitenleiste): (1) die Abbildung $x = (1-s)/2$ statt $(1+s)/2$ liest jede Lösung gespiegelt, (2) das falsche Vorzeichen sucht die größte statt der kleinsten Energie,
(3) werden die Kopplungen in beiden Richtungen $(i,j)$ und $(j,i)$ gezählt, ist $J$ doppelt so groß. Der Prüfer zählt, in wie vielen der $2^n$ Belegungen die Energie dann nicht stimmt, und wie viele der gelesenen Zustände echte Grundzustände sind.
"""

_GRENZEN_TABELLE = """
| Annahme | Was passiert, wenn sie verletzt ist | Wer setzt an |
|---|---|---|
| **Alle 2ⁿ Belegungen werden aufgezählt (n ≤ 20)** | Der Aufwand wächst mit 2ⁿ; für n = 30 wären es 1.073.741.824 Belegungen. Größere Instanzen sind hier nicht gemessen. | das Stück zum Vergleich von Annealing und exaktem Lösen |
| **Zahlen der Zahlenpartition bis 2²⁰ (b ≤ 20)** | Die float64-Rechnung weicht nach Messung (eine Instanz je Fall) mit 14 und 20 Zahlen erst ab etwa b = 24 ab, mit 7 Zahlen erst ab etwa b = 26; b ≤ 20 hält Abstand dazu, der Matrixprüfer verweigert b > 20. | – |
| **Zufallsgraphen G(n, p), Kantengewichte gleichverteilt 1 bis W** | Andere Graphfamilien (Gitter, reguläre Graphen) sind nicht gemessen; die Anteile gelten nur für diese Erzeuger. | – |
| **Nur Instanzen mit n zwischen 12 und 20 (Max-Cut)** | Für größere n sagt die Tabelle nichts; die Anteile streuen je Zelle (Standardfehler höchstens etwa @SE@, in der kleinsten Zelle sind @MC@ Graphen zusammenhängend). | – |
| **Strafgewicht A = 2 bei der unabhängigen Menge** | Bei A = 1 hat das Fünfeck einen unzulässigen Grundzustand (Beispiel 5 mit A = 1 im Test). | das Stück zum Strafgewicht |
| **Erfundene Instanzen** | Keine echten Daten, keine Beratung. | – |
"""

_ANNAHMEN_GRENZEN = """
**Annahmen.** Alle Instanzen sind erfunden und zufällig erzeugt (SplitMix64 mit festem Zufalls-Seed; nur Ganzzahlarithmetik und eine 53-Bit-Division, daher plattformunabhängig gedacht, nachgerechnet nur unter Windows). Energien sind ganzzahlig oder dyadisch (Vielfache von 1/4), die Gleichheit
wird mit `==` geprüft. Die Zähleinheit ist die Instanz („k von m“); Grundzustände zählen im Raum aller 2ⁿ Belegungen.

**Grenzen.** Max-Cut nur als Zufallsgraph G(n, p) mit n = 12 bis 20 und p = 0,1 bis 0,9; bei p = 0,1 sind nur @P01K@ von @P01N@ Graphen (Gewichte 1) zusammenhängend, dort wird kein Anteil angegeben. Die Zahlenpartition nur mit b ≤ 20 und
paarweise verschiedenen Zahlen. Die Deutung der Nullgewinn-Knoten (siehe Versuch 1) ist ein Satz für den Fall, dass es einen gibt, und eine Zählung, wie oft es ihn gibt; warum die Entartung bei dichten Graphen entsteht,
ist hier **nicht gemessen** (Vermutung: viele gleichwertige ausgeglichene Teilungen). Bei der Zahlenpartition sinkt der Anteil für n = 10, 14, 18 und 20 jeweils zwischen zwei Rasterpunkten im Bereich b/n = 0,78 bis 0,93 unter die Hälfte (Abstand dort 0,10 bis 0,14); ob sich diese Stelle mit n verschiebt, ist damit nicht belegt.
Laufzeiten gelten für diese Implementierung auf dem Rechner der Messung, nicht für andere.

**Bekannte Probleme und Unsicherheiten.** Die App ist nur an erfundenen Beispielen und mit AppTest geprüft, nicht mit echten Mausklicks im Browser.
"""



def _einsetzen(text: str) -> str:
    k = kennzahlen()
    return (text.replace("@SE@", dez(k["se_max"])).replace("@MC@", str(k["mc_min"])).replace("@P01K@", str(k["p01_zus"])).replace("@P01N@", str(k["p01_n"])))


def grenzen_tabelle() -> str:
    return _einsetzen(_GRENZEN_TABELLE)


def annahmen_grenzen() -> str:
    return _einsetzen(_ANNAHMEN_GRENZEN)


MATHE = r"""
**Lesehilfe.** Gegeben ist ein Problem (ein Graph, Zahlen, eine Matrix). Gesucht sind seine **Grundzustände**, die Belegungen mit der kleinsten Energie, und wie viele es gibt.

| Symbol | Bedeutung |
|---|---|
| $x_i \in \{0,1\}$, $s_i \in \{-1,+1\}$ | Ja/Nein-Entscheidung und Spin; $x = (1+s)/2$ |
| $Q_{ij}$, $c$ | Matrix und Konstante des QUBO (obere Dreiecksmatrix) |
| $h_i$, $J_{ij}$ | Feld und Kopplungen des Ising |
| $g$ | Zahl der Grundzustände im Raum aller $2^n$ Belegungen |
| $k$ | Zahl der Zusammenhangskomponenten (ein Knoten ohne Kante zählt als eine) |
| $w_{ij}$ | Gewicht der Kante $\{i,j\}$ (1 bis $W$) |
| $a_i$, $A$ | Zahlen der Zahlenpartition und ihre Summe |

**Umrechnung.**

$$J_{ij} = \tfrac14 Q_{ij}, \qquad h_i = \tfrac12 Q_{ii} + \tfrac14 \sum_{j \ne i} Q_{ij}, \qquad c' = c + \tfrac12 \sum_i Q_{ii} + \tfrac14 \sum_{i<j} Q_{ij}$$

**Max-Cut** (Minimierung von −Schnitt): jede Kante $\{i,j\}$ trägt $w_{ij}\,(x_i + x_j - 2 x_i x_j)$ zum Schnitt bei, also

$$Q_{ii} = -\sum_j w_{ij}, \qquad Q_{ij} = 2 w_{ij}, \qquad J_{ij} = \tfrac12 w_{ij}, \qquad h = 0, \qquad c' = -\tfrac12 \sum w_{ij}$$

**Zahlenpartition:** minimiere $\big(\sum_i a_i s_i\big)^2$; das gibt $h = 0$, $J_{ij} = 2 a_i a_j$ und $c' = \sum_i a_i^2$ (in $x$: $Q_{ii} = 4a_i^2 - 4A a_i$, $Q_{ij} = 8 a_i a_j$, $c = A^2$).

**Unabhängige Menge** (Strafgewicht $A$): $E(x) = -\sum_i x_i + A \sum_{\{i,j\}} x_i x_j$ gibt $h_i = -\tfrac12 + \tfrac14 A \deg_i$ und $J_{ij} = \tfrac14 A$: ein Feld $h \ne 0$.

**Bahnen.** Bei Max-Cut ändert das Spiegeln einer Zusammenhangskomponente die Energie nicht, also ist $g$ durch $2^k$ teilbar und

$$\text{Bahnen} = g / 2^{k}$$

**Satz (Nullgewinn-Knoten).** Hat ein Grundzustand einen Knoten mit mindestens einer Kante, dessen Flip den Schnitt nicht ändert, dann ist Bahnen $> 1$: der Flip ergibt einen weiteren Grundzustand, der keine Spiegelung ist.
Ohne die Bedingung „mindestens eine Kante“ ist der Satz falsch (Kante plus isolierter Knoten: $g = 4$, Bahnen 1).

**Literatur.** Lucas, *Ising formulations of many NP problems*, Frontiers in Physics 2 (2014), arXiv:1302.5843 (Lucas schreibt die Energie mit Minuszeichen vor $J$ und $h$, Gl. (3): beim Übernehmen die Vorzeichen umkehren); Boros und Gruber, arXiv:1404.6538 (Ersetzung eines Produkts nach Rosenberg 1975); Newman, arXiv:physics/0602124 (Modularität in Spin-Form); Mertens, arXiv:cond-mat/0310317: Für gleichverteilte Zahlen mit $b = \kappa n$ Bits und große $n$ gibt es typischerweise unterhalb von $\kappa_c = 1 - \frac{\log_2 n}{2n} - \frac{\log_2(\pi/6)}{2n}$ exponentiell viele perfekte Zerlegungen und darüber keine (Gl. (11)); hier wird dagegen „mehr als eine beste Zerlegung“ gemessen, eine andere Größe.
"""


# ----------------------------------------------------------------------------------------------------------------------------------- Befundtabellen (README)
def _kz(k: int, m: int) -> str:
    return f"{k}/{m} = {dez(k / m)}"


def tabelle_maxcut_n() -> str:
    """Anteil „Bahnen > 1“ unter den zusammenhängenden Graphen, gepoolt über p = 0,2 bis 0,9, je Gewichtsspanne W (Zeilen) und n (Spalten)."""
    mc = D.lade()["maxcut"]
    ns = (12, 14, 16, 18, 19, 20)
    zeilen = ["| Gewichte | " + " | ".join(f"n = {n}" for n in ns) + " |", "|---|" + "---|" * len(ns)]
    for Wg in (1, 3, 10, 100):
        zs = []
        for n in ns:
            z = [c for c in mc if c["W"] == Wg and c["n"] == n and c["p"] >= 0.2]
            zs.append(_kz(*D.gepoolt(z)))
        zeilen.append(f"| 1 bis {Wg} | " + " | ".join(zs) + " |")
    return "\n".join(zeilen)


def tabelle_maxcut_p() -> str:
    """Dasselbe über p (Zeilen: p, Spalten: W), gepoolt über alle n; Zellen mit weniger als 20 zusammenhängenden Graphen entfallen (gepoolt wird aber über alle Zellen)."""
    mc = D.lade()["maxcut"]
    ps = (0.1, 0.2, 0.3, 0.5, 0.7, 0.9)
    zeilen = ["| p | " + " | ".join(f"Gewichte 1 bis {Wg}" for Wg in (1, 3, 10, 100)) + " |", "|---|---|---|---|---|"]
    for p in ps:
        zs = []
        for Wg in (1, 3, 10, 100):
            k, m = D.gepoolt([c for c in mc if c["W"] == Wg and c["p"] == p])
            zs.append(_kz(k, m) if m >= 20 else f"{k}/{m} (zu wenige)")
        zeilen.append(f"| {dez(p, 1)} | " + " | ".join(zs) + " |")
    return "\n".join(zeilen)


def tabelle_nullgewinn() -> str:
    """Gewichte 1: von den Graphen mit Bahnen > 1 (alle Graphen, nicht nur zusammenhängende) die, in deren Grundzuständen ein Nullgewinn-Knoten vorkommt, je p (gepoolt über n)."""
    mc = D.lade()["maxcut"]
    zeilen = ["| p | Graphen mit Bahnen > 1 | davon mit Nullgewinn-Knoten |", "|---|---|---|"]
    for p in (0.1, 0.2, 0.3, 0.5, 0.7, 0.9):
        zs = [c for c in mc if c["W"] == 1 and c["p"] == p]
        e = sum(c["entartet"] for c in zs)
        ng = sum(c["nullgewinn_unter_entarteten"] for c in zs)
        zeilen.append(f"| {dez(p, 1)} | {e} | {_kz(ng, e)} |")
    return "\n".join(zeilen)


def tabelle_npp() -> str:
    """Anteil mit mehr als einer Zerlegung je (n, b) der eingefrorenen Tabelle, nach b/n geordnet."""
    zeilen = ["| n | b | b/n | Instanzen | mehr als eine Zerlegung |", "|---|---|---|---|---|"]
    for z in sorted(D.npp_zellen(), key=lambda c: (c["n"], c["b"])):
        zeilen.append(f"| {z['n']} | {z['b']} | {dez(z['b'] / z['n'])} | {z['N']} | {_kz(z['bahnen_gt_1'], z['N'])} |")
    return "\n".join(zeilen)
