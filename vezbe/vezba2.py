import numpy as np
import pandas as pd
import plotly.graph_objects as go
from vezbe.utils import (
    PALETTE,
    add_clickable_points,
    base_planimetric_layout,
    dist,
    ni_rad,
    rad_to_dms,
    rad_to_dms_latex,
)


def default_inputs():
    return {
        "tacke": {
            "100": [10164.58, 6352.78],
            "200": [10032.28, 6525.68],
            "300": [10222.28, 6613.91],
            "400": [10301.28, 6526.73],
            "A": [10069.77, 6414.38],
            "B": [10158.08, 6531.94],
            "C": [10314.23, 6590.68],
        },
        "R": 200.0,
        "d_A_1": 25.0,
        "d_A_2": 65.0,
        "d_O_G": 25.0,
        "l_E_3": 16.0,
        "l_4_5": 20.0,
        "l_5_6": 22.0,
        "l_6_7": 30.0,
        "d_7_8": 26.0,
        "d_8_9": 15.0,
        "H_gornja": 257.0,
        "H_srednja": 245.0,
        "H_donja": 231.75,
        "sirina_pola": 3.5,
    }


def solve(inp):
    t = {k: np.array(v, dtype=float) for k, v in inp["tacke"].items()}
    T100, T200, T300, T400 = t["100"], t["200"], t["300"], t["400"]
    A, B, C = t["A"], t["B"], t["C"]
    R = float(inp["R"])

    # Korak 1: Glavni elementi kruzne krivine
    NIAB = ni_rad(A, B)
    NIBC = ni_rad(B, C)
    NIBA = (NIAB + np.pi) % (2 * np.pi)
    dAB = dist(A, B)
    dBC = dist(B, C)

    T1 = np.array([A[0] + inp["d_A_1"] * np.sin(NIAB), A[1] + inp["d_A_1"] * np.cos(NIAB)])
    T2 = np.array([A[0] + inp["d_A_2"] * np.sin(NIAB), A[1] + inp["d_A_2"] * np.cos(NIAB)])

    alfa = (NIBC - NIAB) % (2 * np.pi)
    beta = np.pi - alfa
    Tg = R * np.tan(alfa / 2.0)
    Bs = R * (1.0 / np.cos(alfa / 2.0) - 1.0)
    L = R * alfa

    NI_B_O = (NIBA - beta / 2.0) % (2 * np.pi)
    PK = np.array([B[0] + Tg * np.sin(NIBA), B[1] + Tg * np.cos(NIBA)])
    SK = np.array([B[0] + Bs * np.sin(NI_B_O), B[1] + Bs * np.cos(NI_B_O)])
    KK = np.array([B[0] + Tg * np.sin(NIBC), B[1] + Tg * np.cos(NIBC)])
    O = np.array([B[0] + (Bs + R) * np.sin(NI_B_O), B[1] + (Bs + R) * np.cos(NI_B_O)])

    # Korak 2: Tacke na krivini i tangenti
    NIOKK = ni_rad(O, KK)
    NIOSK = ni_rad(O, SK)
    NIOPK = ni_rad(O, PK)

    G = np.array([O[0] + inp["d_O_G"] * np.sin(NIOKK), O[1] + inp["d_O_G"] * np.cos(NIOKK)])
    eps1 = float(np.arcsin(np.clip((inp["d_O_G"] / R) * np.sin(beta), -1.0, 1.0)))
    E = np.array([O[0] + R * np.sin(NIOPK + eps1), O[1] + R * np.cos(NIOPK + eps1)])

    eps2 = inp["l_E_3"] / R
    eps3 = inp["l_4_5"] / R
    eps4 = inp["l_5_6"] / R

    T3 = np.array([O[0] + R * np.sin(NIOPK + eps1 + eps2), O[1] + R * np.cos(NIOPK + eps1 + eps2)])
    T5 = np.array([O[0] + R * np.sin(NIOSK + eps3), O[1] + R * np.cos(NIOSK + eps3)])
    T6 = np.array([O[0] + R * np.sin(NIOSK + eps3 + eps4), O[1] + R * np.cos(NIOSK + eps3 + eps4)])

    # Ispravljeno u odnosu na notebook: duzina od KK ka T7 je (l_4_5 + l_5_6 + l_6_7) - L/2
    ukupno_od_SK = inp["l_4_5"] + inp["l_5_6"] + inp["l_6_7"]
    d_KK_7 = ukupno_od_SK - L / 2.0
    T7 = np.array([KK[0] + d_KK_7 * np.sin(NIBC), KK[1] + d_KK_7 * np.cos(NIBC)])
    T8 = np.array([T7[0] + inp["d_7_8"] * np.sin(NIBC), T7[1] + inp["d_7_8"] * np.cos(NIBC)])
    T9 = np.array([T8[0] + inp["d_8_9"] * np.sin(NIBC), T8[1] + inp["d_8_9"] * np.cos(NIBC)])

    # Korak 3: Trouglovi 200-D-E i 100-H-G (sve ispravljeno da se poklapa sa Excel-om u 0.000000)
    NI200E = ni_rad(T200, E)
    NI200300 = ni_rad(T200, T300)
    NIGE = ni_rad(G, E)

    alfa1 = (NI200E - NI200300) % (2 * np.pi)
    beta1 = (NIGE - (NI200E + np.pi)) % (2 * np.pi)
    gama1 = np.pi - alfa1 - beta1
    d200E = dist(T200, E)
    d200D = (d200E / np.sin(gama1)) * np.sin(beta1)
    dDE = (d200E / np.sin(gama1)) * np.sin(alfa1)
    D = np.array([T200[0] + d200D * np.sin(NI200300), T200[1] + d200D * np.cos(NI200300)])
    D_ctrl = np.array([E[0] + dDE * np.sin(NIGE), E[1] + dDE * np.cos(NIGE)])

    NI100G = ni_rad(T100, G)
    NI100400 = ni_rad(T100, T400)
    alfa2 = (NI100G - NI100400) % (2 * np.pi)
    beta2 = (NIGE - (NI100G + np.pi)) % (2 * np.pi)
    gama2 = np.pi - alfa2 - beta2
    d100G = dist(T100, G)
    d100H = (d100G / np.sin(gama2)) * np.sin(beta2)
    dGH = (d100G / np.sin(gama2)) * np.sin(alfa2)
    H = np.array([T100[0] + d100H * np.sin(NI100400), T100[1] + d100H * np.cos(NI100400)])
    H_ctrl = np.array([G[0] + dGH * np.sin(NIGE), G[1] + dGH * np.cos(NIGE)])

    M = np.array([O[0] + R * np.sin(NIOSK + eps3 / 2.0), O[1] + R * np.cos(NIOSK + eps3 / 2.0)])

    # Korak 4: Poprecni profil i tacke P1-P4 + orijentacije sa M
    dh = inp["H_gornja"] - inp["H_donja"]
    dh1 = inp["H_gornja"] - inp["H_srednja"]
    dh2 = inp["H_srednja"] - inp["H_donja"]
    x_k = 0.25 * dh
    y_k = 0.25 * dh1
    z_k = 0.30 * dh2
    a = inp["sirina_pola"] + x_k
    b = inp["sirina_pola"] + y_k + z_k

    P1 = np.array([O[0] + (R + a) * np.sin(NIOPK + alfa / 2.0), O[1] + (R + a) * np.cos(NIOPK + alfa / 2.0)])
    P2 = np.array([O[0] + (R + a) * np.sin(NIOSK + eps3), O[1] + (R + a) * np.cos(NIOSK + eps3)])
    P3 = np.array([O[0] + (R - b) * np.sin(NIOSK + eps3), O[1] + (R - b) * np.cos(NIOSK + eps3)])
    P4 = np.array([O[0] + (R - b) * np.sin(NIOPK + alfa / 2.0), O[1] + (R - b) * np.cos(NIOPK + alfa / 2.0)])

    # Orijentacije sa M (nula na 200)
    NIM200 = ni_rad(M, T200)
    orij_targets = [("200", T200), ("P2", P2), ("5", T5), ("P3", P3), ("P4", P4), ("SK=4", SK), ("P1", P1)]
    orij_rows = []
    for lbl, pt in orij_targets:
        ang = (ni_rad(M, pt) - NIM200) % (2 * np.pi)
        orij_rows.append({
            "Станица": "M",
            "Визура": lbl,
            "Дужина d [m]": round(dist(M, pt), 2),
            "Дирекциони угао ν": rad_to_dms(ni_rad(M, pt)),
            "Хоризонтални правац (0 на 200)": rad_to_dms(ang),
        })

    # Stacionaze
    l_PK_E = R * eps1
    st_PK = dist(A, PK)
    st_E = st_PK + l_PK_E
    st_3 = st_E + inp["l_E_3"]
    st_4 = st_PK + L / 2.0
    st_5 = st_4 + inp["l_4_5"]
    st_6 = st_5 + inp["l_5_6"]
    st_7 = st_6 + inp["l_6_7"]
    st_8 = st_7 + inp["d_7_8"]
    st_9 = st_8 + inp["d_8_9"]
    stacionaze = {
        "A": 0.0, "1": inp["d_A_1"], "2": inp["d_A_2"], "PK": st_PK,
        "E": st_E, "3": st_3, "SK=4": st_4, "5": st_5, "6": st_6,
        "KK": st_PK + L, "7": st_7, "8": st_8, "9": st_9,
    }

    points = {
        "100": T100, "200": T200, "300": T300, "400": T400, "A": A, "B": B, "C": C,
        "1": T1, "2": T2, "PK": PK, "E": E, "3": T3, "SK=4": SK, "M": M, "5": T5, "6": T6,
        "KK": KK, "7": T7, "8": T8, "9": T9, "O": O, "G": G, "D": D, "H": H,
        "P1": P1, "P2": P2, "P3": P3, "P4": P4,
    }

    # --- Detaljni koraci (Opcija B) ---
    details = {}
    for g_name in ["100", "200", "300", "400", "A", "B", "C"]:
        pt = points[g_name]
        details[g_name] = {
            "naslov": f"Дата тачка {g_name}",
            "tip": "Дата тачка геодетске основе / полигона",
            "dato": [rf"Y_{{{g_name}}} = {pt[0]:.2f}\text{{ m}},\quad X_{{{g_name}}} = {pt[1]:.2f}\text{{ m}}"],
            "parametri": [],
            "rezultat": [rf"{g_name}({pt[0]:.2f},\; {pt[1]:.2f})"],
            "kontrola": [],
            "zavisnosti": [],
        }

    for k_t, d_t in [("1", inp["d_A_1"]), ("2", inp["d_A_2"])]:
        pt = points[k_t]
        details[k_t] = {
            "naslov": f"Осовинска тачка {k_t} (на правцу A–B)",
            "tip": "Тачка на правцу",
            "dato": [rf"A({A[0]:.2f},\; {A[1]:.2f}),\quad B({B[0]:.2f},\; {B[1]:.2f}),\quad d_{{A-{k_t}}} = {d_t:.2f}\text{{ m}}"],
            "parametri": [rf"\nu_A^B = {rad_to_dms_latex(NIAB)}"],
            "rezultat": [
                rf"Y_{k_t} = Y_A + {d_t:.2f}\cdot \sin\nu_A^B = {pt[0]:.2f}\text{{ m}}",
                rf"X_{k_t} = X_A + {d_t:.2f}\cdot \cos\nu_A^B = {pt[1]:.2f}\text{{ m}}",
            ],
            "kontrola": [],
            "zavisnosti": ["A", "B"],
        }

    elem_params = [
        rf"\nu_A^B = {rad_to_dms_latex(NIAB)},\quad \nu_B^C = {rad_to_dms_latex(NIBC)}",
        rf"\alpha = \nu_B^C - \nu_A^B = {rad_to_dms_latex(alfa)},\quad \beta = 180^\circ - \alpha = {rad_to_dms_latex(beta)}",
        rf"T_g = R\cdot \tan(\alpha/2) = {Tg:.2f}\text{{ m}},\quad B_s = R\left(\frac{{1}}{{\cos(\alpha/2)}} - 1\right) = {Bs:.2f}\text{{ m}},\quad L = R\cdot \alpha = {L:.2f}\text{{ m}}",
    ]

    details["PK"] = {
        "naslov": "Почетак кружне кривине (PK)",
        "tip": "Главна тачка кружне кривине",
        "dato": [rf"B({B[0]:.2f},\; {B[1]:.2f}),\quad R = {R:.2f}\text{{ m}}"],
        "parametri": elem_params,
        "rezultat": [
            rf"Y_{{PK}} = Y_B + T_g\cdot \sin\nu_B^A = {PK[0]:.2f}\text{{ m}}",
            rf"X_{{PK}} = X_B + T_g\cdot \cos\nu_B^A = {PK[1]:.2f}\text{{ m}}",
            rf"St_{{PK}} = d_{{A-PK}} = {st_PK:.2f}\text{{ m}}",
        ],
        "kontrola": [rf"d_{{O-PK}} = {dist(O, PK):.3f}\text{{ m}} = R"],
        "zavisnosti": ["A", "B", "C"],
    }

    details["SK=4"] = {
        "naslov": "Средина кружне кривине (SK = 4)",
        "tip": "Главна тачка кружне кривине",
        "dato": [rf"B({B[0]:.2f},\; {B[1]:.2f}),\quad R = {R:.2f}\text{{ m}}"],
        "parametri": elem_params + [rf"\nu_B^O = \nu_B^A - \beta/2 = {rad_to_dms_latex(NI_B_O)}"],
        "rezultat": [
            rf"Y_{{SK}} = Y_B + B_s\cdot \sin\nu_B^O = {SK[0]:.2f}\text{{ m}}",
            rf"X_{{SK}} = X_B + B_s\cdot \cos\nu_B^O = {SK[1]:.2f}\text{{ m}}",
            rf"St_{{SK}} = St_{{PK}} + L/2 = {st_4:.2f}\text{{ m}}",
        ],
        "kontrola": [rf"d_{{O-SK}} = {dist(O, SK):.3f}\text{{ m}} = R"],
        "zavisnosti": ["A", "B", "C"],
    }

    details["KK"] = {
        "naslov": "Крај кружне кривине (KK)",
        "tip": "Главна тачка кружне кривине",
        "dato": [rf"B({B[0]:.2f},\; {B[1]:.2f}),\quad R = {R:.2f}\text{{ m}}"],
        "parametri": elem_params,
        "rezultat": [
            rf"Y_{{KK}} = Y_B + T_g\cdot \sin\nu_B^C = {KK[0]:.2f}\text{{ m}}",
            rf"X_{{KK}} = X_B + T_g\cdot \cos\nu_B^C = {KK[1]:.2f}\text{{ m}}",
        ],
        "kontrola": [rf"d_{{O-KK}} = {dist(O, KK):.3f}\text{{ m}} = R"],
        "zavisnosti": ["A", "B", "C"],
    }

    details["O"] = {
        "naslov": "Центар кружне кривине (O)",
        "tip": "Помоћна тачка (центар)",
        "dato": [rf"B({B[0]:.2f},\; {B[1]:.2f}),\quad R = {R:.2f}\text{{ m}}"],
        "parametri": elem_params + [rf"\nu_B^O = {rad_to_dms_latex(NI_B_O)},\quad B_s + R = {Bs + R:.2f}\text{{ m}}"],
        "rezultat": [
            rf"Y_O = Y_B + (B_s + R)\cdot \sin\nu_B^O = {O[0]:.2f}\text{{ m}}",
            rf"X_O = X_B + (B_s + R)\cdot \cos\nu_B^O = {O[1]:.2f}\text{{ m}}",
        ],
        "kontrola": [rf"d_{{O-PK}} = {dist(O, PK):.3f}\text{{ m}},\quad d_{{O-KK}} = {dist(O, KK):.3f}\text{{ m}}"],
        "zavisnosti": ["A", "B", "C"],
    }

    details["G"] = {
        "naslov": "Тачка G (на полупречнику O–KK)",
        "tip": "Помоћна тачка",
        "dato": [rf"O({O[0]:.2f},\; {O[1]:.2f}),\quad KK({KK[0]:.2f},\; {KK[1]:.2f}),\quad d_{{O-G}} = {inp['d_O_G']:.2f}\text{{ m}}"],
        "parametri": [rf"\nu_O^{{KK}} = {rad_to_dms_latex(NIOKK)}"],
        "rezultat": [
            rf"Y_G = Y_O + {inp['d_O_G']:.2f}\cdot \sin\nu_O^{{KK}} = {G[0]:.2f}\text{{ m}}",
            rf"X_G = X_O + {inp['d_O_G']:.2f}\cdot \cos\nu_O^{{KK}} = {G[1]:.2f}\text{{ m}}",
        ],
        "kontrola": [],
        "zavisnosti": ["O", "KK"],
    }

    details["E"] = {
        "naslov": "Тачка E (на кружном луку)",
        "tip": "Детаљна тачка кривине",
        "dato": [rf"O({O[0]:.2f},\; {O[1]:.2f}),\quad PK({PK[0]:.2f},\; {PK[1]:.2f}),\quad R = {R:.2f}\text{{ m}}"],
        "parametri": [
            rf"\nu_O^{{PK}} = {rad_to_dms_latex(NIOPK)}",
            rf"\varepsilon_1 = \arcsin\left(\frac{{{inp['d_O_G']:.2f}}}{{R}}\cdot \sin\beta\right) = {rad_to_dms_latex(eps1)}",
            rf"l_{{PK-E}} = R\cdot \varepsilon_1 = {l_PK_E:.2f}\text{{ m}}",
        ],
        "rezultat": [
            rf"Y_E = Y_O + R\cdot \sin(\nu_O^{{PK}} + \varepsilon_1) = {E[0]:.2f}\text{{ m}}",
            rf"X_E = X_O + R\cdot \cos(\nu_O^{{PK}} + \varepsilon_1) = {E[1]:.2f}\text{{ m}}",
            rf"St_E = St_{{PK}} + l_{{PK-E}} = {st_E:.2f}\text{{ m}}",
        ],
        "kontrola": [rf"d_{{O-E}} = {dist(O, E):.3f}\text{{ m}} = R"],
        "zavisnosti": ["O", "PK", "G"],
    }

    for k_c, base_ang_lbl, base_ang, add_lbl, add_rad, pt_val, st_val, deps in [
        ("3", r"\nu_O^{PK}", NIOPK, r"\varepsilon_1 + \varepsilon_2", eps1 + eps2, T3, st_3, ["O", "PK", "E"]),
        ("M", r"\nu_O^{SK}", NIOSK, r"\varepsilon_3 / 2", eps3 / 2.0, M, st_4 + inp["l_4_5"] / 2.0, ["O", "SK=4"]),
        ("5", r"\nu_O^{SK}", NIOSK, r"\varepsilon_3", eps3, T5, st_5, ["O", "SK=4"]),
        ("6", r"\nu_O^{SK}", NIOSK, r"\varepsilon_3 + \varepsilon_4", eps3 + eps4, T6, st_6, ["O", "SK=4", "5"]),
    ]:
        details[k_c] = {
            "naslov": f"Тачка {k_c} (на кружном луку)",
            "tip": "Детаљна тачка кривине" if k_c != "M" else "Станична тачка (средина лука 4–5)",
            "dato": [rf"O({O[0]:.2f},\; {O[1]:.2f}),\quad R = {R:.2f}\text{{ m}}"],
            "parametri": [
                rf"{base_ang_lbl} = {rad_to_dms_latex(base_ang)},\quad {add_lbl} = {rad_to_dms_latex(add_rad)}",
            ],
            "rezultat": [
                rf"Y_{{{k_c}}} = Y_O + R\cdot \sin({base_ang_lbl} + {add_lbl}) = {pt_val[0]:.2f}\text{{ m}}",
                rf"X_{{{k_c}}} = X_O + R\cdot \cos({base_ang_lbl} + {add_lbl}) = {pt_val[1]:.2f}\text{{ m}}",
                rf"St_{{{k_c}}} = {st_val:.2f}\text{{ m}}",
            ],
            "kontrola": [rf"d_{{O-{k_c}}} = {dist(O, pt_val):.3f}\text{{ m}} = R"],
            "zavisnosti": deps,
        }

    for k_t, base_nm, base_pt, d_step, pt_val, st_val, deps in [
        ("7", "KK", KK, d_KK_7, T7, st_7, ["KK", "B", "C"]),
        ("8", "7", T7, inp["d_7_8"], T8, st_8, ["7"]),
        ("9", "8", T8, inp["d_8_9"], T9, st_9, ["8"]),
    ]:
        details[k_t] = {
            "naslov": f"Осовинска тачка {k_t} (на излазној тангенти B–C)",
            "tip": "Тачка на правцу",
            "dato": [rf"{base_nm}({base_pt[0]:.2f},\; {base_pt[1]:.2f}),\quad d_{{{base_nm}-{k_t}}} = {d_step:.2f}\text{{ m}}"],
            "parametri": [rf"\nu_B^C = {rad_to_dms_latex(NIBC)}"],
            "rezultat": [
                rf"Y_{k_t} = Y_{{{base_nm}}} + {d_step:.2f}\cdot \sin\nu_B^C = {pt_val[0]:.2f}\text{{ m}}",
                rf"X_{k_t} = X_{{{base_nm}}} + {d_step:.2f}\cdot \cos\nu_B^C = {pt_val[1]:.2f}\text{{ m}}",
                rf"St_{k_t} = {st_val:.2f}\text{{ m}}",
            ],
            "kontrola": [],
            "zavisnosti": deps,
        }

    details["D"] = {
        "naslov": "Пресечна тачка D (троугао 200–D–E)",
        "tip": "Пресецање праваца",
        "dato": [
            rf"200({T200[0]:.2f},\; {T200[1]:.2f}),\quad 300({T300[0]:.2f},\; {T300[1]:.2f}),\quad E({E[0]:.2f},\; {E[1]:.2f}),\quad G({G[0]:.2f},\; {G[1]:.2f})",
        ],
        "parametri": [
            rf"\alpha_1 = \nu_{{200}}^E - \nu_{{200}}^{{300}} = {rad_to_dms_latex(alfa1)},\quad \beta_1 = \nu_G^E - \nu_E^{{200}} = {rad_to_dms_latex(beta1)},\quad \gamma_1 = {rad_to_dms_latex(gama1)}",
            rf"d_{{200-E}} = {d200E:.2f}\text{{ m}},\quad d_{{200-D}} = \frac{{d_{{200-E}}}}{{\sin\gamma_1}}\sin\beta_1 = {d200D:.2f}\text{{ m}}",
        ],
        "rezultat": [
            rf"Y_D = Y_{{200}} + d_{{200-D}}\cdot \sin\nu_{{200}}^{{300}} = {D[0]:.2f}\text{{ m}}",
            rf"X_D = X_{{200}} + d_{{200-D}}\cdot \cos\nu_{{200}}^{{300}} = {D[1]:.2f}\text{{ m}}",
        ],
        "kontrola": [
            rf"Y_D^{{(k)}} = Y_E + d_{{D-E}}\cdot \sin\nu_G^E = {D_ctrl[0]:.2f}\text{{ m}},\quad X_D^{{(k)}} = {D_ctrl[1]:.2f}\text{{ m}}",
        ],
        "zavisnosti": ["200", "300", "E", "G"],
    }

    details["H"] = {
        "naslov": "Пресечна тачка H (троугао 100–H–G)",
        "tip": "Пресецање праваца",
        "dato": [
            rf"100({T100[0]:.2f},\; {T100[1]:.2f}),\quad 400({T400[0]:.2f},\; {T400[1]:.2f}),\quad G({G[0]:.2f},\; {G[1]:.2f}),\quad E({E[0]:.2f},\; {E[1]:.2f})",
        ],
        "parametri": [
            rf"\alpha_2 = \nu_{{100}}^G - \nu_{{100}}^{{400}} = {rad_to_dms_latex(alfa2)},\quad \beta_2 = \nu_G^E - \nu_G^{{100}} = {rad_to_dms_latex(beta2)},\quad \gamma_2 = {rad_to_dms_latex(gama2)}",
            rf"d_{{100-G}} = {d100G:.2f}\text{{ m}},\quad d_{{100-H}} = \frac{{d_{{100-G}}}}{{\sin\gamma_2}}\sin\beta_2 = {d100H:.2f}\text{{ m}}",
        ],
        "rezultat": [
            rf"Y_H = Y_{{100}} + d_{{100-H}}\cdot \sin\nu_{{100}}^{{400}} = {H[0]:.2f}\text{{ m}}",
            rf"X_H = X_{{100}} + d_{{100-H}}\cdot \cos\nu_{{100}}^{{400}} = {H[1]:.2f}\text{{ m}}",
        ],
        "kontrola": [
            rf"Y_H^{{(k)}} = Y_G + d_{{G-H}}\cdot \sin\nu_G^E = {H_ctrl[0]:.2f}\text{{ m}},\quad X_H^{{(k)}} = {H_ctrl[1]:.2f}\text{{ m}}",
        ],
        "zavisnosti": ["100", "400", "G", "E"],
    }

    for p_key, r_lbl, r_val, ang_lbl, ang_val, pt_val in [
        ("P1", "R + a", R + a, r"\nu_O^{PK} + \alpha/2", NIOPK + alfa / 2.0, P1),
        ("P2", "R + a", R + a, r"\nu_O^{SK} + \varepsilon_3", NIOSK + eps3, P2),
        ("P3", "R - b", R - b, r"\nu_O^{SK} + \varepsilon_3", NIOSK + eps3, P3),
        ("P4", "R - b", R - b, r"\nu_O^{PK} + \alpha/2", NIOPK + alfa / 2.0, P4),
    ]:
        details[p_key] = {
            "naslov": f"Тачка попречног профила {p_key}",
            "tip": "Тачка насипа / усека (P1–P4)",
            "dato": [
                rf"O({O[0]:.2f},\; {O[1]:.2f}),\quad R = {R:.2f}\text{{ m}}",
                rf"\Delta h = {dh:.2f}\text{{ m}},\quad a = {a:.4f}\text{{ m}},\quad b = {b:.4f}\text{{ m}}",
            ],
            "parametri": [
                rf"{r_lbl} = {r_val:.4f}\text{{ m}},\quad {ang_lbl} = {rad_to_dms_latex(ang_val)}",
            ],
            "rezultat": [
                rf"Y_{{{p_key}}} = Y_O + ({r_lbl})\cdot \sin({ang_lbl}) = {pt_val[0]:.2f}\text{{ m}}",
                rf"X_{{{p_key}}} = X_O + ({r_lbl})\cdot \cos({ang_lbl}) = {pt_val[1]:.2f}\text{{ m}}",
            ],
            "kontrola": [],
            "zavisnosti": ["O", "SK=4", "5"],
        }

    # Zbirna tabela tacaka
    order = ["1", "2", "PK", "E", "3", "SK=4", "M", "5", "6", "KK", "7", "8", "9", "O", "G", "D", "H", "P1", "P2", "P3", "P4"]
    rows = []
    for k in order:
        pt = points[k]
        rows.append({
            "Тачка": k,
            "Y [m]": round(float(pt[0]), 2),
            "X [m]": round(float(pt[1]), 2),
            "Стационажа [m]": f"{stacionaze[k]:.2f}" if k in stacionaze else "—",
        })

    return {
        "points": points,
        "details": details,
        "table": pd.DataFrame(rows),
        "orientations": pd.DataFrame(orij_rows),
        "summary": {
            "R": R,
            "alfa": rad_to_dms(alfa),
            "Tg": Tg,
            "Bs": Bs,
            "L": L,
            "a": a,
            "b": b,
        },
        "arc_meta": {"O": O, "R": R, "ang_start": NIOPK, "ang_end": NIOKK},
        "order_select": list(points.keys()),
    }


