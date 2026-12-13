"""Auswertung: Instanzen bauen und prüfen (Versuch 1), Stapel aus vielen Instanzen (Versuche 2 und 3) und alle Verdikte als reine Funktionen `verdict_*(...) -> (Art, Text)`.

Zähleinheit überall: Instanzen („k von m“) beziehungsweise Belegungen („k von 2^n“); Grundzustände im x-Raum aller 2^n Belegungen. Anteile mit zwei Standardfehlern
(Agresti-Coull); Unterschiede zweier Einstellungen nur bei |z| >= 2 als Unterschied benannt (Rauschregel)."""

import math
from dataclasses import dataclass

import numpy as np

import isq_constants as C
import isq_daten as D
import isq_entartung as ENT
import isq_groesse as G
import isq_model as M
import isq_wahrheit as W

FUENFECK = [(i, (i + 1) % 5, 1) for i in range(5)]
FUENFECK_GEWICHTET = [(0, 1, 1), (1, 2, 2), (2, 3, 3), (3, 4, 4), (4, 0, 5)]
K6 = [(i, j, 1) for i in range(6) for j in range(i + 1, 6)]
ZAHLEN_BEISPIEL = (5, 4, 3, 2, 1)
ART = {"fuenfeck": "maxcut", "fuenfeck_gewichtet": "maxcut", "k6": "maxcut", "zahlen": "npp", "mis_fuenfeck": "mis",
       "maxcut": "maxcut", "npp": "npp", "mis": "mis", "qubo": "qubo"}
ART_CODE = {"maxcut": 1, "npp": 2, "mis": 3, "qubo": 4}
MIS_A = 2.0  # Strafgewicht der unabhängigen Menge in diesem Stück: A = 2 (das Stück zum Strafgewicht untersucht die Wahl)


def dez(x: float, stellen: int = 2) -> str:
    """Zahl mit Dezimalkomma."""
    return f"{x:.{stellen}f}".replace(".", ",")


def pdez(p: float) -> str:
    return f"{p:g}".replace(".", ",")


# ----------------------------------------------------------------------------------------------------------------- Verdikte (reine Funktionen)
def anteil(k: int, m: int) -> tuple:
    """Agresti-Coull: (Anteil k/m, Standardfehler); endlich und positiv auch bei k = 0 und k = m."""
    qa = (k + 2.0) / (m + 4.0)
    return k / m, math.sqrt(qa * (1.0 - qa) / (m + 4.0))


def verdict_bahnen(n, p, Wg, m, mc, k, spiegelung_heraus, g2=None):
    """Versuch 2: wie oft gibt es mehr als einen Grundzustand? m Graphen, mc davon zusammenhängend, k davon mit Bahnen > 1; g2 = Zahl der Graphen mit mindestens 2 Grundzuständen (Standard m)."""
    zelle = f"n = {n}, p = {pdez(p)}, Gewichte 1 bis {Wg}"
    if not spiegelung_heraus:
        return "warning", f"Mehr als ein Grundzustand: {m if g2 is None else g2} von {m} Graphen ({zelle}). Das ist die Spiegelung (alle Entscheidungen vertauscht); die Aussage sagt nichts."
    if mc < C.MIN_ZUSAMMENHAENGEND:
        return "warning", f"Nur {mc} von {m} Graphen sind zusammenhängend ({zelle}): zu wenige für einen Anteil (mindestens {C.MIN_ZUSAMMENHAENGEND})."
    q, se = anteil(k, mc)
    if k == 0:
        return "info", f"Bahnen > 1 in 0 von {mc} zusammenhängenden Graphen ({zelle}): kein Fall gefunden; höchstens etwa {dez(3.0 / mc, 3)} (Dreierregel, 95 %)."
    if k == mc:
        return "info", f"Bahnen > 1 in allen {mc} zusammenhängenden Graphen ({zelle}); mindestens etwa {dez(1 - 3.0 / mc, 3)} (Dreierregel, 95 %)."
    return "info", f"Bahnen > 1 in {k} von {mc} zusammenhängenden Graphen ({zelle}): Anteil {dez(q)} ± {dez(2 * se)} (zwei Standardfehler)."


