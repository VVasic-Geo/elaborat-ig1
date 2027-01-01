import numpy as np
import pandas as pd
import plotly.graph_objects as go
from vezbe.utils import PALETTE


def default_inputs():
    return {
        "d_profil": 20.0,
        "nagib_kosine": 0.5,
        "P1": {"HL": 100.15, "HD": 99.89, "H2": 99.27, "H3": 99.27, "H5": 102.57, "H6": 102.42, "H7": 102.27, "sir_L": 9.13, "sir_D": 9.90, "pom_L": 1.98, "pom_D": 2.00},
        "P2": {"HL": 100.76, "HD": 100.06, "H2": 98.49, "H3": 98.49, "H5": 100.79, "H6": 101.54, "H7": 102.29, "sir_L": 9.13, "sir_D": 9.90, "pom_L": 1.98, "pom_D": 2.00},
        "P3": {"HL": 98.65, "HD": 99.38, "H2": 98.22, "H4": 100.41, "H5": 100.41, "H6": 100.41, "sir_L": 12.02, "sir_D": 12.90, "polusir": 5.0},
        "P4": {"HL": 98.64, "HD": 95.52, "H2": 97.86, "H4": 99.19, "H5": 99.19, "H6": 99.19, "sir_L": 12.02, "sir_D": 12.90, "polusir": 5.0},
    }