def make_figure(res):
    pts = res["points"]
    arc = res["arc_meta"]
    fig = go.Figure()

    # Tangente A-B-C
    fig.add_trace(go.Scatter(
        x=[pts["A"][0], pts["B"][0], pts["C"][0]],
        y=[pts["A"][1], pts["B"][1], pts["C"][1]],
        mode="lines", name="Тангенте A–B–C",
        line=dict(color=PALETTE["slate"], width=1.8, dash="dash"),
        hoverinfo="skip",
    ))

    # Mreza 200-300, 100-400, G-E-D
    for a, b in [("200", "300"), ("100", "400"), ("G", "D")]:
        fig.add_trace(go.Scatter(
            x=[pts[a][0], pts[b][0]], y=[pts[a][1], pts[b][1]],
            mode="lines", line=dict(color="#94A3B8", width=1.3, dash="dot"),
            showlegend=False, hoverinfo="skip",
        ))

    # Kruzni luk PK -> KK
    ang1, ang2 = arc["ang_start"], arc["ang_end"]
    span = (ang2 - ang1) % (2 * np.pi)
    thetas = ang1 + np.linspace(0, span, 120)
    O, R = arc["O"], arc["R"]
    fig.add_trace(go.Scatter(
        x=O[0] + R * np.sin(thetas),
        y=O[1] + R * np.cos(thetas),
        mode="lines", name="Кружна кривина (PK–KK)",
        line=dict(color=PALETTE["teal"], width=3.0),
        hoverinfo="skip",
    ))

    # Kontura P1-P2-P3-P4
    poly_p = ["P1", "P2", "P3", "P4", "P1"]
    fig.add_trace(go.Scatter(
        x=[pts[k][0] for k in poly_p], y=[pts[k][1] for k in poly_p],
        mode="lines", name="Зона P1–P4",
        fill="toself", fillcolor="rgba(197, 48, 48, 0.10)",
        line=dict(color=PALETTE["crimson"], width=1.8),
        hoverinfo="skip",
    ))

    # Poluprecnici O-PK i O-KK
    for k in ["PK", "KK"]:
        fig.add_trace(go.Scatter(
            x=[O[0], pts[k][0]], y=[O[1], pts[k][1]],
            mode="lines", line=dict(color="#CBD5E1", width=1.2, dash="dashdot"),
            showlegend=False, hoverinfo="skip",
        ))

    add_clickable_points(fig, pts, ["100", "200", "300", "400", "A", "B", "C"],
                         "Дате тачке", PALETTE["navy"], symbol="triangle-up", size=11, textpos="top left")
    add_clickable_points(fig, pts, ["O", "G", "D", "H", "M"],
                         "Помоћне / пресечне тачке", PALETTE["amber"], symbol="diamond", size=9, textpos="bottom right")
    add_clickable_points(fig, pts, ["1", "2", "PK", "E", "3", "SK=4", "5", "6", "KK", "7", "8", "9"],
                         "Осовинске тачке", PALETTE["teal"], symbol="circle", size=10, textpos="top right")
    add_clickable_points(fig, pts, ["P1", "P2", "P3", "P4"],
                         "Тачке попречног профила (P1–P4)", PALETTE["crimson"], symbol="square", size=8, textpos="bottom left")

    fig.update_layout(**base_planimetric_layout("Вежба 2 — Хоризонтална кружна кривина и обележавање"))
    return fig