def verdict_vergleich(k1, m1, k2, m2, name1, name2):
    """Zwei Einstellungen (k von m): Unterschied nur bei |z| >= 2, sonst „nicht vom Zufall zu trennen“, auch bei gleichen Zählern."""
    if min(m1, m2) < C.MIN_ZUSAMMENHAENGEND:
        return "warning", f"Vergleich {name1} gegen {name2}: zu wenige Instanzen (mindestens {C.MIN_ZUSAMMENHAENGEND} je Seite)."
    q1, s1 = anteil(k1, m1)
    q2, s2 = anteil(k2, m2)
    z = (q1 - q2) / math.sqrt(s1 * s1 + s2 * s2)
    if abs(z) < 2.0:
        gleich = " (gleiche Zähler)" if (k1, m1) == (k2, m2) else ""
        return "info", f"{name1}: {k1} von {m1}; {name2}: {k2} von {m2}{gleich}: Unterschied nicht vom Zufall zu trennen (|z| = {dez(abs(z), 1)} < 2)."
    wer = name1 if z > 0 else name2
    return "success", f"{name1}: {k1} von {m1}; {name2}: {k2} von {m2}: {wer} ist größer (|z| = {dez(abs(z), 1)} ≥ 2)."


def verdict_zerlegungen(n, b, m, k, median):
    """Versuch 3: Zahlenpartition, m Instanzen, k mit mehr als einer besten Zerlegung."""
    kappa = b / n
    zelle = f"n = {n}, b = {b}, b/n = {dez(kappa)}"
    q, se = anteil(k, m)
    if k == 0:
        return "info", f"Mehr als eine Zerlegung in 0 von {m} Instanzen ({zelle}): kein Fall gefunden; höchstens etwa {dez(3.0 / m, 3)} (Dreierregel, 95 %)."
    if k == m:
        return "info", f"Mehr als eine Zerlegung in allen {m} Instanzen ({zelle}); Median {median} {'Zerlegung' if median == 1 else 'Zerlegungen'}."
    return "info", f"Mehr als eine Zerlegung in {k} von {m} Instanzen ({zelle}): Anteil {dez(q)} ± {dez(2 * se)}; Median {median} {'Zerlegung' if median == 1 else 'Zerlegungen'}."