def _solve_usek(name, p, m_kos, i_lbls, d_lbls):
    iL_nm, iD_nm = i_lbls
    dL_nm, dD_nm = d_lbls
    HL, HD = p["HL"], p["HD"]
    H2, H3, H5, H6, H7 = p["H2"], p["H3"], p["H5"], p["H6"], p["H7"]
    sL, sD, pL, pD = p["sir_L"], p["sir_D"], p["pom_L"], p["pom_D"]

    iL = (HL - H7) / sL
    iD = (H5 - HD) / sD
    dD = ((H5 - iD * pD) - H3) / (m_kos + iD)
    dL = ((H7 + iL * pL) - H2) / (m_kos - iL)

    H1_a = H7 + iL * (pL + dL)
    H1_b = H2 + m_kos * dL
    H4_a = H5 - iD * (pD + dD)
    H4_b = H3 + m_kos * dD

    H1 = (H1_a + H1_b) / 2.0
    H4 = (H4_a + H4_b) / 2.0

    X = np.array([95.0 - dL, 95.0, 105.0, 103.0 + dD, 103.0, 100.0, 96.8])
    H = np.array([H1, H2, H3, H4, H5, H6, H7])
    P = float(abs(np.sum(X * (np.roll(H, -1) - np.roll(H, 1)))) / 2.0)

    pts = {
        "L": (96.8 - sL, HL), "1": (X[0], H1), "2": (X[1], H2), "3": (X[2], H3),
        "4": (X[3], H4), "5": (X[4], H5), "6": (X[5], H6), "7": (X[6], H7), "D": (103.0 + sD, HD),
    }

    details = {}
    for k, desc in [("L", "Лева теренска тачка"), ("D", "Десна теренска тачка"),
                    ("2", "Лева ивица коловоза"), ("3", "Десна ивица коловоза"),
                    ("5", "Десна теренска преломна тачка"), ("6", "Осовина терена"), ("7", "Лева теренска преломна тачка")]:
        xv, hv = pts[k]
        details[k] = {
            "naslov": f"Профил {name} — тачка {k} ({desc})",
            "tip": "Улазна тачка профила",
            "dato": [rf"X_{{{k}}} = {xv:.2f}\text{{ m}},\quad H_{{{k}}} = {hv:.2f}\text{{ m}}"],
            "parametri": [],
            "rezultat": [rf"{k}({xv:.2f},\; {hv:.2f})"],
            "kontrola": [],
            "zavisnosti": [],
        }

    details["1"] = {
        "naslov": f"Профил {name} — леви пресек косине и терена (тачка 1)",
        "tip": "Срачунати пресек (усек)",
        "dato": [
            rf"H_L = {HL:.2f}\text{{ m}},\quad H_7 = {H7:.2f}\text{{ m}},\quad H_2 = {H2:.2f}\text{{ m}}",
            rf"d_{{L-7}} = {sL:.2f}\text{{ m}},\quad \Delta x = {pL:.2f}\text{{ m}},\quad m = {m_kos:.2f}",
        ],
        "parametri": [
            rf"{iL_nm} = \frac{{H_L - H_7}}{{{sL:.2f}}} = {iL:.6f}",
            rf"{dL_nm} = \frac{{(H_7 + {iL_nm}\cdot {pL:.2f}) - H_2}}{{{m_kos:.2f} - {iL_nm}}} = {dL:.4f}\text{{ m}}",
        ],
        "rezultat": [
            rf"X_1 = 95.00 - {dL_nm} = {X[0]:.3f}\text{{ m}}",
            rf"H_{{1,a}} = H_7 + {iL_nm}\cdot ({pL:.2f} + {dL_nm}) = {H1_a:.3f}\text{{ m}}",
        ],
        "kontrola": [
            rf"H_{{1,b}} = H_2 + {m_kos:.2f}\cdot {dL_nm} = {H1_b:.3f}\text{{ m}}",
            rf"|H_{{1,a}} - H_{{1,b}}| = {abs(H1_a - H1_b):.6f}\text{{ m}}",
        ],
        "zavisnosti": ["L", "7", "2"],
    }

    details["4"] = {
        "naslov": f"Профил {name} — десни пресек косине и терена (тачка 4)",
        "tip": "Срачунати пресек (усек)",
        "dato": [
            rf"H_5 = {H5:.2f}\text{{ m}},\quad H_D = {HD:.2f}\text{{ m}},\quad H_3 = {H3:.2f}\text{{ m}}",
            rf"d_{{5-D}} = {sD:.2f}\text{{ m}},\quad \Delta x = {pD:.2f}\text{{ m}},\quad m = {m_kos:.2f}",
        ],
        "parametri": [
            rf"{iD_nm} = \frac{{H_5 - H_D}}{{{sD:.2f}}} = {iD:.6f}",
            rf"{dD_nm} = \frac{{(H_5 - {iD_nm}\cdot {pD:.2f}) - H_3}}{{{m_kos:.2f} + {iD_nm}}} = {dD:.4f}\text{{ m}}",
        ],
        "rezultat": [
            rf"X_4 = 103.00 + {dD_nm} = {X[3]:.3f}\text{{ m}}",
            rf"H_{{4,a}} = H_5 - {iD_nm}\cdot ({pD:.2f} + {dD_nm}) = {H4_a:.3f}\text{{ m}}",
        ],
        "kontrola": [
            rf"H_{{4,b}} = H_3 + {m_kos:.2f}\cdot {dD_nm} = {H4_b:.3f}\text{{ m}}",
            rf"|H_{{4,a}} - H_{{4,b}}| = {abs(H4_a - H4_b):.6f}\text{{ m}}",
        ],
        "zavisnosti": ["5", "D", "3"],
    }

    df = pd.DataFrame([{"Тачка": str(idx + 1), "X [m]": round(float(X[idx]), 3), "H [m]": round(float(H[idx]), 3)} for idx in range(len(X))])
    return {
        "name": name, "tip": "Усек", "P": P, "X": X, "H": H,
        "pts": pts, "details": details, "table": df,
        "params": {iL_nm: iL, iD_nm: iD, dL_nm: dL, dD_nm: dD},
        "terrain_keys": ["L", "7", "6", "5", "D"],
        "poly_keys": ["1", "2", "3", "4", "5", "6", "7", "1"],
    }


