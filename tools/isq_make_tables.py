"""Erzeugt die eingefrorenen Messtabellen `isq_eingefroren.json` (Entartung der Grundzustände) neu; mit `--check` rechnet es die kleinen Zellen neu und vergleicht.

Aufruf (aus dem Demo-Ordner; Python des Test-venv, jeder Aufruf mit `< /dev/null`):
  python tools/isq_make_tables.py                  # alles rechnen (einige Minuten), schreibt isq_eingefroren.json und gibt GESAMT aus
  python tools/isq_make_tables.py --check          # nur die Zellen mit n <= 14 (und n <= 10 bei der Zahlenpartition) neu rechnen und mit der Datei vergleichen
  python tools/isq_make_tables.py --reihe 701      # dieselbe Messung mit der Messreihe der Pläne (Vergleich mit den Vormessungen, schreibt nichts)

ENTSCHEIDUNGSREGELN VOR DEM LAUF (Messreihe 100701, Mess-Seeds ab 100000):
* Zähleinheit: Instanzen („k von m“); Grundzustände im x-Raum aller 2^n Belegungen. Bahnen = g / 2^c (Max-Cut), g / 2 (Zahlenpartition).
* „Bahnen > 1 unter den zusammenhängenden Graphen“ wird je Zelle (n, p, W) gezählt, gepoolt nur über p = 0,2 bis 0,9 (p = 0,1 hat fast nur unzusammenhängende Graphen).
* Kernbotschaft nur, wenn W = 1 in KEINER der 25 Zellen (n >= 12, p >= 0,2) unter 0,05 liegt (sonst „kein Befund jenseits der Spiegelung“, das stünde zuerst im Bericht).
* Gegenlage: „bei W = 100 verschwindet sie fast“ nur, wenn in allen Zellen mit n >= 16, p >= 0,2 der Anteil unter 0,10 liegt; sonst die Zählung der Ausnahmen.
* Nullgewinn-Knoten (Grad >= 1): „erklärt fast alle“ nur bei Anteil >= 0,9 der entarteten Graphen je p; sonst „nicht allein lokal“ mit dem Anteil.
* Zahlenpartition: Anteil Bahnen > 1 fällt mit b/n von nahe 1 (b/n <= 0,6) auf unter 0,10 (b/n >= 1,4); jede Abweichung wird genannt. Nur b <= 20 (float64 exakt).
Prüfungen je Instanz: QUBO = Ising (umgerechnet) = Ising (direkt) in allen 2^n Belegungen; g durch 2^c teilbar; Nullgewinn-Knoten => Bahnen > 1; bei den ersten
2 Instanzen je Max-Cut-Zelle und den ersten 3 je Zahlenpartition-Zelle (n <= 14) zusätzlich die Gleichheit mit der Definition (Schnitt aus der Kantenliste, d^2)."""

import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import isq_entartung as ENT  # noqa: E402
import isq_model as M  # noqa: E402

DATEI = Path(__file__).resolve().parent.parent / "isq_eingefroren.json"
REIHE = 100701
MC_N = {12: 100, 14: 100, 16: 100, 18: 100, 19: 60, 20: 60}
MC_P = (0.1, 0.2, 0.3, 0.5, 0.7, 0.9)
MC_W = (1, 3, 10, 100)
MIS_N = (12, 16, 18)
MIS_P = (0.1, 0.2, 0.3, 0.5)
QUBO_N = (14, 16)
QUBO_R = (1, 10, 100)
QUBO_D = (0.1, 0.5, 1.0)
NPP_N = {10: 300, 14: 200, 18: 100, 20: 60}
NPP_KAPPA = (0.4, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2, 1.4, 1.6, 2.0)


class Zaehler:
    def __init__(self):
        self.n = 0
        self.fehler = 0
        self.meldungen = []

    def pruefe(self, ok, text):
        self.n += 1
        if not ok:
            self.fehler += 1
            if len(self.meldungen) < 20:
                self.meldungen.append(text)