def verdict_instanz(res: "Befund"):
    """Versuch 1: was sagt der Prüfer zu dieser Instanz und (falls gewählt) zu dem eingebauten Fehler?"""
    zustaende = 1 << res.n
    if res.falle != "richtig":
        k, g_f = res.abw_falle, res.g_falsch
        text = (f"Mit diesem Fehler stimmt die Energie in {k} von {zustaende} Belegungen nicht. Von den {g_f} Zuständen, die der falsche Weg als Lösung liest, "
                f"sind {res.gelesen_echt} echte Grundzustände.")
        if res.gelesen_unabhaengig is not None:
            text += f" Unabhängige Mengen sind davon {res.gelesen_unabhaengig} von {g_f}."
        if k == 0:
            if res.falle == "abbildung":
                return "warning", text + " Der Fehler bleibt unbemerkt: dieser Ising hat kein Feld (h = 0), seine Energie ändert sich beim Vertauschen aller Spins nicht."
            return "warning", text + " Der Fehler bleibt unbemerkt: bei dieser Instanz ändert er keine Energie."
        return "error", text
    if res.abw_umgerechnet or (res.abw_direkt or 0) or (res.abw_definition or 0) or not res.pruefung_ok:
        return "error", (f"Der Prüfer schlägt an: abweichende Belegungen umgerechnet {res.abw_umgerechnet}, direkt {res.abw_direkt}, Definition {res.abw_definition}. "
                         "Das darf nicht vorkommen.")
    vergleich = "QUBO = Ising (umgerechnet)"
    if res.abw_direkt is not None:
        vergleich += " = Ising (direkt aufgestellt)"
    if res.definition_text:
        vergleich += f" = {res.definition_text}"
    teil1 = f"Energie in {zustaende} von {zustaende} Belegungen gleich ({vergleich}"
    teil1 += f"; Definition geprüft an {res.definition_geprueft} von {zustaende} Belegungen)." if res.definition_geprueft and res.definition_geprueft < zustaende else ")."
    teil2 = f" {res.g} {'Grundzustand' if res.g == 1 else 'Grundzustände'}"
    if res.art == "maxcut":
        teil2 += f", {res.komponenten} Komponente{'' if res.komponenten == 1 else 'n'} (je eine Spiegelung), also {res.bahnen} Bahn{'' if res.bahnen == 1 else 'en'}."
        if res.nullgewinn_lo is not None:
            teil2 += (" Nullgewinn-Knoten (Knoten mit mindestens einer Kante, dessen Flip den Schnitt nicht ändert): "
                      + ("in jedem Grundzustand genau " + str(res.nullgewinn_lo) if res.nullgewinn_lo == res.nullgewinn_hi else
                         f"je Grundzustand {res.nullgewinn_lo} bis {res.nullgewinn_hi}") + ".")
    elif res.art == "npp":
        teil2 += f", also {res.bahnen} verschiedene Zerlegung{'' if res.bahnen == 1 else 'en'} (Spiegelung herausgerechnet); kleinster Unterschied {res.kleinster_unterschied}."
    elif res.art == "mis":
        teil2 += f" = die {res.g} größten unabhängigen Mengen (Größe {res.alpha}); das Ising hat ein Feld, es gibt keine Spiegelung."
    else:
        teil2 += f"; {res.freie} freie Variable{'' if res.freie == 1 else 'n'}, bereinigt {res.bahnen}."
    return "success", teil1 + teil2


def verdict_groesse(zeilen):
    """Versuch 4: gezählte gegen Formelwerte; jede Abweichung ist ein Fehler."""
    for name, v, kp, vf, kf in zeilen:
        if (v, kp) != (vf, kf):
            return "error", f"{name}: gezählt {v} Variablen und {kp} Kopplungen, die Formel sagt {vf} und {kf}."
    nenn = "; ".join(f"{name}: {v} Variablen, {kp} Kopplungen" for name, v, kp, _, _ in zeilen)
    return "success", f"Gezählt aus der aufgestellten Matrix, gleich der Formel ({nenn})."


# ----------------------------------------------------------------------------------------------------------------- Versuch 1: eine Instanz
@dataclass(frozen=True)
class Befund:
    art: str
    n: int
    Q: np.ndarray
    c: float
    h: np.ndarray
    J: np.ndarray
    cc: float
    kanten: tuple | None
    zahlen: tuple | None
    beschreibung: str
    falle: str
    emin: float
    g: int
    bahnen: int
    komponenten: int
    freie: int
    alpha: int | None
    kleinster_unterschied: int | None
    abw_umgerechnet: int
    abw_direkt: int | None
    abw_definition: int | None
    definition_geprueft: int | None
    definition_text: str
    pruefung_ok: bool
    nullgewinn_lo: int | None
    nullgewinn_hi: int | None
    abw_falle: int
    g_falsch: int
    gelesen_echt: int
    gelesen_unabhaengig: int | None
    grundzustaende: tuple  # erste Zustände als 0/1-Folgen


class InstanzFehler(ValueError):
    """Die Einstellung ergibt keine Instanz (z. B. zu wenige verschiedene Zahlen für das gewählte b)."""


