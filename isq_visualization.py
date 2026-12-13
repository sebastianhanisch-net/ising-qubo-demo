"""Plotly-Figuren (alle Achsen fest, `fixedrange`; Beschriftungen als Annotationen)."""

import math

import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

import isq_constants as C
import isq_daten as D
import isq_evaluation as ev


def _fest(fig):
    fig.update_xaxes(fixedrange=True)
    fig.update_yaxes(fixedrange=True)
    return fig


def build_matrizen(Q, h, J) -> go.Figure:
    """Links die QUBO-Matrix (Diagonale = lineare Terme), rechts der Ising (Kopplungen J oberhalb, Feld h auf der Diagonale)."""
    n = len(h)
    iso = np.array(J, dtype=float)
    iso[np.diag_indices(n)] = h
    zmax = max(float(np.abs(Q).max()), float(np.abs(iso).max()), 1e-9)
    fig = make_subplots(rows=1, cols=2, subplot_titles=("QUBO: Q (Diagonale = lineare Terme)", "Ising: J oberhalb, Feld h auf der Diagonale"), horizontal_spacing=0.12)
    for spalte, M in ((1, np.array(Q, dtype=float)), (2, iso)):
        fig.add_trace(go.Heatmap(z=M, x=list(range(n)), y=list(range(n)), zmin=-zmax, zmax=zmax, zmid=0, colorscale="RdBu_r", showscale=(spalte == 2),
                                 hovertemplate="Zeile %{y}, Spalte %{x}: %{z}<extra></extra>"), row=1, col=spalte)
        if n <= 8:
            for i in range(n):
                for j in range(n):
                    if M[i, j] != 0:
                        fig.add_annotation(x=j, y=i, text=f"{M[i, j]:g}".replace(".", ","), showarrow=False, font=dict(size=10), xref=f"x{'' if spalte == 1 else 2}",
                                           yref=f"y{'' if spalte == 1 else 2}")
    fig.update_yaxes(autorange="reversed", dtick=1 if n <= 10 else None)
    fig.update_xaxes(dtick=1 if n <= 10 else None)
    fig.update_layout(height=380, margin=dict(l=10, r=10, t=40, b=10))
    return _fest(fig)


def build_graph(n, kanten, x, art) -> go.Figure:
    """Graph im Kreis; `x` ist ein Grundzustand (0/1-Folge): Max-Cut färbt die zwei Seiten und zeichnet geschnittene Kanten durchgezogen, unabhängige Menge färbt die gewählten Knoten."""
    pos = [(math.cos(2 * math.pi * i / n + math.pi / 2), math.sin(2 * math.pi * i / n + math.pi / 2)) for i in range(n)]
    fig = go.Figure()
    for e in kanten:
        i, j = e[0], e[1]
        geschnitten = x[i] != x[j] if art == "maxcut" else not (x[i] and x[j])
        fig.add_trace(go.Scatter(x=[pos[i][0], pos[j][0]], y=[pos[i][1], pos[j][1]], mode="lines", showlegend=False, hoverinfo="skip",
                                 line=dict(color=C.COLOR_JA if geschnitten else C.COLOR_GRAU, width=2.5 if geschnitten else 1, dash="solid" if geschnitten else "dot")))
        if len(e) > 2 and e[2] != 1:
            fig.add_annotation(x=(pos[i][0] + pos[j][0]) / 2, y=(pos[i][1] + pos[j][1]) / 2, text=str(e[2]), showarrow=False, bgcolor="rgba(255,255,255,0.88)", font=dict(size=10, color="black"))
    farben = [C.COLOR_JA if v else C.COLOR_LINIE for v in x] if art == "maxcut" else [C.COLOR_JA if v else C.COLOR_GRAU for v in x]
    fig.add_trace(go.Scatter(x=[p[0] for p in pos], y=[p[1] for p in pos], mode="markers+text", text=[str(i) for i in range(n)], textposition="middle center",
                             marker=dict(size=26, color=farben, line=dict(color="white", width=1)), textfont=dict(color="white", size=11), showlegend=False, hoverinfo="skip"))
    fig.update_xaxes(visible=False, range=[-1.3, 1.3])
    fig.update_yaxes(visible=False, range=[-1.3, 1.3], scaleanchor="x", scaleratio=1)
    fig.update_layout(height=330, margin=dict(l=0, r=0, t=10, b=0))
    return _fest(fig)


