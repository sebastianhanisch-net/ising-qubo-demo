"""Entartung der Grundzustände: Bahnen, Nullgewinn-Knoten (Grad >= 1), Auswertung je Instanz.

Zähleinheit: Instanzen. g = Zahl der Grundzustände im x-Raum aller 2^n Belegungen. Bahnen = g / 2^c bei Max-Cut (c = Zusammenhangskomponenten
einschließlich einzelner Knoten; jede darf für sich gespiegelt werden), g / 2 bei der Zahlenpartition, g / 2^f beim Zufalls-QUBO (f = freie
Variablen). „Entartet jenseits der Spiegelung“ heißt Bahnen > 1."""

import numpy as np

import isq_model as M
import isq_wahrheit as W


def komponenten(n: int, kanten) -> int:
    """Zahl der Zusammenhangskomponenten (ein Knoten ohne Kante ist eine Komponente)."""
    eltern = list(range(n))

    def finde(a):
        while eltern[a] != a:
            eltern[a] = eltern[eltern[a]]
            a = eltern[a]
        return a

    for e in kanten:
        ri, rj = finde(e[0]), finde(e[1])
        if ri != rj:
            eltern[ri] = rj
    return len({finde(i) for i in range(n)})


def nullgewinn_maske(n: int, kanten, gs_bits: np.ndarray) -> np.ndarray:
    """Für Grundzustände (Zeilen aus 0/1): Maske (Zeile, Knoten) der Nullgewinn-Knoten = Knoten mit MINDESTENS EINER Kante, dessen Flip den Schnitt nicht
    ändert (Gewicht zur eigenen Seite gleich Gewicht zur anderen). Ohne die Gradbedingung wäre der Satz „Nullgewinn-Knoten => Bahnen > 1“ falsch."""
    Wm = np.zeros((n, n))
    grad = np.zeros(n)
    for i, j, w in kanten:
        Wm[i, j] += w
        Wm[j, i] += w
        grad[i] += 1
        grad[j] += 1
    S = 2.0 * gs_bits - 1.0
    gewinn = S * (S @ Wm)  # Flip von v ändert den Schnitt um (Gewicht zur eigenen Seite) - (Gewicht zur anderen) = sum_j w_vj s_v s_j
    return (gewinn == 0) & (grad[None, :] > 0)


def maxcut_auswerten(n: int, kanten, definition_pruefen: bool = False) -> dict:
    """Eine Max-Cut-Instanz: QUBO, Ising (umgerechnet und direkt), alle 2^n Energien; Grundzustände, Bahnen, Nullgewinn-Knoten.
    `definition_pruefen`: zusätzlich E == -Schnitt (aus der Kantenliste) in allen 2^n Belegungen."""
    Q = M.maxcut_qubo(n, kanten)
    E = M.energien_qubo(Q)
    h, J, c = M.qubo_zu_ising(Q)
    hd, Jd, cd = M.maxcut_ising_direkt(n, kanten)
    emin, gi = M.grundzustaende(E)
    g = len(gi)
    comp = komponenten(n, kanten)
    bits = M.zustaende_bits(gi, n)
    res = {
        "n": n, "kanten": len(kanten), "g": g, "emin": float(emin), "komponenten": comp,
        "teilbar": g % (2 ** comp) == 0, "bahnen": g // (2 ** comp),
        "abw_umgerechnet": M.abweichungen(E, M.energien_ising(h, J, c)),
        "abw_direkt": M.abweichungen(E, M.energien_ising(hd, Jd, cd)),
        "feld_null": bool(np.all(h == 0)),
        "nullgewinn": bool(nullgewinn_maske(n, kanten, bits).any()),
        "grundzustaende": gi,
        "Q": Q, "h": h, "J": J, "c": c,
    }
    res["abw_definition"] = M.abweichungen(E, -W.schnitt_aller(n, kanten).astype(np.float64)) if definition_pruefen else None
    return res


def npp_auswerten(a, matrix_pruefen: bool = False) -> dict:
    """Eine Zahlenpartition: Grundzustände = Belegungen mit kleinstem |d| (Wahrheit aus den Teilsummen, ohne Matrix); Bahnen = g / 2.
    `matrix_pruefen` (nur b <= 20): E_QUBO == d^2 und Ising == QUBO in allen 2^n Belegungen."""
    ad = W.npp_betrag_aller(a)
    kleinst = int(ad.min())
    g = int((ad == kleinst).sum())
    res = {"n": len(a), "g": g, "kleinster_unterschied": kleinst, "bahnen": g // 2, "gerade": g % 2 == 0, "summe": int(sum(a)),
           "perfekt": kleinst == int(sum(a)) % 2}
    if matrix_pruefen:
        Q, c = M.npp_qubo(a)
        E = M.energien_qubo(Q, c)
        h, J, cc = M.qubo_zu_ising(Q, c)
        res["abw_definition"] = M.abweichungen(E, (ad * ad).astype(np.float64))
        res["abw_umgerechnet"] = M.abweichungen(E, M.energien_ising(h, J, cc))
        res["abw_direkt"] = M.abweichungen(E, M.energien_ising(*M.npp_ising_direkt(a)))
    return res


def mis_auswerten(n: int, kanten, A: float = 2.0) -> dict:
    """Unabhängige Menge ungewichtet: Grundzustände des QUBO gegen die Menge der maximalen unabhängigen Mengen aus Nachbarschaftsmasken."""
    Q = M.mis_qubo(n, kanten, A)
    E = M.energien_qubo(Q)
    h, J, c = M.qubo_zu_ising(Q)
    groesse, alpha = W.mis_groessen(n, kanten)
    emin, gi = M.grundzustaende(E)
    return {
        "n": n, "g": len(gi), "emin": float(emin), "alpha": alpha,
        "gleich_wahrheit": bool(emin == -alpha and np.array_equal(gi, np.flatnonzero(groesse == alpha))),
        "abw_umgerechnet": M.abweichungen(E, M.energien_ising(h, J, c)),
        "abw_direkt": M.abweichungen(E, M.energien_ising(*M.mis_ising_direkt(n, kanten, A))),
        "feld_null": bool(np.all(h == 0)),
    }


def qubo_auswerten(Q) -> dict:
    """Zufalls-QUBO: Grundzustände; freie Variablen verdoppeln g, bereinigt wird um 2^f."""
    E = M.energien_qubo(Q)
    h, J, c = M.qubo_zu_ising(Q)
    emin, gi = M.grundzustaende(E)
    f = M.freie_variablen(Q)
    g = len(gi)
    return {"n": len(Q), "g": g, "emin": float(emin), "f": f, "teilbar": g % (2 ** f) == 0, "bereinigt": g // (2 ** f),
            "abw_umgerechnet": M.abweichungen(E, M.energien_ising(h, J, c))}