def baue_instanz(instanz: str, n: int, p: float, Wg: int, b: int, seed: int):
    """(art, n, kanten oder None, zahlen oder None, Q, c, ising_direkt oder None, Beschreibung)."""
    art = ART[instanz]
    if instanz == "fuenfeck":
        return art, 5, FUENFECK, None, M.maxcut_qubo(5, FUENFECK), 0.0, M.maxcut_ising_direkt(5, FUENFECK), "Fünfeck, alle Kanten Gewicht 1"
    if instanz == "fuenfeck_gewichtet":
        return art, 5, FUENFECK_GEWICHTET, None, M.maxcut_qubo(5, FUENFECK_GEWICHTET), 0.0, M.maxcut_ising_direkt(5, FUENFECK_GEWICHTET), "Fünfeck, Gewichte 1 bis 5"
    if instanz == "k6":
        return art, 6, K6, None, M.maxcut_qubo(6, K6), 0.0, M.maxcut_ising_direkt(6, K6), "vollständiger Graph K₆"
    if instanz == "zahlen":
        a = list(ZAHLEN_BEISPIEL)
        Q, c = M.npp_qubo(a)
        return art, 5, None, tuple(a), Q, c, M.npp_ising_direkt(a), "Zahlen 5, 4, 3, 2, 1"
    if instanz == "mis_fuenfeck":
        return art, 5, FUENFECK, None, M.mis_qubo(5, FUENFECK, MIS_A), 0.0, M.mis_ising_direkt(5, FUENFECK, MIS_A), "Fünfeck, A = 2"
    rng = M.instanz_rng(seed, ART_CODE[art], n, round(p * 100), Wg, b)
    if art == "maxcut":
        kanten = M.gnp_kanten(rng, n, p, Wg)
        return art, n, kanten, None, M.maxcut_qubo(n, kanten), 0.0, M.maxcut_ising_direkt(n, kanten), f"Zufallsgraph G({n}; {pdez(p)}), Gewichte 1 bis {Wg}, {len(kanten)} Kanten"
    if art == "mis":
        kanten = M.gnp_kanten(rng, n, p, 1)
        return art, n, kanten, None, M.mis_qubo(n, kanten, MIS_A), 0.0, M.mis_ising_direkt(n, kanten, MIS_A), f"Zufallsgraph G({n}; {pdez(p)}), {len(kanten)} Kanten, A = 2"
    if art == "npp":
        if (1 << b) < n:
            raise InstanzFehler(f"Aus den Zahlen 1 bis 2^{b} = {1 << b} lassen sich keine {n} verschiedenen ziehen: b mindestens {M.b_minimum(n)} wählen oder n verkleinern.")
        a = M.zahlen_verschieden(rng, n, b)
        Q, c = M.npp_qubo(a)
        return art, n, None, tuple(a), Q, c, M.npp_ising_direkt(a), f"{n} verschiedene Zahlen aus 1 bis 2^{b} (b/n = {dez(b / n)})"
    Q = M.zufalls_qubo(rng, n, p, Wg)
    return art, n, None, None, Q, 0.0, None, f"Zufalls-QUBO, Dichte {pdez(p)}, Beträge 1 bis {Wg}"


def _falle(falle, E, Ei, Q, c, n, art, kanten):
    """(abweichend, g_falsch, gelesen_echt, gelesen_unabhaengig) für den gewählten Fehler; `Ei` = Ising-Energien (richtige Abbildung), `E` = QUBO-Energien."""
    alle = np.arange(1 << n)
    _, gs_wahr = M.grundzustaende(E)
    wahr = set(gs_wahr.tolist())
    if falle == "abbildung":
        # der Ising wird richtig gelöst, aber die Lösung mit x = (1 - s) / 2 gelesen: die Energie des gelesenen x ist die des gespiegelten Spins
        Ef = Ei[alle ^ ((1 << n) - 1)]
        abw = M.abweichungen(E, Ef)
        _, gelesen = M.grundzustaende(Ei)
        gelesen = (gelesen ^ ((1 << n) - 1))
    elif falle == "vorzeichen":
        Ef = -E
        abw = M.abweichungen(E, Ef)
        _, gelesen = M.grundzustaende(Ef)
    else:  # doppelt
        h, J, cc = M.qubo_zu_ising(Q, c)
        Ef = M.energien_ising(h, 2.0 * J, cc)
        abw = M.abweichungen(E, Ef)
        _, gelesen = M.grundzustaende(Ef)
    echt = sum(1 for k in gelesen.tolist() if k in wahr)
    unabh = None
    if art == "mis":
        bits = M.zustaende_bits(gelesen, n)
        unabh = sum(1 for x in bits if W.ist_unabhaengig(kanten, x))
    return abw, len(gelesen), echt, unabh