def maxcut_zelle(reihe, n, p, Wg, N, z):
    bahnen, unzus, g2, zg, zg_ent, c_ent, c_alle, kanten_summe = [], 0, 0, 0, 0, 0, 0, 0
    verbunden_bahnen = []
    for t in range(N):
        kanten = M.gnp_kanten(M.instanz_rng(reihe, n, round(p * 100), Wg, t), n, p, Wg)
        r = ENT.maxcut_auswerten(n, kanten, definition_pruefen=t < 2)
        kanten_summe += len(kanten)
        ort = f"Max-Cut n={n} p={p} W={Wg} t={t}"
        z.pruefe(r["abw_umgerechnet"] == 0 and r["abw_direkt"] == 0, "QUBO != Ising " + ort)
        z.pruefe(r["feld_null"], "Feld != 0 " + ort)
        z.pruefe(r["g"] >= 2 and r["teilbar"], "g < 2 oder nicht durch 2^c teilbar " + ort)
        if t < 2:
            z.pruefe(r["abw_definition"] == 0, "E != -Schnitt " + ort)
        if r["nullgewinn"]:
            z.pruefe(r["bahnen"] > 1, "Nullgewinn-Knoten aber Bahnen = 1 " + ort)
        g2 += int(r["g"] >= 2)
        bahnen.append(r["bahnen"])
        zg += int(r["nullgewinn"])
        if r["bahnen"] > 1 and r["nullgewinn"]:
            zg_ent += 1
        if r["komponenten"] > 1:
            unzus += 1
        else:
            c_alle += 1
            c_ent += int(r["bahnen"] > 1)
            verbunden_bahnen.append(r["bahnen"])
    b = np.array(bahnen)
    return {"n": n, "p": p, "W": Wg, "N": N, "mittl_kanten": round(kanten_summe / N, 1), "unzusammenhaengend": unzus, "g_mind_2": g2,
            "entartet": int((b > 1).sum()), "entartet_zusammenhaengend": c_ent, "zusammenhaengend": c_alle, "median_bahnen": int(np.median(b)),
            "max_bahnen": int(b.max()), "nullgewinn": zg, "nullgewinn_unter_entarteten": zg_ent}


def mis_zelle(reihe, n, p, N, z):
    gs, alphas = [], []
    for t in range(N):
        kanten = M.gnp_kanten(M.instanz_rng(reihe + 1, n, round(p * 100), t), n, p, 1)
        r = ENT.mis_auswerten(n, kanten, 2.0)
        ort = f"MIS n={n} p={p} t={t}"
        z.pruefe(r["abw_umgerechnet"] == 0 and r["abw_direkt"] == 0, "QUBO != Ising " + ort)
        z.pruefe(r["gleich_wahrheit"], "Grundzustände != maximale unabhängige Mengen " + ort)
        gs.append(r["g"])
        alphas.append(r["alpha"])
    g = np.array(gs)
    return {"n": n, "p": p, "N": N, "g_gt_1": int((g > 1).sum()), "median_g": int(np.median(g)), "max_g": int(g.max()), "mittl_alpha": round(float(np.mean(alphas)), 2)}


def qubo_zelle(reihe, n, R, d, N, z):
    gs, fs, ent, ent2 = [], [], 0, 0
    for t in range(N):
        Q = M.zufalls_qubo(M.instanz_rng(reihe + 2, n, R, round(d * 100), t), n, d, R)
        r = ENT.qubo_auswerten(Q)
        z.pruefe(r["abw_umgerechnet"] == 0, f"QUBO != Ising n={n} R={R} d={d} t={t}")
        z.pruefe(r["teilbar"], f"g nicht durch 2^f teilbar n={n} R={R} d={d} t={t}")
        gs.append(r["g"])
        fs.append(r["f"])
        ent += int(r["g"] > 1)
        ent2 += int(r["bereinigt"] > 1)
    g = np.array(gs)
    return {"n": n, "R": R, "d": d, "N": N, "g_gt_1": ent, "bereinigt_gt_1": ent2, "mittl_f": round(float(np.mean(fs)), 2), "median_g": int(np.median(g)), "max_g": int(g.max())}