def _solve_nasip(name, p, m_kos, i_lbls, d_lbls):
    iL_nm, iD_nm = i_lbls
    dL_nm, dD_nm = d_lbls
    HL, HD = p["HL"], p["HD"]
    H2, H4, H5, H6 = p["H2"], p["H4"], p["H5"], p["H6"]
    sL, sD, ps = p["sir_L"], p["sir_D"], p["polusir"]

    iL = (HL - H2) / sL
    iD = (H2 - HD) / sD
    dD = (H4 - (H2 - iD * ps)) / (m_kos - iD)
    dL = (H6 - (H2 + iL * ps)) / (m_kos + iL)

    H1_a = H6 - m_kos * dL
    H1_b = H2 + iL * (ps + dL)
    H3_a = H4 - m_kos * dD
    H3_b = H2 - iD * (ps + dD)

    H1 = (H1_a + H1_b) / 2.0
    H3 = (H3_a + H3_b) / 2.0

    X = np.array([100.0 - ps - dL, 100.0, 100.0 + ps + dD, 100.0 + ps, 100.0, 100.0 - ps])
    H = np.array([H1, H2, H3, H4, H5, H6])
    P = float(abs(np.sum(X * (np.roll(H, -1) - np.roll(H, 1)))) / 2.0)

    pts = {
        "L": (100.0 - sL, HL), "1": (X[0], H1), "2": (X[1], H2), "3": (X[2], H3),
        "4": (X[3], H4), "5": (X[4], H5), "6": (X[5], H6), "D": (100.0 + sD, HD),
    }

    details = {}
    for k, desc in [("L", "Лева теренска тачка"), ("D", "Десна теренска тачка"),
                    ("2", "Осовина терена"), ("4", "Десна ивица насипа"),
                    ("5", "Осовина нивелете"), ("6", "Лева ивица насипа")]:
        xv, hv = pts[k]
        details[k] = {
            "naslov": f"Профил {name} — тачка {k} ({desc})",
            "tip": "Улазна тачка профила",
            "dato": [rf"X_{{{k}}} = {xv:.2f}\text{{ m}},\quad H_{{{k}}} = {hv:.2f}\text{{ m}}"],
            "parametri": [],
            "rezultat": [rf"{k}({xv:.2f},\; {hv:.2f})"],
            "kontrola": [],
            "zavisnosti": [],
        }

    details["1"] = {
        "naslov": f"Профил {name} — леви пресек косине насипа и терена (тачка 1)",
        "tip": "Срачунати пресек (насип)",
        "dato": [
            rf"H_L = {HL:.2f}\text{{ m}},\quad H_2 = {H2:.2f}\text{{ m}},\quad H_6 = {H6:.2f}\text{{ m}}",
            rf"d_{{L-2}} = {sL:.2f}\text{{ m}},\quad b/2 = {ps:.2f}\text{{ m}},\quad m = {m_kos:.2f}",
        ],
        "parametri": [
            rf"{iL_nm} = \frac{{H_L - H_2}}{{{sL:.2f}}} = {iL:.6f}",
            rf"{dL_nm} = \frac{{H_6 - (H_2 + {iL_nm}\cdot {ps:.2f})}}{{{m_kos:.2f} + {iL_nm}}} = {dL:.4f}\text{{ m}}",
        ],
        "rezultat": [
            rf"X_1 = {100.0 - ps:.2f} - {dL_nm} = {X[0]:.3f}\text{{ m}}",
            rf"H_{{1,a}} = H_6 - {m_kos:.2f}\cdot {dL_nm} = {H1_a:.3f}\text{{ m}}",
        ],
        "kontrola": [
            rf"H_{{1,b}} = H_2 + {iL_nm}\cdot ({ps:.2f} + {dL_nm}) = {H1_b:.3f}\text{{ m}}",
            rf"|H_{{1,a}} - H_{{1,b}}| = {abs(H1_a - H1_b):.6f}\text{{ m}}",
        ],
        "zavisnosti": ["L", "2", "6"],
    }

    details["3"] = {
        "naslov": f"Профил {name} — десни пресек косине насипа и терена (тачка 3)",
        "tip": "Срачунати пресек (насип)",
        "dato": [
            rf"H_2 = {H2:.2f}\text{{ m}},\quad H_D = {HD:.2f}\text{{ m}},\quad H_4 = {H4:.2f}\text{{ m}}",
            rf"d_{{2-D}} = {sD:.2f}\text{{ m}},\quad b/2 = {ps:.2f}\text{{ m}},\quad m = {m_kos:.2f}",
        ],
        "parametri": [
            rf"{iD_nm} = \frac{{H_2 - H_D}}{{{sD:.2f}}} = {iD:.6f}",
            rf"{dD_nm} = \frac{{H_4 - (H_2 - {iD_nm}\cdot {ps:.2f})}}{{{m_kos:.2f} - {iD_nm}}} = {dD:.4f}\text{{ m}}",
        ],
        "rezultat": [
            rf"X_3 = {100.0 + ps:.2f} + {dD_nm} = {X[2]:.3f}\text{{ m}}",
            rf"H_{{3,a}} = H_4 - {m_kos:.2f}\cdot {dD_nm} = {H3_a:.3f}\text{{ m}}",
        ],
        "kontrola": [
            rf"H_{{3,b}} = H_2 - {iD_nm}\cdot ({ps:.2f} + {dD_nm}) = {H3_b:.3f}\text{{ m}}",
            rf"|H_{{3,a}} - H_{{3,b}}| = {abs(H3_a - H3_b):.6f}\text{{ m}}",
        ],
        "zavisnosti": ["2", "D", "4"],
    }

    df = pd.DataFrame([{"Тачка": str(idx + 1), "X [m]": round(float(X[idx]), 3), "H [m]": round(float(H[idx]), 3)} for idx in range(len(X))])
    return {
        "name": name, "tip": "Насип", "P": P, "X": X, "H": H,
        "pts": pts, "details": details, "table": df,
        "params": {iL_nm: iL, iD_nm: iD, dL_nm: dL, dD_nm: dD},
        "terrain_keys": ["L", "2", "D"],
        "poly_keys": ["1", "2", "3", "4", "5", "6", "1"],
    }