def analysiere(instanz: str, n: int, p: float, Wg: int, b: int, seed: int, falle: str = "richtig") -> Befund:
    """Eine Instanz bauen und mit dem Prüfer durchrechnen. Wirft `InstanzFehler`, wenn die Einstellung keine Instanz ergibt."""
    art, n, kanten, zahlen, Q, c, direkt, beschr = baue_instanz(instanz, n, p, Wg, b, seed)
    E = M.energien_qubo(Q, c)
    h, J, cc = M.qubo_zu_ising(Q, c)
    Ei = M.energien_ising(h, J, cc)
    abw_um = M.abweichungen(E, Ei)
    abw_di = M.abweichungen(E, M.energien_ising(*direkt)) if direkt is not None else None
    emin, gi = M.grundzustaende(E)
    g = len(gi)
    abw_def = geprueft = None
    def_text = ""
    ok = True
    komp = 1
    freie = M.freie_variablen(Q) if art == "qubo" else 0
    bahnen = g
    alpha = kleinst = None
    lo = hi = None
    if art == "maxcut":
        komp = ENT.komponenten(n, kanten)
        ok = g % (2 ** komp) == 0
        bahnen = g // (2 ** komp)
        if n <= C.PRUEF_N_VOLL:
            abw_def, geprueft = M.abweichungen(E, -W.schnitt_aller(n, kanten).astype(np.float64)), 1 << n
        else:
            nummern = W.zufalls_nummern(M.instanz_rng(seed, 99, n), n, C.PRUEF_STICHPROBE)
            abw_def, geprueft = int(np.count_nonzero(E[nummern] != -W.schnitt_nummern(nummern, kanten).astype(np.float64))), C.PRUEF_STICHPROBE
        def_text = "−Schnitt aus der Kantenliste"
        maske = ENT.nullgewinn_maske(n, kanten, M.zustaende_bits(gi, n))
        if maske.any():
            zaehl = maske.sum(axis=1)
            lo, hi = int(zaehl.min()), int(zaehl.max())
    elif art == "npp":
        ad = W.npp_betrag_aller(list(zahlen))
        kleinst = int(ad.min())
        abw_def, geprueft = M.abweichungen(E, (ad * ad).astype(np.float64)), 1 << n
        def_text = "(Summe a_i s_i)² aus den Teilsummen"
        ok = g % 2 == 0
        bahnen = g // 2
    elif art == "mis":
        groesse, alpha = W.mis_groessen(n, kanten)
        ok = bool(emin == -alpha and np.array_equal(gi, np.flatnonzero(groesse == alpha)))
        def_text = ""
    else:
        ok = g % (2 ** freie) == 0
        bahnen = g // (2 ** freie)
    abw_f = g_f = echt = unabh = 0
    if falle != "richtig":
        abw_f, g_f, echt, unabh = _falle(falle, E, Ei, Q, c, n, art, kanten)
    gz = tuple(tuple(int(v) for v in x) for x in M.zustaende_bits(gi[: C.GRUNDZUSTAENDE_ZEIGEN], n))
    return Befund(art, n, Q, c, h, J, cc, tuple(kanten) if kanten is not None else None, zahlen, beschr, falle, float(emin), g, bahnen, komp, freie, alpha, kleinst, abw_um,
                  abw_di, abw_def, geprueft, def_text, ok, lo, hi, abw_f, g_f, echt, unabh, gz)


