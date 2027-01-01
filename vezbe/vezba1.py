import copy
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
            "A": [10303.02, 16426.02],
            "B": [10301.02, 16213.02],
            "C": [10409.09, 16313.71],
            "D": [10249.82, 16302.60],
            "E": [10349.11, 16311.02],
            "F": [10351.16, 16207.35],
            "G": [10338.56, 16414.67],
        },
        "st_A": 806.22,
        "st_P": 870.40,
        "st_P2": 986.50,
        "d_P_Pp": 6.50,
        "d_Pp_P1": 37.00,
        "d_Ppp_P3": 42.00,
        "d_P2_P3": 48.70,
        "d_osovina_obj": 26.00,
        "d_dubina_obj": 22.50,
        "d_polusirina": 10.00,
        "HG": 370.16,
        "dH_GP": 16.07,
        "i_PP2": -2.10,
        "i_P2P3": 1.75,
        "i_P3O": 1.90,
        "i_O2_7": 1.00,
        "i_O1_5": 1.10,
    }


def solve(inp):
    t = {k: np.array(v, dtype=float) for k, v in inp["tacke"].items()}
    A, B, C, D, E, F, G = t["A"], t["B"], t["C"], t["D"], t["E"], t["F"], t["G"]

    st_A, st_P, st_P2 = inp["st_A"], inp["st_P"], inp["st_P2"]
    d_P_Pp = inp["d_P_Pp"]
    d_Pp_P1 = inp["d_Pp_P1"]
    d_Ppp_P3 = inp["d_Ppp_P3"]
    d_P2_P3 = inp["d_P2_P3"]
    d_obj = inp["d_osovina_obj"]
    d_dub = inp["d_dubina_obj"]
    d_pol = inp["d_polusirina"]

    # Korak 1: Linija A-B
    NiAB = ni_rad(A, B)
    NiBA = (NiAB + np.pi) % (2 * np.pi)
    dAB = dist(A, B)

    d_AP = st_P - st_A
    d_AP2 = st_P2 - st_A
    d_BP = dAB - d_AP
    d_BP2 = dAB - d_AP2
    d_APp = d_AP + d_P_Pp

    P = np.array([A[0] + d_AP * np.sin(NiAB), A[1] + d_AP * np.cos(NiAB)])
    P_ctrl = np.array([B[0] + d_BP * np.sin(NiBA), B[1] + d_BP * np.cos(NiBA)])

    P2 = np.array([A[0] + d_AP2 * np.sin(NiAB), A[1] + d_AP2 * np.cos(NiAB)])
    P2_ctrl = np.array([B[0] + d_BP2 * np.sin(NiBA), B[1] + d_BP2 * np.cos(NiBA)])

    Pp = np.array([P[0] + d_P_Pp * np.sin(NiAB), P[1] + d_P_Pp * np.cos(NiAB)])
    Pp_ctrl = np.array([A[0] + d_APp * np.sin(NiAB), A[1] + d_APp * np.cos(NiAB)])

    # Pomocna tacka P'' na liniji A-B
    d_P2_Ppp = float(np.sqrt(max(d_P2_P3**2 - d_Ppp_P3**2, 1e-9)))
    d_APpp = d_AP2 - d_P2_Ppp
    d_BPpp = d_BP2 + d_P2_Ppp
    Ppp = np.array([A[0] + d_APpp * np.sin(NiAB), A[1] + d_APpp * np.cos(NiAB)])
    Ppp_ctrl = np.array([B[0] + d_BPpp * np.sin(NiBA), B[1] + d_BPpp * np.cos(NiBA)])

    # Korak 2: Osovina P1 - P3
    d_P_P1 = float(np.hypot(d_P_Pp, d_Pp_P1))
    gamma = float(np.arcsin(np.clip(d_Pp_P1 / d_P_P1, -1.0, 1.0)))
    theta = float(np.arcsin(np.clip(d_Ppp_P3 / d_P2_P3, -1.0, 1.0)))

    Ni_perp_AB = (NiAB - np.pi / 2) % (2 * np.pi)
    P1 = np.array([Pp[0] + d_Pp_P1 * np.sin(Ni_perp_AB), Pp[1] + d_Pp_P1 * np.cos(Ni_perp_AB)])
    P1_ctrl = np.array([P[0] + d_P_P1 * np.sin(NiAB - gamma), P[1] + d_P_P1 * np.cos(NiAB - gamma)])

    P3 = np.array([Ppp[0] + d_Ppp_P3 * np.sin(Ni_perp_AB), Ppp[1] + d_Ppp_P3 * np.cos(Ni_perp_AB)])
    P3_ctrl = np.array([P2[0] + d_P2_P3 * np.sin(NiAB - (np.pi - theta)), P2[1] + d_P2_P3 * np.cos(NiAB - (np.pi - theta))])

    NiPP = ni_rad(P1, P3)
    NiPP_inv = (NiPP + np.pi) % (2 * np.pi)
    dPP = dist(P1, P3)
    Ni_perp_PP = (NiPP - np.pi / 2) % (2 * np.pi)

    O1 = np.array([P1[0] + (dPP / 4) * np.sin(NiPP), P1[1] + (dPP / 4) * np.cos(NiPP)])
    O1_ctrl = np.array([P3[0] + (3 * dPP / 4) * np.sin(NiPP_inv), P3[1] + (3 * dPP / 4) * np.cos(NiPP_inv)])

    M = np.array([P1[0] + (dPP / 2) * np.sin(NiPP), P1[1] + (dPP / 2) * np.cos(NiPP)])
    M_ctrl = np.array([P3[0] + (dPP / 2) * np.sin(NiPP_inv), P3[1] + (dPP / 2) * np.cos(NiPP_inv)])

    O2 = np.array([P1[0] + (3 * dPP / 4) * np.sin(NiPP), P1[1] + (3 * dPP / 4) * np.cos(NiPP)])
    O2_ctrl = np.array([P3[0] + (dPP / 4) * np.sin(NiPP_inv), P3[1] + (dPP / 4) * np.cos(NiPP_inv)])

    # Korak 3: Tacke objekta (5, 6, 7 i 1, 2, 3, 4)
    d_diag_5 = float(np.hypot(dPP / 4, d_obj))
    alfa_obj = float(np.arcsin(np.clip(d_obj / d_diag_5, -1.0, 1.0)))

    t5 = np.array([O1[0] + d_obj * np.sin(Ni_perp_PP), O1[1] + d_obj * np.cos(Ni_perp_PP)])
    t5_ctrl = np.array([P1[0] + d_diag_5 * np.sin(NiPP - alfa_obj), P1[1] + d_diag_5 * np.cos(NiPP - alfa_obj)])

    t6 = np.array([M[0] + d_obj * np.sin(Ni_perp_PP), M[1] + d_obj * np.cos(Ni_perp_PP)])
    t6_ctrl = np.array([O1[0] + d_diag_5 * np.sin(NiPP - alfa_obj), O1[1] + d_diag_5 * np.cos(NiPP - alfa_obj)])

    t7 = np.array([O2[0] + d_obj * np.sin(Ni_perp_PP), O2[1] + d_obj * np.cos(Ni_perp_PP)])
    t7_ctrl = np.array([P3[0] + d_diag_5 * np.sin(NiPP_inv + alfa_obj), P3[1] + d_diag_5 * np.cos(NiPP_inv + alfa_obj)])

    # Pomocne tacke 5', 6', 7'
    t5p = np.array([t5[0] + d_dub * np.sin(Ni_perp_PP), t5[1] + d_dub * np.cos(Ni_perp_PP)])
    t6p = np.array([t6[0] + d_dub * np.sin(Ni_perp_PP), t6[1] + d_dub * np.cos(Ni_perp_PP)])
    t7p = np.array([t7[0] + d_dub * np.sin(Ni_perp_PP), t7[1] + d_dub * np.cos(Ni_perp_PP)])

    d_5_4 = float(np.hypot(d_pol, d_dub))
    delta = float(np.arcsin(np.clip(d_pol / d_5_4, -1.0, 1.0)))
    d_6p_2 = dPP / 4 - d_pol
    d_6_2 = float(np.hypot(d_6p_2, d_dub))
    omega = float(np.arcsin(np.clip(d_6p_2 / d_6_2, -1.0, 1.0)))

    t4 = np.array([t5p[0] + d_pol * np.sin(NiPP_inv), t5p[1] + d_pol * np.cos(NiPP_inv)])
    t4_ctrl = np.array([t5[0] + d_5_4 * np.sin(Ni_perp_PP - delta), t5[1] + d_5_4 * np.cos(Ni_perp_PP - delta)])

    t3 = np.array([t5p[0] + d_pol * np.sin(NiPP), t5p[1] + d_pol * np.cos(NiPP)])
    t3_ctrl = np.array([t5[0] + d_5_4 * np.sin(Ni_perp_PP + delta), t5[1] + d_5_4 * np.cos(Ni_perp_PP + delta)])

    t2 = np.array([t7p[0] + d_pol * np.sin(NiPP_inv), t7p[1] + d_pol * np.cos(NiPP_inv)])
    t2_ctrl = np.array([t6[0] + d_6_2 * np.sin(Ni_perp_PP + omega), t6[1] + d_6_2 * np.cos(Ni_perp_PP + omega)])

    t1 = np.array([t7p[0] + d_pol * np.sin(NiPP), t7p[1] + d_pol * np.cos(NiPP)])
    t1_ctrl = np.array([t7[0] + d_5_4 * np.sin(Ni_perp_PP + delta), t7[1] + d_5_4 * np.cos(Ni_perp_PP + delta)])

    # Korak 4: Visine
    HG = inp["HG"]
    HP = HG - inp["dH_GP"]
    HP2 = HP + (inp["i_PP2"] / 100.0) * (st_P2 - st_P)
    HP3 = HP2 + (inp["i_P2P3"] / 100.0) * d_P2_P3
    HO2 = HP3 + (inp["i_P3O"] / 100.0) * (dPP / 4)
    HO1 = HP3 + (inp["i_P3O"] / 100.0) * (3 * dPP / 4)
    H7 = HO2 + (inp["i_O2_7"] / 100.0) * d_obj
    H5 = HO1 + (inp["i_O1_5"] / 100.0) * d_obj

    points = {
        "A": A, "B": B, "C": C, "D": D, "E": E, "F": F, "G": G,
        "P": P, "P'": Pp, "P''": Ppp, "P2": P2,
        "P1": P1, "P3": P3, "O1": O1, "M": M, "O2": O2,
        "5": t5, "6": t6, "7": t7, "4": t4, "3": t3, "2": t2, "1": t1,
    }
    heights = {
        "G": HG, "P": HP, "P2": HP2, "P3": HP3, "O1": HO1, "O2": HO2, "5": H5, "7": H7
    }

    # --- Detaljni koraci za svaku tacku (Opcija B) ---
    details = {}

    # Date tacke
    for g_name in ["A", "B", "C", "D", "E", "F", "G"]:
        pt = points[g_name]
        extra = [rf"H_G = {HG:.2f}\text{{ m}}"] if g_name == "G" else []
        details[g_name] = {
            "naslov": f"Дата тачка {g_name}",
            "tip": "Дата тачка геодетске основе",
            "dato": [
                rf"Y_{{{g_name}}} = {pt[0]:.2f}\text{{ m}}",
                rf"X_{{{g_name}}} = {pt[1]:.2f}\text{{ m}}",
            ] + extra,
            "parametri": [],
            "rezultat": [rf"{g_name}({pt[0]:.2f},\; {pt[1]:.2f})"],
            "kontrola": [],
            "zavisnosti": [],
        }

    details["P"] = {
        "naslov": "Тачка P (на линији A–B)",
        "tip": "Срачуната осовинска тачка",
        "dato": [
            rf"A({A[0]:.2f},\; {A[1]:.2f}),\quad B({B[0]:.2f},\; {B[1]:.2f})",
            rf"St_A = {st_A:.2f}\text{{ m}},\quad St_P = {st_P:.2f}\text{{ m}}",
            rf"H_G = {HG:.2f}\text{{ m}},\quad \Delta H_{{G-P}} = -{inp['dH_GP']:.2f}\text{{ m}}",
        ],
        "parametri": [
            rf"\nu_A^B = \arctan\frac{{Y_B - Y_A}}{{X_B - X_A}} = {rad_to_dms_latex(NiAB)}",
            rf"d_{{A-P}} = St_P - St_A = {st_P:.2f} - {st_A:.2f} = {d_AP:.2f}\text{{ m}}",
        ],
        "rezultat": [
            rf"Y_P = Y_A + d_{{A-P}}\cdot \sin\nu_A^B = {A[0]:.2f} + {d_AP:.2f}\cdot \sin({rad_to_dms_latex(NiAB)}) = {P[0]:.2f}\text{{ m}}",
            rf"X_P = X_A + d_{{A-P}}\cdot \cos\nu_A^B = {A[1]:.2f} + {d_AP:.2f}\cdot \cos({rad_to_dms_latex(NiAB)}) = {P[1]:.2f}\text{{ m}}",
            rf"H_P = H_G - {inp['dH_GP']:.2f} = {HP:.2f}\text{{ m}}",
        ],
        "kontrola": [
            rf"d_{{B-P}} = d_{{A-B}} - d_{{A-P}} = {dAB:.2f} - {d_AP:.2f} = {d_BP:.2f}\text{{ m}}",
            rf"Y_P^{{(k)}} = Y_B + d_{{B-P}}\cdot \sin\nu_B^A = {P_ctrl[0]:.2f}\text{{ m}},\quad X_P^{{(k)}} = {P_ctrl[1]:.2f}\text{{ m}}",
        ],
        "zavisnosti": ["A", "B", "G"],
    }

    details["P2"] = {
        "naslov": "Тачка P2 (на линији A–B)",
        "tip": "Срачуната осовинска тачка",
        "dato": [
            rf"A({A[0]:.2f},\; {A[1]:.2f}),\quad B({B[0]:.2f},\; {B[1]:.2f})",
            rf"St_A = {st_A:.2f}\text{{ m}},\quad St_{{P2}} = {st_P2:.2f}\text{{ m}},\quad i_{{P-P2}} = {inp['i_PP2']:.2f}\%",
        ],
        "parametri": [
            rf"\nu_A^B = {rad_to_dms_latex(NiAB)}",
            rf"d_{{A-P2}} = St_{{P2}} - St_A = {d_AP2:.2f}\text{{ m}}",
            rf"d_{{P-P2}} = St_{{P2}} - St_P = {st_P2 - st_P:.2f}\text{{ m}}",
        ],
        "rezultat": [
            rf"Y_{{P2}} = Y_A + d_{{A-P2}}\cdot \sin\nu_A^B = {P2[0]:.2f}\text{{ m}}",
            rf"X_{{P2}} = X_A + d_{{A-P2}}\cdot \cos\nu_A^B = {P2[1]:.2f}\text{{ m}}",
            rf"H_{{P2}} = H_P + \frac{{{inp['i_PP2']:.2f}}}{{100}}\cdot {st_P2 - st_P:.2f} = {HP2:.2f}\text{{ m}}",
        ],
        "kontrola": [
            rf"Y_{{P2}}^{{(k)}} = Y_B + d_{{B-P2}}\cdot \sin\nu_B^A = {P2_ctrl[0]:.2f}\text{{ m}},\quad X_{{P2}}^{{(k)}} = {P2_ctrl[1]:.2f}\text{{ m}}",
        ],
        "zavisnosti": ["A", "B", "P"],
    }

    details["P'"] = {
        "naslov": "Помоћна тачка P' (на линији A–B)",
        "tip": "Помоћна тачка",
        "dato": [
            rf"P({P[0]:.2f},\; {P[1]:.2f})\text{{ (срачунато)}},\quad d_{{P-P'}} = {d_P_Pp:.2f}\text{{ m}}",
        ],
        "parametri": [
            rf"\nu_A^B = {rad_to_dms_latex(NiAB)},\quad d_{{A-P'}} = d_{{A-P}} + d_{{P-P'}} = {d_APp:.2f}\text{{ m}}",
        ],
        "rezultat": [
            rf"Y_{{P'}} = Y_P + d_{{P-P'}}\cdot \sin\nu_A^B = {Pp[0]:.2f}\text{{ m}}",
            rf"X_{{P'}} = X_P + d_{{P-P'}}\cdot \cos\nu_A^B = {Pp[1]:.2f}\text{{ m}}",
        ],
        "kontrola": [
            rf"Y_{{P'}}^{{(k)}} = Y_A + d_{{A-P'}}\cdot \sin\nu_A^B = {Pp_ctrl[0]:.2f}\text{{ m}},\quad X_{{P'}}^{{(k)}} = {Pp_ctrl[1]:.2f}\text{{ m}}",
        ],
        "zavisnosti": ["P", "A"],
    }

    details["P''"] = {
        "naslov": "Помоћна тачка P'' (подножје нормале из P3 на A–B)",
        "tip": "Помоћна тачка",
        "dato": [
            rf"A({A[0]:.2f},\; {A[1]:.2f}),\quad B({B[0]:.2f},\; {B[1]:.2f})",
            rf"d_{{P2-P3}} = {d_P2_P3:.2f}\text{{ m}},\quad d_{{P''-P3}} = {d_Ppp_P3:.2f}\text{{ m}}",
        ],
        "parametri": [
            rf"d_{{P2-P''}} = \sqrt{{d_{{P2-P3}}^2 - d_{{P''-P3}}^2}} = \sqrt{{{d_P2_P3:.2f}^2 - {d_Ppp_P3:.2f}^2}} = {d_P2_Ppp:.2f}\text{{ m}}",
            rf"d_{{A-P''}} = d_{{A-P2}} - d_{{P2-P''}} = {d_APpp:.2f}\text{{ m}},\quad d_{{B-P''}} = d_{{B-P2}} + d_{{P2-P''}} = {d_BPpp:.2f}\text{{ m}}",
        ],
        "rezultat": [
            rf"Y_{{P''}} = Y_A + d_{{A-P''}}\cdot \sin\nu_A^B = {Ppp[0]:.2f}\text{{ m}}",
            rf"X_{{P''}} = X_A + d_{{A-P''}}\cdot \cos\nu_A^B = {Ppp[1]:.2f}\text{{ m}}",
        ],
        "kontrola": [
            rf"Y_{{P''}}^{{(k)}} = Y_B + d_{{B-P''}}\cdot \sin\nu_B^A = {Ppp_ctrl[0]:.2f}\text{{ m}},\quad X_{{P''}}^{{(k)}} = {Ppp_ctrl[1]:.2f}\text{{ m}}",
        ],
        "zavisnosti": ["A", "B", "P2"],
    }

    details["P1"] = {
        "naslov": "Тачка P1 (почетак осовине P1–P3)",
        "tip": "Срачуната осовинска тачка",
        "dato": [
            rf"P'({Pp[0]:.2f},\; {Pp[1]:.2f})\text{{ (срачунато)}},\quad d_{{P'-P1}} = {d_Pp_P1:.2f}\text{{ m}}",
        ],
        "parametri": [
            rf"\nu_{{P'}}^{{P1}} = \nu_A^B - 90^\circ = {rad_to_dms_latex(Ni_perp_AB)}",
            rf"d_{{P-P1}} = \sqrt{{{d_P_Pp:.2f}^2 + {d_Pp_P1:.2f}^2}} = {d_P_P1:.2f}\text{{ m}},\quad \gamma = \arcsin\frac{{{d_Pp_P1:.2f}}}{{{d_P_P1:.2f}}} = {rad_to_dms_latex(gamma)}",
        ],
        "rezultat": [
            rf"Y_{{P1}} = Y_{{P'}} + d_{{P'-P1}}\cdot \sin(\nu_A^B - 90^\circ) = {P1[0]:.2f}\text{{ m}}",
            rf"X_{{P1}} = X_{{P'}} + d_{{P'-P1}}\cdot \cos(\nu_A^B - 90^\circ) = {P1[1]:.2f}\text{{ m}}",
        ],
        "kontrola": [
            rf"Y_{{P1}}^{{(k)}} = Y_P + d_{{P-P1}}\cdot \sin(\nu_A^B - \gamma) = {P1_ctrl[0]:.2f}\text{{ m}},\quad X_{{P1}}^{{(k)}} = {P1_ctrl[1]:.2f}\text{{ m}}",
        ],
        "zavisnosti": ["P'", "P"],
    }

    details["P3"] = {
        "naslov": "Тачка P3 (крај осовине P1–P3)",
        "tip": "Срачуната осовинска тачка",
        "dato": [
            rf"P''({Ppp[0]:.2f},\; {Ppp[1]:.2f})\text{{ (срачунато)}},\quad d_{{P''-P3}} = {d_Ppp_P3:.2f}\text{{ m}}",
            rf"H_{{P2}} = {HP2:.2f}\text{{ m}},\quad d_{{P2-P3}} = {d_P2_P3:.2f}\text{{ m}},\quad i_{{P2-P3}} = {inp['i_P2P3']:.2f}\%",
        ],
        "parametri": [
            rf"\nu_{{P''}}^{{P3}} = \nu_A^B - 90^\circ = {rad_to_dms_latex(Ni_perp_AB)}",
            rf"\theta = \arcsin\frac{{{d_Ppp_P3:.2f}}}{{{d_P2_P3:.2f}}} = {rad_to_dms_latex(theta)}",
        ],
        "rezultat": [
            rf"Y_{{P3}} = Y_{{P''}} + d_{{P''-P3}}\cdot \sin(\nu_A^B - 90^\circ) = {P3[0]:.2f}\text{{ m}}",
            rf"X_{{P3}} = X_{{P''}} + d_{{P''-P3}}\cdot \cos(\nu_A^B - 90^\circ) = {P3[1]:.2f}\text{{ m}}",
            rf"H_{{P3}} = H_{{P2}} + \frac{{{inp['i_P2P3']:.2f}}}{{100}}\cdot {d_P2_P3:.2f} = {HP3:.2f}\text{{ m}}",
        ],
        "kontrola": [
            rf"Y_{{P3}}^{{(k)}} = Y_{{P2}} + d_{{P2-P3}}\cdot \sin(\nu_A^B - (180^\circ - \theta)) = {P3_ctrl[0]:.2f}\text{{ m}},\quad X_{{P3}}^{{(k)}} = {P3_ctrl[1]:.2f}\text{{ m}}",
        ],
        "zavisnosti": ["P''", "P2"],
    }

    for pt_key, frac, inv_frac, pt_val, pt_c, h_val, h_mult in [
        ("O1", "1/4", "3/4", O1, O1_ctrl, HO1, "3/4"),
        ("M", "1/2", "1/2", M, M_ctrl, None, None),
        ("O2", "3/4", "1/4", O2, O2_ctrl, HO2, "1/4"),
    ]:
        f_num = {"1/4": 0.25, "1/2": 0.5, "3/4": 0.75}[frac]
        rez = [
            rf"Y_{{{pt_key}}} = Y_{{P1}} + {frac}\cdot d_{{P1-P3}}\cdot \sin\nu_{{P1}}^{{P3}} = {pt_val[0]:.2f}\text{{ m}}",
            rf"X_{{{pt_key}}} = X_{{P1}} + {frac}\cdot d_{{P1-P3}}\cdot \cos\nu_{{P1}}^{{P3}} = {pt_val[1]:.2f}\text{{ m}}",
        ]
        if h_val is not None:
            rez.append(rf"H_{{{pt_key}}} = H_{{P3}} + \frac{{{inp['i_P3O']:.2f}}}{{100}}\cdot ({h_mult}\cdot d_{{P1-P3}}) = {h_val:.2f}\text{{ m}}")
        details[pt_key] = {
            "naslov": f"Тачка {pt_key} (на осовини P1–P3)",
            "tip": "Срачуната осовинска тачка",
            "dato": [
                rf"P1({P1[0]:.2f},\; {P1[1]:.2f}),\quad P3({P3[0]:.2f},\; {P3[1]:.2f})\text{{ (срачунато)}}",
            ],
            "parametri": [
                rf"\nu_{{P1}}^{{P3}} = {rad_to_dms_latex(NiPP)},\quad d_{{P1-P3}} = {dPP:.2f}\text{{ m}}",
                rf"d_{{P1-{pt_key}}} = {frac}\cdot d_{{P1-P3}} = {f_num * dPP:.2f}\text{{ m}}",
            ],
            "rezultat": rez,
            "kontrola": [
                rf"Y_{{{pt_key}}}^{{(k)}} = Y_{{P3}} + {inv_frac}\cdot d_{{P1-P3}}\cdot \sin\nu_{{P3}}^{{P1}} = {pt_c[0]:.2f}\text{{ m}},\quad X_{{{pt_key}}}^{{(k)}} = {pt_c[1]:.2f}\text{{ m}}",
            ],
            "zavisnosti": ["P1", "P3"],
        }

    # Tacke objekta 5, 6, 7
    for pt_key, base_name, base_pt, pt_val, pt_c, ctrl_from, h_info in [
        ("5", "O1", O1, t5, t5_ctrl, "P1", (HO1, inp["i_O1_5"], H5)),
        ("6", "M", M, t6, t6_ctrl, "O1", None),
        ("7", "O2", O2, t7, t7_ctrl, "P3", (HO2, inp["i_O2_7"], H7)),
    ]:
        rez = [
            rf"Y_{pt_key} = Y_{{{base_name}}} + {d_obj:.2f}\cdot \sin(\nu_{{P1}}^{{P3}} - 90^\circ) = {pt_val[0]:.2f}\text{{ m}}",
            rf"X_{pt_key} = X_{{{base_name}}} + {d_obj:.2f}\cdot \cos(\nu_{{P1}}^{{P3}} - 90^\circ) = {pt_val[1]:.2f}\text{{ m}}",
        ]
        if h_info is not None:
            hb, islope, hres = h_info
            rez.append(rf"H_{pt_key} = H_{{{base_name}}} + \frac{{{islope:.2f}}}{{100}}\cdot {d_obj:.2f} = {hres:.2f}\text{{ m}}")
        details[pt_key] = {
            "naslov": f"Тачка објекта {pt_key}",
            "tip": "Тачка објекта",
            "dato": [
                rf"{base_name}({base_pt[0]:.2f},\; {base_pt[1]:.2f})\text{{ (срачунато)}},\quad d_{{{base_name}-{pt_key}}} = {d_obj:.2f}\text{{ m}}",
            ],
            "parametri": [
                rf"\nu_{{P1}}^{{P3}} - 90^\circ = {rad_to_dms_latex(Ni_perp_PP)}",
                rf"d_{{{ctrl_from}-{pt_key}}} = \sqrt{{(d_{{P1-P3}}/4)^2 + {d_obj:.2f}^2}} = {d_diag_5:.2f}\text{{ m}},\quad \alpha = {rad_to_dms_latex(alfa_obj)}",
            ],
            "rezultat": rez,
            "kontrola": [
                rf"Y_{pt_key}^{{(k)}} = {pt_c[0]:.2f}\text{{ m}},\quad X_{pt_key}^{{(k)}} = {pt_c[1]:.2f}\text{{ m}}\text{{ (преко тачке {ctrl_from})}}",
            ],
            "zavisnosti": [base_name, ctrl_from],
        }

    # Tacke objekta 4, 3, 2, 1
    for pt_key, ref_name, ref_pt, aux_pt, dir_label, dir_ang, pt_val, pt_c, ctrl_ref in [
        ("4", "5", t5, t5p, r"\nu_{P3}^{P1}", NiPP_inv, t4, t4_ctrl, "5"),
        ("3", "5", t5, t5p, r"\nu_{P1}^{P3}", NiPP, t3, t3_ctrl, "5"),
        ("2", "7", t7, t7p, r"\nu_{P3}^{P1}", NiPP_inv, t2, t2_ctrl, "6"),
        ("1", "7", t7, t7p, r"\nu_{P1}^{P3}", NiPP, t1, t1_ctrl, "7"),
    ]:
        details[pt_key] = {
            "naslov": f"Тачка објекта {pt_key}",
            "tip": "Тачка објекта",
            "dato": [
                rf"{ref_name}({ref_pt[0]:.2f},\; {ref_pt[1]:.2f})\text{{ (срачунато)}},\quad d_{{\perp}} = {d_dub:.2f}\text{{ m}},\quad d_{{\parallel}} = {d_pol:.2f}\text{{ m}}",
            ],
            "parametri": [
                rf"\nu_{{P1}}^{{P3}} - 90^\circ = {rad_to_dms_latex(Ni_perp_PP)},\quad {dir_label} = {rad_to_dms_latex(dir_ang)}",
                rf"{ref_name}'({aux_pt[0]:.2f},\; {aux_pt[1]:.2f})",
            ],
            "rezultat": [
                rf"Y_{pt_key} = Y_{{{ref_name}'}} + {d_pol:.2f}\cdot \sin({dir_label}) = {pt_val[0]:.2f}\text{{ m}}",
                rf"X_{pt_key} = X_{{{ref_name}'}} + {d_pol:.2f}\cdot \cos({dir_label}) = {pt_val[1]:.2f}\text{{ m}}",
            ],
            "kontrola": [
                rf"Y_{pt_key}^{{(k)}} = {pt_c[0]:.2f}\text{{ m}},\quad X_{pt_key}^{{(k)}} = {pt_c[1]:.2f}\text{{ m}}\text{{ (дијагонална контрола са тачке {ctrl_ref})}}",
            ],
            "zavisnosti": [ref_name, "P1", "P3"] if ctrl_ref == ref_name else [ref_name, ctrl_ref, "P1", "P3"],
        }

    # Zbirna tabela za prikaz ispod slike
    order = ["P", "P'", "P''", "P2", "P1", "O1", "M", "O2", "P3", "5", "6", "7", "4", "3", "2", "1"]
    rows = []
    for k in order:
        pt = points[k]
        rows.append({
            "Тачка": k,
            "Y [m]": round(float(pt[0]), 2),
            "X [m]": round(float(pt[1]), 2),
            "H [m]": f"{heights[k]:.2f}" if k in heights else "—",
        })

    return {
        "points": points,
        "heights": heights,
        "details": details,
        "table": pd.DataFrame(rows),
        "summary": {
            "d_AB": dAB,
            "nu_AB": rad_to_dms(NiAB),
            "d_P1P3": dPP,
            "nu_P1P3": rad_to_dms(NiPP),
        },
        "order_select": list(points.keys()),
    }