def solve(inp):
    m_kos = float(inp["nagib_kosine"])
    d_prof = float(inp["d_profil"])

    pr1 = _solve_usek("P1", inp["P1"], m_kos, ("i_7", "i_8"), ("d", r"\lambda"))
    pr2 = _solve_usek("P2", inp["P2"], m_kos, ("i_5", "i_6"), ("c", "z"))
    pr3 = _solve_nasip("P3", inp["P3"], m_kos, ("i_3", "i_4"), ("b", "y"))
    pr4 = _solve_nasip("P4", inp["P4"], m_kos, ("i_1", "i_2"), ("a", "x"))

    P1, P2, P3, P4 = pr1["P"], pr2["P"], pr3["P"], pr4["P"]
    Usek_12 = (P1 + P2) / 2.0 * d_prof
    Usek_23 = (P2**2 / (2.0 * (P2 + P3))) * d_prof
    Nasip_23 = (P3**2 / (2.0 * (P2 + P3))) * d_prof
    Nasip_34 = (P3 + P4) / 2.0 * d_prof
    Usek = Usek_12 + Usek_23
    Nasip = Nasip_23 + Nasip_34

    kub_table = pd.DataFrame([
        {"Деоница": "P1 – P2", "Растојање [m]": d_prof, "Запремина усека [m³]": round(Usek_12, 2), "Запремина насипа [m³]": 0.0},
        {"Деоница": "P2 – P3 (прелаз)", "Растојање [m]": d_prof, "Запремина усека [m³]": round(Usek_23, 2), "Запремина насипа [m³]": round(Nasip_23, 2)},
        {"Деоница": "P3 – P4", "Растојање [m]": d_prof, "Запремина усека [m³]": 0.0, "Запремина насипа [m³]": round(Nasip_34, 2)},
        {"Деоница": "УКУПНО", "Растојање [m]": 3 * d_prof, "Запремина усека [m³]": round(Usek, 2), "Запремина насипа [m³]": round(Nasip, 2)},
    ])

    return {
        "profiles": {"P1": pr1, "P2": pr2, "P3": pr3, "P4": pr4},
        "kub_table": kub_table,
        "summary": {
            "P1": P1, "P2": P2, "P3": P3, "P4": P4,
            "Usek": Usek, "Nasip": Nasip,
            "Usek_12": Usek_12, "Usek_23": Usek_23, "Nasip_23": Nasip_23, "Nasip_34": Nasip_34,
        },
    }