def npp_zelle(reihe, n, kappa, N, z):
    b = int(round(kappa * n))
    perfekt = ent = ent_perfekt = 0
    bahnen = []
    for t in range(N):
        a = M.zahlen_verschieden(M.instanz_rng(reihe + 3, n, b, t), n, b)
        r = ENT.npp_auswerten(a, matrix_pruefen=(t < 3 and n <= 14 and b <= 20))
        ort = f"NPP n={n} b={b} t={t}"
        z.pruefe(r["gerade"], "g ungerade " + ort)
        if "abw_definition" in r:
            z.pruefe(r["abw_definition"] == 0 and r["abw_umgerechnet"] == 0 and r["abw_direkt"] == 0, "Matrix != Definition " + ort)
        perfekt += int(r["perfekt"])
        bahnen.append(r["bahnen"])
        if r["bahnen"] > 1:
            ent += 1
            ent_perfekt += int(r["perfekt"])
    bb = np.array(bahnen)
    return {"n": n, "kappa": kappa, "b": b, "N": N, "perfekt": perfekt, "bahnen_gt_1": ent, "davon_perfekt": ent_perfekt, "median_bahnen": int(np.median(bb)),
            "max_bahnen": int(bb.max()), "mittel_bahnen": round(float(bb.mean()), 2)}


def alles(reihe, nur_klein=False):
    z = Zaehler()
    mc_ns = [n for n in MC_N if n <= 14] if nur_klein else list(MC_N)
    tab = {"maxcut": [], "mis": [], "qubo": [], "npp": []}
    for n in mc_ns:
        for Wg in MC_W:
            for p in MC_P:
                tab["maxcut"].append(maxcut_zelle(reihe, n, p, Wg, MC_N[n], z))
    for n in ([12] if nur_klein else MIS_N):
        for p in MIS_P:
            tab["mis"].append(mis_zelle(reihe, n, p, 100, z))
    for n in ([14] if nur_klein else QUBO_N):
        for R in QUBO_R:
            for d in QUBO_D:
                tab["qubo"].append(qubo_zelle(reihe, n, R, d, 100, z))
    for n, N in NPP_N.items():
        if nur_klein and n > 10:
            continue
        for kappa in NPP_KAPPA:
            if int(round(kappa * n)) <= M.B_MATRIX_MAX:  # b <= 20: nur dort ist die Matrixprüfung exakt
                tab["npp"].append(npp_zelle(reihe, n, kappa, N, z))
    return tab, z


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true", help="kleine Zellen neu rechnen und mit der eingefrorenen Datei vergleichen")
    ap.add_argument("--reihe", type=int, default=REIHE, help="Messreihe (Standard 100701; 701 = Reihe der Pläne, schreibt nichts)")
    args = ap.parse_args()
    if args.check:
        eingefroren = json.loads(DATEI.read_text(encoding="utf-8"))
        neu, z = alles(eingefroren["meta"]["reihe"], nur_klein=True)
        abweichend = 0
        for art, zeilen in neu.items():
            alt = {json.dumps(r2, sort_keys=True) for r2 in eingefroren[art]}
            for r in zeilen:
                if json.dumps(r, sort_keys=True) not in alt:
                    abweichend += 1
                    print("ABWEICHUNG", art, r)
        print(f"GESAMT: {z.n} Prüfungen, {z.fehler + abweichend} Fehler (davon {abweichend} abweichende Zeilen gegen {DATEI.name})")
        return 1 if z.fehler + abweichend else 0
    tab, z = alles(args.reihe)
    for m in z.meldungen:
        print("FEHLER:", m)
    if args.reihe == REIHE:
        tab = {"meta": {"reihe": args.reihe, "pruefungen": z.n, "fehler": z.fehler, "hinweis": "Zufalls-Seed einer Instanz: mix_seed(reihe, n, round(100 p), W, t); MIS reihe+1, Zufalls-QUBO reihe+2, Zahlenpartition reihe+3"}, **tab}
        DATEI.write_text(json.dumps(tab, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"geschrieben: {DATEI.name}")
    else:
        print(json.dumps(tab, ensure_ascii=False))
    print(f"GESAMT: {z.n} Prüfungen, {z.fehler} Fehler")
    return 1 if z.fehler else 0


if __name__ == "__main__":
    sys.exit(main())
