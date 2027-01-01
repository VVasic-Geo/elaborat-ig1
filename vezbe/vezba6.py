import numpy as np
import pandas as pd
import plotly.graph_objects as go
from vezbe.utils import PALETTE, fmt_st


def default_inputs():
    # Vrednosti za indeks 1002/24 (i1=3.02%, i2=-2.02% za 1. deo; i1=-4.02%, i2=5.02% za 2. deo)
    return {
        "deo1": {
            "i1_pct": 3.02,
            "i2_pct": -2.02,
            "L": 240.0,
            "ST_TVK": 5265.0,
            "H_TVK": 350.52,
            "korak": 20.0,
        },
        "deo2": {
            "i1_pct": -4.02,
            "i2_pct": 5.02,
            "ST_PVK": 420.0,
            "H_PVK": 123.06,
            "ST_C": 620.0,
            "H_P": 127.06,
            "razlika_min": 5.0,
        },
    }


def solve(inp):
    # --- Prvi deo: Simetricna parabola ---
    d1 = inp["deo1"]
    i1 = d1["i1_pct"] / 100.0
    i2 = d1["i2_pct"] / 100.0
    L = float(d1["L"])
    ST_TVK = float(d1["ST_TVK"])
    H_TVK = float(d1["H_TVK"])
    korak = float(d1["korak"])

    ST_PVK = ST_TVK - L / 2.0
    ST_KVK = ST_TVK + L / 2.0
    H_PVK = H_TVK - i1 * (L / 2.0)
    H_KVK = H_TVK + i2 * (L / 2.0)
    r = (i2 - i1) / L
    c = r / 2.0

    X = np.arange(0.0, L + 1e-9, korak)
    if abs(X[-1] - L) > 1e-6:
        X = np.append(X, L)
    ST = ST_PVK + X
    i1X = i1 * X
    korekcija = c * (X**2)
    H = H_PVK + i1X + korekcija

    X_max = -i1 / r
    ST_max = ST_PVK + X_max
    i1X_max = i1 * X_max
    kor_max = c * (X_max**2)
    H_max = H_PVK + i1X_max + kor_max

    rows1 = []
    pts1 = {}
    details1 = {}

    pts1["TVK"] = (ST_TVK, H_TVK)
    details1["TVK"] = {
        "naslov": "Теме вертикалне кривине (TVK)",
        "tip": "Дата тачка (теме)",
        "dato": [
            rf"St_{{TVK}} = {fmt_st(ST_TVK)}\text{{ m}},\quad H_{{TVK}} = {H_TVK:.3f}\text{{ m}}",
            rf"i_1 = {d1['i1_pct']:.2f}\%,\quad i_2 = {d1['i2_pct']:.2f}\%,\quad L = {L:.2f}\text{{ m}}",
        ],
        "parametri": [rf"r = \frac{{i_2 - i_1}}{{L}} = {r:.6f},\quad c = \frac{{r}}{{2}} = {c:.6f}"],
        "rezultat": [rf"TVK({fmt_st(ST_TVK)},\; {H_TVK:.3f}\text{{ m}})"],
        "kontrola": [],
        "zavisnosti": [],
    }

    for idx, (st_v, x_v, ix_v, k_v, h_v) in enumerate(zip(ST, X, i1X, korekcija, H)):
        if idx == 0:
            lbl = "PVK"
        elif idx == len(X) - 1:
            lbl = "KVK"
        else:
            lbl = f"T{idx}"
        pts1[lbl] = (float(st_v), float(h_v))
        rows1.append({
            "Тачка": lbl,
            "Стационажа": fmt_st(st_v),
            "X [m]": round(float(x_v), 2),
            "i1·X [m]": round(float(ix_v), 3),
            "(r/2)·X² [m]": round(float(k_v), 3),
            "Кота H [m]": round(float(h_v), 3),
        })
        if lbl == "PVK":
            details1[lbl] = {
                "naslov": "Почетак вертикалне кривине (PVK)",
                "tip": "Главна тачка кривине",
                "dato": [rf"St_{{TVK}} = {fmt_st(ST_TVK)},\quad H_{{TVK}} = {H_TVK:.3f}\text{{ m}},\quad L = {L:.2f}\text{{ m}},\quad i_1 = {d1['i1_pct']:.2f}\%"],
                "parametri": [rf"L/2 = {L/2:.2f}\text{{ m}}"],
                "rezultat": [
                    rf"St_{{PVK}} = St_{{TVK}} - \frac{{L}}{{2}} = {fmt_st(ST_PVK)}\text{{ m}}",
                    rf"H_{{PVK}} = H_{{TVK}} - i_1\cdot \frac{{L}}{{2}} = {H_TVK:.3f} - ({i1:.4f})\cdot {L/2:.2f} = {H_PVK:.3f}\text{{ m}}",
                ],
                "kontrola": [],
                "zavisnosti": ["TVK"],
            }
        elif lbl == "KVK":
            details1[lbl] = {
                "naslov": "Крај вертикалне кривине (KVK)",
                "tip": "Главна тачка кривине",
                "dato": [rf"St_{{TVK}} = {fmt_st(ST_TVK)},\quad H_{{TVK}} = {H_TVK:.3f}\text{{ m}},\quad L = {L:.2f}\text{{ m}},\quad i_2 = {d1['i2_pct']:.2f}\%"],
                "parametri": [rf"r = \frac{{i_2 - i_1}}{{L}} = {r:.6f},\quad X = L = {L:.2f}\text{{ m}}"],
                "rezultat": [
                    rf"St_{{KVK}} = St_{{TVK}} + \frac{{L}}{{2}} = {fmt_st(ST_KVK)}\text{{ m}}",
                    rf"H_{{KVK}} = H_{{TVK}} + i_2\cdot \frac{{L}}{{2}} = {H_KVK:.3f}\text{{ m}}",
                ],
                "kontrola": [
                    rf"H(L) = H_{{PVK}} + i_1\cdot L + \frac{{r}}{{2}}L^2 = {h_v:.3f}\text{{ m}}\;(\Delta = {abs(h_v - H_KVK):.6f}\text{{ m}})",
                ],
                "zavisnosti": ["TVK", "PVK"],
            }
        else:
            details1[lbl] = {
                "naslov": f"Тачка {lbl} на вертикалној кривини (X = {x_v:.0f} m)",
                "tip": "Детаљна тачка кривине",
                "dato": [rf"PVK({fmt_st(ST_PVK)},\; {H_PVK:.3f}\text{{ m}}),\quad X = {x_v:.2f}\text{{ m}}"],
                "parametri": [
                    rf"r = \frac{{i_2 - i_1}}{{L}} = {r:.6f}",
                    rf"i_1\cdot X = {ix_v:.3f}\text{{ m}},\quad \frac{{r}}{{2}}X^2 = {k_v:.3f}\text{{ m}}",
                ],
                "rezultat": [
                    rf"St = St_{{PVK}} + X = {fmt_st(st_v)}\text{{ m}}",
                    rf"H = H_{{PVK}} + i_1\cdot X + \frac{{r}}{{2}}X^2 = {H_PVK:.3f} + ({ix_v:.3f}) + ({k_v:.3f}) = {h_v:.3f}\text{{ m}}",
                ],
                "kontrola": [],
                "zavisnosti": ["PVK", "TVK"],
            }

    pts1["Smax"] = (float(ST_max), float(H_max))
    details1["Smax"] = {
        "naslov": "Највиша тачка вертикалне кривине (Smax)",
        "tip": "Екстремум параболе",
        "dato": [rf"PVK({fmt_st(ST_PVK)},\; {H_PVK:.3f}\text{{ m}}),\quad i_1 = {d1['i1_pct']:.2f}\%,\quad r = {r:.6f}"],
        "parametri": [
            rf"\text{{Услов екстремума: }} i_1 + r\cdot X_{{max}} = 0 \Rightarrow X_{{max}} = -\frac{{i_1}}{{r}} = {X_max:.3f}\text{{ m}}",
            rf"i_1\cdot X_{{max}} = {i1X_max:.3f}\text{{ m}},\quad \frac{{r}}{{2}}X_{{max}}^2 = {kor_max:.3f}\text{{ m}}",
        ],
        "rezultat": [
            rf"St_{{max}} = St_{{PVK}} + X_{{max}} = {fmt_st(ST_max)}\text{{ m}}",
            rf"H_{{max}} = H_{{PVK}} + i_1\cdot X_{{max}} + \frac{{r}}{{2}}X_{{max}}^2 = {H_max:.3f}\text{{ m}}",
        ],
        "kontrola": [rf"\text{{Нагиб у }} S_{{max}}: i(X_{{max}}) = {i1 + r * X_max:.6f} = 0"],
        "zavisnosti": ["PVK", "TVK"],
    }

    # --- Drugi deo: Vertikalna krivina ispod nadvoznjaka ---
    d2 = inp["deo2"]
    i1_2 = d2["i1_pct"] / 100.0
    i2_2 = d2["i2_pct"] / 100.0
    ST_PVK_2 = float(d2["ST_PVK"])
    H_PVK_2 = float(d2["H_PVK"])
    ST_C = float(d2["ST_C"])
    H_P = float(d2["H_P"])
    razlika_min = float(d2["razlika_min"])

    Xc = ST_C - ST_PVK_2
    H_C_prim = H_PVK_2 + i1_2 * Xc
    H_C = H_P - razlika_min
    L_2 = ((i2_2 - i1_2) * (Xc**2)) / (2.0 * (H_C - H_C_prim))
    r_2 = (i2_2 - i1_2) / L_2
    c_2 = r_2 / 2.0

    ST_TVK_2 = ST_PVK_2 + L_2 / 2.0
    H_TVK_2 = H_PVK_2 + i1_2 * (L_2 / 2.0)
    ST_KVK_2 = ST_PVK_2 + L_2
    H_KVK_2 = H_TVK_2 + i2_2 * (L_2 / 2.0)
    H_KVK_prim = H_PVK_2 + i1_2 * L_2

    pts2 = {
        "PVK": (ST_PVK_2, H_PVK_2),
        "TVK": (ST_TVK_2, H_TVK_2),
        "KVK": (ST_KVK_2, H_KVK_2),
        "KVK'": (ST_KVK_2, H_KVK_prim),
        "C'": (ST_C, H_C_prim),
        "C": (ST_C, H_C),
        "P": (ST_C, H_P),
    }

    details2 = {
        "PVK": {
            "naslov": "Почетак друге вертикалне кривине (PVK)",
            "tip": "Дата тачка",
            "dato": [rf"St_{{PVK}} = {ST_PVK_2:.2f}\text{{ m}},\quad H_{{PVK}} = {H_PVK_2:.3f}\text{{ m}}"],
            "parametri": [rf"i_1 = {d2['i1_pct']:.2f}\%,\quad i_2 = {d2['i2_pct']:.2f}\%"],
            "rezultat": [rf"PVK({ST_PVK_2:.2f},\; {H_PVK_2:.3f}\text{{ m}})"],
            "kontrola": [],
            "zavisnosti": [],
        },
        "P": {
            "naslov": "Подножје надвожњака (P)",
            "tip": "Дата тачка (услов висине)",
            "dato": [rf"St_P = {ST_C:.2f}\text{{ m}},\quad H_P = {H_P:.3f}\text{{ m}},\quad \Delta H_{{min}} = {razlika_min:.2f}\text{{ m}}"],
            "parametri": [],
            "rezultat": [rf"P({ST_C:.2f},\; {H_P:.3f}\text{{ m}})"],
            "kontrola": [],
            "zavisnosti": [],
        },
        "C": {
            "naslov": "Тачка на кривини испод надвожњака (C)",
            "tip": "Пројектна тачка (услов)",
            "dato": [rf"H_P = {H_P:.3f}\text{{ m}},\quad \Delta H_{{min}} = {razlika_min:.2f}\text{{ m}},\quad St_C = {ST_C:.2f}\text{{ m}}"],
            "parametri": [rf"X_C = St_C - St_{{PVK}} = {ST_C:.2f} - {ST_PVK_2:.2f} = {Xc:.2f}\text{{ m}}"],
            "rezultat": [rf"H_C = H_P - {razlika_min:.2f} = {H_C:.3f}\text{{ m}}"],
            "kontrola": [],
            "zavisnosti": ["P", "PVK"],
        },
        "C'": {
            "naslov": "Тачка на улазној тангенти (C')",
            "tip": "Помоћна тачка на тангенти",
            "dato": [rf"H_{{PVK}} = {H_PVK_2:.3f}\text{{ m}},\quad i_1 = {d2['i1_pct']:.2f}\%,\quad X_C = {Xc:.2f}\text{{ m}}"],
            "parametri": [rf"i_1\cdot X_C = {i1_2 * Xc:.3f}\text{{ m}}"],
            "rezultat": [rf"H_{{C'}} = H_{{PVK}} + i_1\cdot X_C = {H_C_prim:.3f}\text{{ m}}"],
            "kontrola": [rf"CC' = H_C - H_{{C'}} = {H_C - H_C_prim:.3f}\text{{ m}}"],
            "zavisnosti": ["PVK"],
        },
        "KVK": {
            "naslov": "Крај друге вертикалне кривине (KVK) и дужина L",
            "tip": "Тражени резултат (L)",
            "dato": [
                rf"i_1 = {d2['i1_pct']:.2f}\%,\quad i_2 = {d2['i2_pct']:.2f}\%,\quad X_C = {Xc:.2f}\text{{ m}}",
                rf"H_C = {H_C:.3f}\text{{ m}},\quad H_{{C'}} = {H_C_prim:.3f}\text{{ m}}",
            ],
            "parametri": [
                rf"L = \frac{{(i_2 - i_1)\cdot X_C^2}}{{2\cdot (H_C - H_{{C'}})}} = \frac{{({i2_2:.4f} - ({i1_2:.4f}))\cdot {Xc:.1f}^2}}{{2\cdot ({H_C:.3f} - {H_C_prim:.3f})}} = {L_2:.3f}\text{{ m}}",
            ],
            "rezultat": [
                rf"St_{{KVK}} = St_{{PVK}} + L = {ST_KVK_2:.3f}\text{{ m}}",
                rf"H_{{KVK}} = H_{{TVK}} + i_2\cdot \frac{{L}}{{2}} = {H_KVK_2:.3f}\text{{ m}}",
            ],
            "kontrola": [
                rf"H(X_C) = H_{{PVK}} + i_1 X_C + \frac{{i_2 - i_1}}{{2L}} X_C^2 = {H_PVK_2 + i1_2*Xc + c_2*Xc**2:.3f}\text{{ m}} = H_C",
            ],
            "zavisnosti": ["PVK", "C", "C'"],
        },
        "TVK": {
            "naslov": "Теме друге вертикалне кривине (TVK)",
            "tip": "Главна тачка кривине",
            "dato": [rf"PVK({ST_PVK_2:.2f},\; {H_PVK_2:.3f}\text{{ m}}),\quad L = {L_2:.3f}\text{{ m}}"],
            "parametri": [rf"L/2 = {L_2/2:.3f}\text{{ m}}"],
            "rezultat": [
                rf"St_{{TVK}} = St_{{PVK}} + \frac{{L}}{{2}} = {ST_TVK_2:.3f}\text{{ m}}",
                rf"H_{{TVK}} = H_{{PVK}} + i_1\cdot \frac{{L}}{{2}} = {H_TVK_2:.3f}\text{{ m}}",
            ],
            "kontrola": [],
            "zavisnosti": ["PVK", "KVK"],
        },
        "KVK'": {
            "naslov": "Пројекција краја кривине на улазну тангенту (KVK')",
            "tip": "Помоћна тачка",
            "dato": [rf"PVK({ST_PVK_2:.2f},\; {H_PVK_2:.3f}\text{{ m}}),\quad L = {L_2:.3f}\text{{ m}}"],
            "parametri": [rf"H_{{KVK}} - H_{{KVK'}} = \frac{{r}}{{2}} L^2 = {H_KVK_2 - H_KVK_prim:.3f}\text{{ m}}"],
            "rezultat": [rf"H_{{KVK'}} = H_{{PVK}} + i_1\cdot L = {H_KVK_prim:.3f}\text{{ m}}"],
            "kontrola": [],
            "zavisnosti": ["PVK", "KVK"],
        },
    }

    return {
        "deo1": {
            "pts": pts1, "details": details1, "table": pd.DataFrame(rows1),
            "curve_x": ST_PVK + np.linspace(0.0, L, 160),
            "curve_h": H_PVK + i1 * np.linspace(0.0, L, 160) + c * (np.linspace(0.0, L, 160) ** 2),
            "summary": {"ST_PVK": fmt_st(ST_PVK), "H_PVK": H_PVK, "ST_KVK": fmt_st(ST_KVK), "H_KVK": H_KVK,
                        "r": r, "ST_max": fmt_st(ST_max), "X_max": X_max, "H_max": H_max},
        },
        "deo2": {
            "pts": pts2, "details": details2,
            "curve_x": ST_PVK_2 + np.linspace(0.0, L_2, 140),
            "curve_h": H_PVK_2 + i1_2 * np.linspace(0.0, L_2, 140) + c_2 * (np.linspace(0.0, L_2, 140) ** 2),
            "summary": {"Xc": Xc, "H_C_prim": H_C_prim, "H_C": H_C, "L_2": L_2},
        },
    }