def make_profile_figure(prof):
    pts = prof["pts"]
    fig = go.Figure()

    # Poprecni presek (povrsina useka / nasipa)
    fill_col = PALETTE["cut_fill"] if prof["tip"] == "Усек" else PALETTE["embank_fill"]
    line_col = PALETTE["crimson"] if prof["tip"] == "Усек" else PALETTE["teal"]
    pk = prof["poly_keys"]
    fig.add_trace(go.Scatter(
        x=[pts[k][0] for k in pk],
        y=[pts[k][1] for k in pk],
        mode="lines",
        name=f"Површина ({prof['tip']} = {prof['P']:.2f} m²)",
        fill="toself",
        fillcolor=fill_col,
        line=dict(color=line_col, width=2.5),
        hoverinfo="skip",
    ))

    # Linija terena
    tk = prof["terrain_keys"]
    fig.add_trace(go.Scatter(
        x=[pts[k][0] for k in tk],
        y=[pts[k][1] for k in tk],
        mode="lines",
        name="Терен (L – D)",
        line=dict(color=PALETTE["navy"], width=2.0, dash="dash"),
        hoverinfo="skip",
    ))

    # Klikabilne tacke: date vs sracunati preseci
    calc_keys = ["1", "4"] if prof["tip"] == "Усек" else ["1", "3"]
    given_keys = [k for k in pts.keys() if k not in calc_keys]

    for grp_keys, grp_name, col, sym, sz in [
        (given_keys, "Дате тачке профила", PALETTE["navy"], "triangle-up", 11),
        (calc_keys, "Срачунати пресеци косине и терена", PALETTE["crimson"], "circle", 12),
    ]:
        fig.add_trace(go.Scatter(
            x=[pts[k][0] for k in grp_keys],
            y=[pts[k][1] for k in grp_keys],
            mode="markers+text",
            name=grp_name,
            text=grp_keys,
            textposition="top center",
            textfont=dict(size=12, color=col),
            customdata=grp_keys,
            marker=dict(size=sz, color=col, symbol=sym, line=dict(width=1.5, color="#FFFFFF")),
            hovertemplate=(
                "<b>Тачка %{customdata}</b><br>"
                "X = %{x:.3f} m<br>"
                "H = %{y:.3f} m<br>"
                "<i>Кликни за детаљан рачун</i><extra></extra>"
            ),
        ))

    fig.update_layout(
        title=dict(text=f"Попречни профил {prof['name']} ({prof['tip']}, P = {prof['P']:.2f} m²)", font=dict(size=15, color=PALETTE["navy"])),
        xaxis=dict(title="Удаљеност X [m]", gridcolor=PALETTE["grid"], showline=True, linecolor="#CBD5E1"),
        yaxis=dict(title="Надморска висина H [m]", gridcolor=PALETTE["grid"], showline=True, linecolor="#CBD5E1"),
        plot_bgcolor=PALETTE["bg"],
        paper_bgcolor=PALETTE["bg"],
        height=470,
        margin=dict(l=60, r=30, t=55, b=50),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0.0),
        hovermode="closest",
        clickmode="event+select",
    )
    return fig