def build_anteil_p(n: int, live: dict | None, live_p: float, live_W: int) -> go.Figure:
    """Anteil „Bahnen > 1“ unter den zusammenhängenden Graphen über p, eine Linie je Gewichtsspanne W (eingefrorene Tabelle, zwei Standardfehler); Zellen mit weniger als 20
    zusammenhängenden Graphen entfallen. `live`: Zählung der aktuellen Einstellung als Stern."""
    fig = go.Figure()
    for Wg in C.W_WERTE:
        zellen = [z for z in D.maxcut_zellen(n=n, W=Wg) if z["zusammenhaengend"] >= C.MIN_ZUSAMMENHAENGEND]
        zellen.sort(key=lambda z: z["p"])
        if not zellen:
            continue
        q = [z["entartet_zusammenhaengend"] / z["zusammenhaengend"] for z in zellen]
        se = [ev.anteil(z["entartet_zusammenhaengend"], z["zusammenhaengend"])[1] for z in zellen]
        fig.add_trace(go.Scatter(x=[z["p"] for z in zellen], y=q, mode="lines+markers", name=f"Gewichte 1 bis {Wg}", line=dict(color=C.W_FARBE[Wg]),
                                 error_y=dict(type="data", array=[2 * s for s in se], visible=True),
                                 hovertemplate="p = %{x}: Anteil %{y:.2f}<extra></extra>"))
    if live and live["zusammenhaengend"] >= C.MIN_ZUSAMMENHAENGEND:
        fig.add_trace(go.Scatter(x=[live_p], y=[live["bahnen_gt_1"] / live["zusammenhaengend"]], mode="markers", name="gerade gerechnet", marker=dict(symbol="star", size=16, color="black")))
    fig.update_layout(height=340, margin=dict(l=10, r=10, t=10, b=10), xaxis_title="Kantenwahrscheinlichkeit p", yaxis_title="Anteil Bahnen > 1", yaxis_range=[-0.02, 1.02],
                      legend=dict(orientation="h", y=-0.35))
    return _fest(fig)


def build_anteil_b(live: dict | None, live_n: int, live_b: int) -> go.Figure:
    """Anteil „mehr als eine Zerlegung“ über b/n, eine Linie je n (eingefrorene Tabelle, nur b <= 20); `live`: die aktuelle Einstellung als Stern."""
    fig = go.Figure()
    for n in sorted({z["n"] for z in D.npp_zellen()}):
        zellen = sorted(D.npp_zellen(n), key=lambda z: z["b"])
        fig.add_trace(go.Scatter(x=[z["b"] / n for z in zellen], y=[z["bahnen_gt_1"] / z["N"] for z in zellen], mode="lines+markers", name=f"n = {n}",
                                 hovertemplate="b/n = %{x:.2f}: Anteil %{y:.2f}<extra></extra>"))
    if live:
        fig.add_trace(go.Scatter(x=[live_b / live_n], y=[live["bahnen_gt_1"] / live["m"]], mode="markers", name="gerade gerechnet", marker=dict(symbol="star", size=16, color="black")))
    fig.update_layout(height=340, margin=dict(l=10, r=10, t=10, b=10), xaxis_title="b / n (Bits der Zahlen je Zahl)", yaxis_title="Anteil mit mehr als einer Zerlegung",
                      yaxis_range=[-0.02, 1.02], legend=dict(orientation="h", y=-0.35))
    return _fest(fig)