# ----------------------------------------------------------------------------------------------------------------- Versuche 2 und 3: Stapel
def maxcut_stapel(n: int, p: float, Wg: int, m: int, seed: int) -> dict:
    """m Max-Cut-Graphen G(n, p) mit Gewichten 1..W (Zufalls-Seed einer Instanz mix_seed(100001, n, round(100 p), W, Zufalls-Seed, t)): Zählungen für Verdikte."""
    g2 = mc = k = 0
    for t in range(m):
        kanten = M.gnp_kanten(M.instanz_rng(C.MESS_REIHE_PRESETS, n, round(p * 100), Wg, seed, t), n, p, Wg)
        r = ENT.maxcut_auswerten(n, kanten)
        if r["abw_umgerechnet"] or r["abw_direkt"] or not r["teilbar"]:
            raise AssertionError("Prüfer schlägt an (QUBO != Ising oder g nicht durch 2^c teilbar)")
        g2 += int(r["g"] >= 2)
        if r["komponenten"] == 1:
            mc += 1
            k += int(r["bahnen"] > 1)
    return {"m": m, "g_mind_2": g2, "zusammenhaengend": mc, "bahnen_gt_1": k}


def npp_stapel(n: int, b: int, m: int, seed: int) -> dict:
    """m Zahlenpartitionen mit n verschiedenen Zahlen aus 1..2^b (Zufalls-Seed einer Instanz mix_seed(100001, n, b, 7, Zufalls-Seed, t)); Matrixprüfer nur für b <= 20."""
    k = 0
    bahnen = []
    for t in range(m):
        a = M.zahlen_verschieden(M.instanz_rng(C.MESS_REIHE_PRESETS, n, b, 7, seed, t), n, b)
        r = ENT.npp_auswerten(a, matrix_pruefen=(t < 2))
        if not r["gerade"] or r.get("abw_definition", 0) or r.get("abw_umgerechnet", 0):
            raise AssertionError("Prüfer schlägt an (g ungerade oder Matrix != Definition)")
        bahnen.append(r["bahnen"])
        k += int(r["bahnen"] > 1)
    return {"m": m, "bahnen_gt_1": k, "median": int(np.median(bahnen))}


def maxcut_stapel_oder_tabelle(n: int, p: float, Wg: int, m: int, seed: int) -> dict:
    """Live bis n = 18, darüber (n = 19, 20) die eingefrorene Zelle (Messreihe der Datei); `live` sagt, was gezeigt wird. Die Zelle fehlt nur außerhalb der Tabelle."""
    if n <= C.N2_LIVE_MAX:
        res = maxcut_stapel(n, p, Wg, m, seed)
        res["live"] = True
        return res
    z = D.maxcut_zelle(n, p, Wg)
    if z is None:
        raise InstanzFehler(f"Für n = {n}, p = {pdez(p)}, W = {Wg} liegt keine eingefrorene Zelle vor.")
    return {"m": z["N"], "g_mind_2": z["g_mind_2"], "zusammenhaengend": z["zusammenhaengend"], "bahnen_gt_1": z["entartet_zusammenhaengend"], "live": False}


# ----------------------------------------------------------------------------------------------------------------- Versuch 4: Größe
def groesse_tabelle(n: int, p: float, k: int, seed: int = C.DEFAULT_SEED):
    """Variablen und Kopplungen für Max-Cut, Zahlenpartition (Zahlen 1..n) und Färbung auf demselben Zufallsgraphen."""
    kanten = M.gnp_kanten(M.instanz_rng(seed, 5, n, round(p * 100)), n, p, 1)
    return kanten, G.groessen_zeile(n, kanten, k)