def make_figure(res):
    pts = res["points"]
    fig = go.Figure()

    # Linija A - B
    fig.add_trace(go.Scatter(
        x=[pts["A"][0], pts["B"][0]], y=[pts["A"][1], pts["B"][1]],
        mode="lines", name="Основна линија A–B",
        line=dict(color=PALETTE["navy"], width=2.5),
        hoverinfo="skip",
    ))

    # Pomocne normalne veze P'-P1, P''-P3, P2-P3
    for a, b, dash in [("P'", "P1", "dash"), ("P''", "P3", "dash"), ("P2", "P3", "dot")]:
        fig.add_trace(go.Scatter(
            x=[pts[a][0], pts[b][0]], y=[pts[a][1], pts[b][1]],
            mode="lines", line=dict(color=PALETTE["slate"], width=1.5, dash=dash),
            showlegend=False, hoverinfo="skip",
        ))

    # Osovina P1 - P3
    fig.add_trace(go.Scatter(
        x=[pts["P1"][0], pts["P3"][0]], y=[pts["P1"][1], pts["P3"][1]],
        mode="lines", name="Осовина P1–P3",
        line=dict(color=PALETTE["teal"], width=2.5, dash="dashdot"),
        hoverinfo="skip",
    ))

    # Veze O1-5, M-6, O2-7
    for a, b in [("O1", "5"), ("M", "6"), ("O2", "7")]:
        fig.add_trace(go.Scatter(
            x=[pts[a][0], pts[b][0]], y=[pts[a][1], pts[b][1]],
            mode="lines", line=dict(color="#94A3B8", width=1.3, dash="dot"),
            showlegend=False, hoverinfo="skip",
        ))

    # Kontura objekta (5-4-3-2-1-7-6-5)
    obj_poly = ["5", "4", "3", "2", "1", "7", "6", "5"]
    fig.add_trace(go.Scatter(
        x=[pts[k][0] for k in obj_poly], y=[pts[k][1] for k in obj_poly],
        mode="lines", name="Контура објекта",
        fill="toself", fillcolor="rgba(197, 48, 48, 0.08)",
        line=dict(color=PALETTE["crimson"], width=2.2),
        hoverinfo="skip",
    ))

    # Klikabilne tacke po kategorijama
    add_clickable_points(fig, pts, ["A", "B", "C", "D", "E", "F", "G"],
                         "Дате тачке основе", PALETTE["navy"], symbol="triangle-up", size=11, textpos="top left")
    add_clickable_points(fig, pts, ["P'", "P''"],
                         "Помоћне тачке", PALETTE["amber"], symbol="diamond", size=9, textpos="bottom left")
    add_clickable_points(fig, pts, ["P", "P2", "P1", "O1", "M", "O2", "P3"],
                         "Осовинске тачке", PALETTE["teal"], symbol="circle", size=10, textpos="middle right")
    add_clickable_points(fig, pts, ["1", "2", "3", "4", "5", "6", "7"],
                         "Тачке објекта", PALETTE["crimson"], symbol="circle", size=10, textpos="top right")

    fig.update_layout(**base_planimetric_layout("Вежба 1 — Ситуациони план осовинских и тачака објекта"))
    return fig