def make_figure_deo1(res1):
    pts = res1["pts"]
    fig = go.Figure()

    # Tangente PVK-TVK-KVK
    fig.add_trace(go.Scatter(
        x=[pts["PVK"][0], pts["TVK"][0], pts["KVK"][0]],
        y=[pts["PVK"][1], pts["TVK"][1], pts["KVK"][1]],
        mode="lines", name="Тангенте нивелете (i1, i2)",
        line=dict(color=PALETTE["slate"], width=1.8, dash="dash"), hoverinfo="skip",
    ))

    # Glatka parabola
    fig.add_trace(go.Scatter(
        x=res1["curve_x"], y=res1["curve_h"],
        mode="lines", name="Симетрична парабола",
        line=dict(color=PALETTE["teal"], width=3.0), hoverinfo="skip",
    ))

    # Klikabilne tacke
    det_keys = [k for k in pts.keys() if k not in ("TVK", "PVK", "KVK", "Smax")]
    for keys, nm, col, sym, sz, tpos in [
        (["TVK"], "Теме (TVK)", PALETTE["navy"], "triangle-up", 12, "top center"),
        (["PVK", "KVK"], "Почетак и крај (PVK, KVK)", PALETTE["amber"], "diamond", 11, "bottom center"),
        (det_keys, "Тачке на 20 m", PALETTE["teal"], "circle", 8, "bottom center"),
        (["Smax"], "Максимум (Smax)", PALETTE["crimson"], "star", 14, "top center"),
    ]:
        fig.add_trace(go.Scatter(
            x=[pts[k][0] for k in keys], y=[pts[k][1] for k in keys],
            mode="markers+text", name=nm, text=keys, textposition=tpos,
            textfont=dict(size=10, color=col), customdata=keys,
            marker=dict(size=sz, color=col, symbol=sym, line=dict(width=1.4, color="#FFFFFF")),
            hovertemplate="<b>Тачка %{customdata}</b><br>ST = %{x:.2f} m<br>H = %{y:.3f} m<br><i>Кликни за детаљан рачун</i><extra></extra>",
        ))

    fig.update_layout(
        title=dict(text="Вежба 6 (Део 1) — Симетрична вертикална кривина (1002/24)", font=dict(size=15, color=PALETTE["navy"])),
        xaxis=dict(title="Стационажа ST [m]", gridcolor=PALETTE["grid"], showline=True, linecolor="#CBD5E1"),
        yaxis=dict(title="Кота нивелете H [m]", gridcolor=PALETTE["grid"], showline=True, linecolor="#CBD5E1"),
        plot_bgcolor=PALETTE["bg"], paper_bgcolor=PALETTE["bg"],
        height=470, margin=dict(l=60, r=30, t=55, b=50),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0.0),
        hovermode="closest", clickmode="event+select",
    )
    return fig


def make_figure_deo2(res2):
    pts = res2["pts"]
    fig = go.Figure()

    # Produzena ulazna tangenta PVK-KVK' i izlazna TVK-KVK
    fig.add_trace(go.Scatter(
        x=[pts["PVK"][0], pts["KVK'"][0]], y=[pts["PVK"][1], pts["KVK'"][1]],
        mode="lines", name="Улазна тангента (i1)",
        line=dict(color=PALETTE["slate"], width=1.8, dash="dash"), hoverinfo="skip",
    ))
    fig.add_trace(go.Scatter(
        x=[pts["TVK"][0], pts["KVK"][0]], y=[pts["TVK"][1], pts["KVK"][1]],
        mode="lines", name="Излазна тангента (i2)",
        line=dict(color=PALETTE["blue"], width=1.8, dash="dash"), hoverinfo="skip",
    ))

    # Vertikale C'-C-P i KVK'-KVK
    fig.add_trace(go.Scatter(
        x=[pts["C'"][0], pts["P"][0]], y=[pts["C'"][1], pts["P"][1]],
        mode="lines", name="Вертикала надвожњака (C'–C–P)",
        line=dict(color=PALETTE["crimson"], width=2.0, dash="dot"), hoverinfo="skip",
    ))
    fig.add_trace(go.Scatter(
        x=[pts["KVK'"][0], pts["KVK"][0]], y=[pts["KVK'"][1], pts["KVK"][1]],
        mode="lines", showlegend=False,
        line=dict(color="#94A3B8", width=1.4, dash="dot"), hoverinfo="skip",
    ))

    # Parabola
    fig.add_trace(go.Scatter(
        x=res2["curve_x"], y=res2["curve_h"],
        mode="lines", name="Конкавна парабола",
        line=dict(color=PALETTE["teal"], width=3.0), hoverinfo="skip",
    ))

    for keys, nm, col, sym, sz, tpos in [
        (["PVK", "P"], "Дате тачке (PVK, P)", PALETTE["navy"], "triangle-up", 12, "top right"),
        (["TVK", "KVK", "KVK'"], "Карактеристичне тачке кривине", PALETTE["amber"], "diamond", 10, "bottom right"),
        (["C", "C'"], "Тачке на стационажи надвожњака (C, C')", PALETTE["crimson"], "circle", 11, "middle left"),
    ]:
        fig.add_trace(go.Scatter(
            x=[pts[k][0] for k in keys], y=[pts[k][1] for k in keys],
            mode="markers+text", name=nm, text=keys, textposition=tpos,
            textfont=dict(size=11, color=col), customdata=keys,
            marker=dict(size=sz, color=col, symbol=sym, line=dict(width=1.4, color="#FFFFFF")),
            hovertemplate="<b>Тачка %{customdata}</b><br>ST = %{x:.2f} m<br>H = %{y:.3f} m<br><i>Кликни за детаљан рачун</i><extra></extra>",
        ))

    fig.update_layout(
        title=dict(text=f"Вежба 6 (Део 2) — Вертикална кривина испод надвожњака (L = {res2['summary']['L_2']:.3f} m)", font=dict(size=15, color=PALETTE["navy"])),
        xaxis=dict(title="Стационажа ST [m]", gridcolor=PALETTE["grid"], showline=True, linecolor="#CBD5E1"),
        yaxis=dict(title="Кота H [m]", gridcolor=PALETTE["grid"], showline=True, linecolor="#CBD5E1"),
        plot_bgcolor=PALETTE["bg"], paper_bgcolor=PALETTE["bg"],
        height=470, margin=dict(l=60, r=30, t=55, b=50),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0.0),
        hovermode="closest", clickmode="event+select",
    )
    return fig
