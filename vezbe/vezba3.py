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
            "101": [1658.12, 7283.76],
            "102": [1730.43, 7330.54],
            "103": [1855.73, 7302.19],
            "104": [1909.59, 7264.39],
            "105": [1785.32, 7284.14],
            "106": [1833.01, 7401.03],
            "107": [1704.85, 7386.47],
            "108": [1785.71, 7236.01],
        },
        "R1": 80.0,
        "L1": 60.02,
        "R2": 140.0,
        "Lx": 40.0,
        "Ks": 25.0,
        "pomeraj_S2": 1.0,
    }


def _klotoida_xy(s, C):
    x = s * (1.0 - (s**4) / (40.0 * C**2) + (s**8) / (3456.0 * C**4))
    y = (s**3 / (6.0 * C)) * (1.0 - (s**4) / (56.0 * C**2) + (s**8) / (7040.0 * C**4))
    return x, y


def _presek_napred(A_pt, nu_A, B_pt, nu_B):
    dAB = dist(A_pt, B_pt)
    nu_AB = ni_rad(A_pt, B_pt)
    nu_BA = (nu_AB + np.pi) % (2 * np.pi)
    # Resavanje pomocu jednacina pravaca (radi za svaku orijentaciju trougla)
    a1, b1 = np.sin(nu_A), -np.sin(nu_B)
    a2, b2 = np.cos(nu_A), -np.cos(nu_B)
    rhs = np.array([B_pt[0] - A_pt[0], B_pt[1] - A_pt[1]])
    t_sol = np.linalg.solve(np.array([[a1, b1], [a2, b2]]), rhs)
    pt = np.array([A_pt[0] + t_sol[0] * np.sin(nu_A), A_pt[1] + t_sol[0] * np.cos(nu_A)])
    return pt, abs(float(t_sol[0])), abs(float(t_sol[1]))


def solve(inp):
    t = {k: np.array(v, dtype=float) for k, v in inp["tacke"].items()}
    T101, T102, T103, T104 = t["101"], t["102"], t["103"], t["104"]
    T105, T106, T107, T108 = t["105"], t["106"], t["107"], t["108"]

    R1 = float(inp["R1"])
    L1 = float(inp["L1"])
    R2 = float(inp["R2"])
    Lx = float(inp["Lx"])
    Ks = float(inp["Ks"])
    pomeraj_S2 = float(inp["pomeraj_S2"])

    # --- Korak 1: Elementi prelazne krivine (klotoida) i teme T1 ---
    NI101_102 = ni_rad(T101, T102)
    NI103_104 = ni_rad(T103, T104)
    NI104_103 = (NI103_104 + np.pi) % (2 * np.pi)
    alfa1 = (NI103_104 - NI101_102) % (2 * np.pi)
    beta1 = np.pi - alfa1

    C1_val = R1 * L1
    tau1 = L1 / (2.0 * R1)
    l1, yl1 = _klotoida_xy(L1, C1_val)
    d1 = l1 - R1 * np.sin(tau1)
    dR1 = yl1 - R1 * (1.0 - np.cos(tau1))
    e1 = yl1 / np.tan(tau1)
    omega1 = float(np.arctan2(yl1, l1))
    phi1 = tau1 - omega1

    Tg1 = (R1 + dR1) * np.tan(alfa1 / 2.0) + d1
    Bs1 = (R1 + dR1) / np.cos(alfa1 / 2.0) - R1
    D1 = R1 * (alfa1 - 2.0 * tau1) + 2.0 * L1

    # Presek pravaca 101-102 i 104-103 -> T1 (ispravni pozitivni unutrasnji uglovi)
    d101_104 = dist(T101, T104)
    NI101_104 = ni_rad(T101, T104)
    NI104_101 = (NI101_104 + np.pi) % (2 * np.pi)
    a_t1 = (NI101_104 - NI101_102) % (2 * np.pi)
    b_t1 = (NI104_103 - NI104_101) % (2 * np.pi)
    c_t1 = np.pi - a_t1 - b_t1
    d101_T1 = (d101_104 / np.sin(c_t1)) * np.sin(b_t1)
    d104_T1 = (d101_104 / np.sin(c_t1)) * np.sin(a_t1)
    T1 = np.array([T101[0] + d101_T1 * np.sin(NI101_102), T101[1] + d101_T1 * np.cos(NI101_102)])
    T1_ctrl = np.array([T104[0] + d104_T1 * np.sin(NI104_103), T104[1] + d104_T1 * np.cos(NI104_103)])

    # --- Korak 2: Glavne tacke krivine T1 ---
    NI_T1_101 = (NI101_102 + np.pi) % (2 * np.pi)
    NI_T1_104 = NI103_104
    PPK1 = np.array([T1[0] + Tg1 * np.sin(NI_T1_101), T1[1] + Tg1 * np.cos(NI_T1_101)])
    PPK1_ctrl = np.array([T101[0] + (d101_T1 - Tg1) * np.sin(NI101_102), T101[1] + (d101_T1 - Tg1) * np.cos(NI101_102)])

    KPK1 = np.array([T1[0] + Tg1 * np.sin(NI_T1_104), T1[1] + Tg1 * np.cos(NI_T1_104)])
    KPK1_ctrl = np.array([T104[0] + (d104_T1 - Tg1) * np.sin(NI104_103), T104[1] + (d104_T1 - Tg1) * np.cos(NI104_103)])

    NI_PPK1_perp = (NI101_102 + np.pi / 2.0) % (2 * np.pi)
    PKK1 = np.array([
        PPK1[0] + l1 * np.sin(NI101_102) + yl1 * np.sin(NI_PPK1_perp),
        PPK1[1] + l1 * np.cos(NI101_102) + yl1 * np.cos(NI_PPK1_perp),
    ])

    NI_KPK1_perp = (NI104_103 - np.pi / 2.0) % (2 * np.pi)
    KKK1 = np.array([
        KPK1[0] + l1 * np.sin(NI104_103) + yl1 * np.sin(NI_KPK1_perp),
        KPK1[1] + l1 * np.cos(NI104_103) + yl1 * np.cos(NI_KPK1_perp),
    ])

    NI_T1_SKK1 = (NI_T1_104 + beta1 / 2.0) % (2 * np.pi)
    SKK1 = np.array([T1[0] + Bs1 * np.sin(NI_T1_SKK1), T1[1] + Bs1 * np.cos(NI_T1_SKK1)])

    r_C1 = (R1 + dR1) / np.cos(alfa1 / 2.0)
    C1_pt = np.array([T1[0] + r_C1 * np.sin(NI_T1_SKK1), T1[1] + r_C1 * np.cos(NI_T1_SKK1)])
    C1_ctrl = np.array([
        PPK1[0] + d1 * np.sin(NI101_102) + (R1 + dR1) * np.sin(NI_PPK1_perp),
        PPK1[1] + d1 * np.cos(NI101_102) + (R1 + dR1) * np.cos(NI_PPK1_perp),
    ])

    # --- Korak 3: Druga krivina (R2) i teme T2 ---
    NI108_105 = ni_rad(T108, T105)
    NI_T2_106 = (NI103_104 - np.pi / 2.0) % (2 * np.pi)
    alfa2 = (NI_T2_106 - NI108_105) % (2 * np.pi)
    beta2 = np.pi - alfa2

    Tg2 = R2 * np.tan(alfa2 / 2.0)
    Bs2 = R2 * (1.0 / np.cos(alfa2 / 2.0) - 1.0)
    D2 = R2 * alfa2

    d106_105 = dist(T106, T105)
    NI106_105 = ni_rad(T106, T105)
    NI105_106 = (NI106_105 + np.pi) % (2 * np.pi)
    NI_106_T2 = (NI_T2_106 + np.pi) % (2 * np.pi)
    a_t2 = (NI_106_T2 - NI106_105) % (2 * np.pi)
    b_t2 = (NI105_106 - NI108_105) % (2 * np.pi)
    c_t2 = np.pi - a_t2 - b_t2
    d106_T2 = (d106_105 / np.sin(c_t2)) * np.sin(b_t2)
    d105_T2 = (d106_105 / np.sin(c_t2)) * np.sin(a_t2)
    T2 = np.array([T106[0] + d106_T2 * np.sin(NI_106_T2), T106[1] + d106_T2 * np.cos(NI_106_T2)])
    T2_ctrl = np.array([T105[0] + d105_T2 * np.sin(NI108_105), T105[1] + d105_T2 * np.cos(NI108_105)])

    NI_T2_108 = (NI108_105 + np.pi) % (2 * np.pi)
    PK2 = np.array([T2[0] + Tg2 * np.sin(NI_T2_108), T2[1] + Tg2 * np.cos(NI_T2_108)])
    KK2 = np.array([T2[0] + Tg2 * np.sin(NI_T2_106), T2[1] + Tg2 * np.cos(NI_T2_106)])

    NI_T2_SKK2 = (NI_T2_106 + beta2 / 2.0) % (2 * np.pi)
    SK2 = np.array([T2[0] + Bs2 * np.sin(NI_T2_SKK2), T2[1] + Bs2 * np.cos(NI_T2_SKK2)])
    r_C2 = R2 / np.cos(alfa2 / 2.0)
    C2_pt = np.array([T2[0] + r_C2 * np.sin(NI_T2_SKK2), T2[1] + r_C2 * np.cos(NI_T2_SKK2)])

    # --- Korak 4: Stubovi S2, O2, S1 i O1 (TACAN presek prave S2''-M i kruznice C1, R1) ---
    d_C1_C2 = dist(C1_pt, C2_pt)
    NI_C1_C2 = ni_rad(C1_pt, C2_pt)
    cos_k1 = np.clip((R1**2 + d_C1_C2**2 - R2**2) / (2.0 * R1 * d_C1_C2), -1.0, 1.0)
    k1 = float(np.arccos(cos_k1))
    NI_C1_S2p = (NI_C1_C2 - k1) % (2 * np.pi)
    S2p = np.array([C1_pt[0] + R1 * np.sin(NI_C1_S2p), C1_pt[1] + R1 * np.cos(NI_C1_S2p)])

    # S2'' pomeren za pomeraj_S2 (1.0 m) radijalno od C2, zatim tangenta na kruznicu R2 + pomeraj_S2
    NI_C2_S2p = ni_rad(C2_pt, S2p)
    S2pp = np.array([S2p[0] + pomeraj_S2 * np.sin(NI_C2_S2p), S2p[1] + pomeraj_S2 * np.cos(NI_C2_S2p)])
    NI_tang_S2pp = (NI_C2_S2p + np.pi / 2.0) % (2 * np.pi)
    u_vec = np.array([np.sin(NI_tang_S2pp), np.cos(NI_tang_S2pp)])

    # Tacan presek prave kroz S2'' (pravca u_vec) sa kruznicom (C1_pt, R1)
    diff_v = S2pp - C1_pt
    B_q = 2.0 * float(np.dot(diff_v, u_vec))
    C_q = float(np.dot(diff_v, diff_v) - R1**2)
    disc = max(B_q**2 - 4.0 * C_q, 0.0)
    t_cand1 = (-B_q + np.sqrt(disc)) / 2.0
    t_cand2 = (-B_q - np.sqrt(disc)) / 2.0
    # Bira se resenje blize S2''
    t_s2 = t_cand1 if abs(t_cand1) <= abs(t_cand2) else t_cand2
    S2 = S2pp + t_s2 * u_vec
    NI_C1_S2 = ni_rad(C1_pt, S2)

    # O2 na klotoidi Lx od KPK1 ka KKK1
    x_O2, y_O2 = _klotoida_xy(Lx, C1_val)
    O2 = np.array([
        KPK1[0] + x_O2 * np.sin(NI104_103) + y_O2 * np.sin(NI_KPK1_perp),
        KPK1[1] + x_O2 * np.cos(NI104_103) + y_O2 * np.cos(NI_KPK1_perp),
    ])

    # S1 na kruznom luku Ks (25.0 m) od S2 ka PKK1
    gamma_s1 = Ks / R1
    NI_C1_S1 = (NI_C1_S2 - gamma_s1) % (2 * np.pi)
    S1 = np.array([C1_pt[0] + R1 * np.sin(NI_C1_S1), C1_pt[1] + R1 * np.cos(NI_C1_S1)])

    # O1 na prvoj klotoidi (ukupni luk O1-S1 = Ks)
    NI_C1_PKK1 = ni_rad(C1_pt, PKK1)
    xi = (NI_C1_S1 - NI_C1_PKK1) % (2 * np.pi)
    Doo = R1 * xi
    Do1 = Ks - Doo
    Dp = L1 - Do1
    x_O1, y_O1 = _klotoida_xy(Dp, C1_val)
    O1 = np.array([
        PPK1[0] + x_O1 * np.sin(NI101_102) + y_O1 * np.sin(NI_PPK1_perp),
        PPK1[1] + x_O1 * np.cos(NI101_102) + y_O1 * np.cos(NI_PPK1_perp),
    ])

    # Raspon S2-O2 (tetiva i tacna lucna duzina po krivini sa predznakom)
    d_S2_O2 = dist(S2, O2)
    NI_C1_KKK1 = ni_rad(C1_pt, KKK1)
    # Signed angle from S2 to KKK1: pozitivan ako je S2 pre KKK1, negativan ako je prosao KKK1
    delta_ang_s2_kkk1 = (NI_C1_KKK1 - NI_C1_S2 + np.pi) % (2 * np.pi) - np.pi
    DS2_signed = R1 * delta_ang_s2_kkk1
    DR_span = DS2_signed + (L1 - Lx)

    # Kontrola presecanjem napred sa 106 i 107 za S1 i S2
    nu_106_S1, nu_107_S1 = ni_rad(T106, S1), ni_rad(T107, S1)
    S1_ctrl, d106_S1, d107_S1 = _presek_napred(T106, nu_106_S1, T107, nu_107_S1)

    nu_106_S2, nu_107_S2 = ni_rad(T106, S2), ni_rad(T107, S2)
    S2_ctrl, d106_S2, d107_S2 = _presek_napred(T106, nu_106_S2, T107, nu_107_S2)

    points = {
        "101": T101, "102": T102, "103": T103, "104": T104,
        "105": T105, "106": T106, "107": T107, "108": T108,
        "T1": T1, "PPK1": PPK1, "PKK1": PKK1, "SKK1": SKK1, "KKK1": KKK1, "KPK1": KPK1, "C1": C1_pt,
        "T2": T2, "PK2": PK2, "SK2": SK2, "KK2": KK2, "C2": C2_pt,
        "S2'": S2p, "O1": O1, "S1": S1, "S2": S2, "O2": O2,
    }

    # --- Detalji po tackama (Opcija B) ---
    details = {}
    for g in ["101", "102", "103", "104", "105", "106", "107", "108"]:
        pt = points[g]
        details[g] = {
            "naslov": f"Дата тачка основе {g}",
            "tip": "Дата тачка геодетске основе",
            "dato": [rf"Y_{{{g}}} = {pt[0]:.2f}\text{{ m}},\quad X_{{{g}}} = {pt[1]:.2f}\text{{ m}}"],
            "parametri": [],
            "rezultat": [rf"{g}({pt[0]:.2f},\; {pt[1]:.2f})"],
            "kontrola": [],
            "zavisnosti": [],
        }

    klot_params = [
        rf"\alpha_1 = \nu_{{103}}^{{104}} - \nu_{{101}}^{{102}} = {rad_to_dms_latex(alfa1)},\quad C = R_1\cdot L_1 = {C1_val:.2f}\text{{ m}}^2",
        rf"\tau_1 = \frac{{L_1}}{{2 R_1}} = {rad_to_dms_latex(tau1)},\quad l_1 = {l1:.3f}\text{{ m}},\quad y_{{l1}} = {yl1:.3f}\text{{ m}}",
        rf"d_1 = {d1:.3f}\text{{ m}},\quad \Delta R_1 = {dR1:.3f}\text{{ m}},\quad T_{{g1}} = {Tg1:.2f}\text{{ m}},\quad B_{{s1}} = {Bs1:.2f}\text{{ m}}",
    ]

    details["T1"] = {
        "naslov": "Теме прве кривине T1 (пресек праваца 101–102 и 104–103)",
        "tip": "Главна тачка прелазне кривине",
        "dato": [
            rf"101({T101[0]:.2f},\; {T101[1]:.2f}),\quad 102({T102[0]:.2f},\; {T102[1]:.2f})",
            rf"103({T103[0]:.2f},\; {T103[1]:.2f}),\quad 104({T104[0]:.2f},\; {T104[1]:.2f})",
        ],
        "parametri": [
            rf"\nu_{{101}}^{{102}} = {rad_to_dms_latex(NI101_102)},\quad \nu_{{104}}^{{103}} = {rad_to_dms_latex(NI104_103)},\quad d_{{101-104}} = {d101_104:.2f}\text{{ m}}",
            rf"\alpha = {rad_to_dms_latex(a_t1)},\quad \beta = {rad_to_dms_latex(b_t1)},\quad \gamma = {rad_to_dms_latex(c_t1)}\;(\Sigma = 180^\circ 00' 00'')",
            rf"d_{{101-T1}} = \frac{{d_{{101-104}}}}{{\sin\gamma}}\sin\beta = {d101_T1:.2f}\text{{ m}}",
        ],
        "rezultat": [
            rf"Y_{{T1}} = Y_{{101}} + d_{{101-T1}}\cdot \sin\nu_{{101}}^{{102}} = {T1[0]:.2f}\text{{ m}}",
            rf"X_{{T1}} = X_{{101}} + d_{{101-T1}}\cdot \cos\nu_{{101}}^{{102}} = {T1[1]:.2f}\text{{ m}}",
        ],
        "kontrola": [
            rf"Y_{{T1}}^{{(k)}} = Y_{{104}} + d_{{104-T1}}\cdot \sin\nu_{{104}}^{{103}} = {T1_ctrl[0]:.2f}\text{{ m}},\quad X_{{T1}}^{{(k)}} = {T1_ctrl[1]:.2f}\text{{ m}}",
        ],
        "zavisnosti": ["101", "102", "103", "104"],
    }

    details["PPK1"] = {
        "naslov": "Почетак прелазне кривине (PPK1)",
        "tip": "Главна тачка прелазне кривине",
        "dato": [rf"T1({T1[0]:.2f},\; {T1[1]:.2f}),\quad R_1 = {R1:.2f}\text{{ m}},\quad L_1 = {L1:.2f}\text{{ m}}"],
        "parametri": klot_params,
        "rezultat": [
            rf"Y_{{PPK1}} = Y_{{T1}} + T_{{g1}}\cdot \sin\nu_{{T1}}^{{101}} = {PPK1[0]:.2f}\text{{ m}}",
            rf"X_{{PPK1}} = X_{{T1}} + T_{{g1}}\cdot \cos\nu_{{T1}}^{{101}} = {PPK1[1]:.2f}\text{{ m}}",
        ],
        "kontrola": [rf"Y_{{PPK1}}^{{(k)}} = {PPK1_ctrl[0]:.2f}\text{{ m}},\quad X_{{PPK1}}^{{(k)}} = {PPK1_ctrl[1]:.2f}\text{{ m}}\text{{ (са 101)}}"],
        "zavisnosti": ["T1", "101"],
    }

    details["KPK1"] = {
        "naslov": "Крај прелазне кривине (KPK1)",
        "tip": "Главна тачка прелазне кривине",
        "dato": [rf"T1({T1[0]:.2f},\; {T1[1]:.2f}),\quad T_{{g1}} = {Tg1:.2f}\text{{ m}}"],
        "parametri": klot_params,
        "rezultat": [
            rf"Y_{{KPK1}} = Y_{{T1}} + T_{{g1}}\cdot \sin\nu_{{103}}^{{104}} = {KPK1[0]:.2f}\text{{ m}}",
            rf"X_{{KPK1}} = X_{{T1}} + T_{{g1}}\cdot \cos\nu_{{103}}^{{104}} = {KPK1[1]:.2f}\text{{ m}}",
        ],
        "kontrola": [rf"Y_{{KPK1}}^{{(k)}} = {KPK1_ctrl[0]:.2f}\text{{ m}},\quad X_{{KPK1}}^{{(k)}} = {KPK1_ctrl[1]:.2f}\text{{ m}}\text{{ (са 104)}}"],
        "zavisnosti": ["T1", "104"],
    }

    details["PKK1"] = {
        "naslov": "Почетак кружне кривине (PKK1)",
        "tip": "Главна тачка прелазне кривине",
        "dato": [rf"PPK1({PPK1[0]:.2f},\; {PPK1[1]:.2f}),\quad l_1 = {l1:.3f}\text{{ m}},\quad y_{{l1}} = {yl1:.3f}\text{{ m}}"],
        "parametri": [rf"\nu_{{101}}^{{102}} = {rad_to_dms_latex(NI101_102)},\quad \nu_{{101}}^{{102}} + 90^\circ = {rad_to_dms_latex(NI_PPK1_perp)}"],
        "rezultat": [
            rf"Y_{{PKK1}} = Y_{{PPK1}} + l_1\sin\nu_{{101}}^{{102}} + y_{{l1}}\sin(\nu_{{101}}^{{102}} + 90^\circ) = {PKK1[0]:.2f}\text{{ m}}",
            rf"X_{{PKK1}} = X_{{PPK1}} + l_1\cos\nu_{{101}}^{{102}} + y_{{l1}}\cos(\nu_{{101}}^{{102}} + 90^\circ) = {PKK1[1]:.2f}\text{{ m}}",
        ],
        "kontrola": [rf"d_{{C1-PKK1}} = {dist(C1_pt, PKK1):.3f}\text{{ m}} = R_1"],
        "zavisnosti": ["PPK1", "C1"],
    }

    details["KKK1"] = {
        "naslov": "Крај кружне кривине (KKK1)",
        "tip": "Главна тачка прелазне кривине",
        "dato": [rf"KPK1({KPK1[0]:.2f},\; {KPK1[1]:.2f}),\quad l_1 = {l1:.3f}\text{{ m}},\quad y_{{l1}} = {yl1:.3f}\text{{ m}}"],
        "parametri": [rf"\nu_{{104}}^{{103}} = {rad_to_dms_latex(NI104_103)},\quad \nu_{{104}}^{{103}} - 90^\circ = {rad_to_dms_latex(NI_KPK1_perp)}"],
        "rezultat": [
            rf"Y_{{KKK1}} = Y_{{KPK1}} + l_1\sin\nu_{{104}}^{{103}} + y_{{l1}}\sin(\nu_{{104}}^{{103}} - 90^\circ) = {KKK1[0]:.2f}\text{{ m}}",
            rf"X_{{KKK1}} = X_{{KPK1}} + l_1\cos\nu_{{104}}^{{103}} + y_{{l1}}\cos(\nu_{{104}}^{{103}} - 90^\circ) = {KKK1[1]:.2f}\text{{ m}}",
        ],
        "kontrola": [rf"d_{{C1-KKK1}} = {dist(C1_pt, KKK1):.3f}\text{{ m}} = R_1"],
        "zavisnosti": ["KPK1", "C1"],
    }

    details["SKK1"] = {
        "naslov": "Средина кружне кривине (SKK1)",
        "tip": "Главна тачка прелазне кривине",
        "dato": [rf"T1({T1[0]:.2f},\; {T1[1]:.2f}),\quad B_{{s1}} = {Bs1:.2f}\text{{ m}}"],
        "parametri": [rf"\nu_{{T1}}^{{SKK1}} = \nu_{{103}}^{{104}} + \beta_1/2 = {rad_to_dms_latex(NI_T1_SKK1)}"],
        "rezultat": [
            rf"Y_{{SKK1}} = Y_{{T1}} + B_{{s1}}\cdot \sin\nu_{{T1}}^{{SKK1}} = {SKK1[0]:.2f}\text{{ m}}",
            rf"X_{{SKK1}} = X_{{T1}} + B_{{s1}}\cdot \cos\nu_{{T1}}^{{SKK1}} = {SKK1[1]:.2f}\text{{ m}}",
        ],
        "kontrola": [rf"d_{{C1-SKK1}} = {dist(C1_pt, SKK1):.3f}\text{{ m}} = R_1"],
        "zavisnosti": ["T1", "C1"],
    }

    details["C1"] = {
        "naslov": "Центар прве кривине (C1)",
        "tip": "Центар кривине",
        "dato": [rf"T1({T1[0]:.2f},\; {T1[1]:.2f}),\quad R_1 = {R1:.2f}\text{{ m}},\quad \Delta R_1 = {dR1:.3f}\text{{ m}}"],
        "parametri": [rf"d_{{T1-C1}} = \frac{{R_1 + \Delta R_1}}{{\cos(\alpha_1/2)}} = {r_C1:.3f}\text{{ m}},\quad \nu_{{T1}}^{{C1}} = {rad_to_dms_latex(NI_T1_SKK1)}"],
        "rezultat": [
            rf"Y_{{C1}} = Y_{{T1}} + d_{{T1-C1}}\cdot \sin\nu_{{T1}}^{{C1}} = {C1_pt[0]:.2f}\text{{ m}}",
            rf"X_{{C1}} = X_{{T1}} + d_{{T1-C1}}\cdot \cos\nu_{{T1}}^{{C1}} = {C1_pt[1]:.2f}\text{{ m}}",
        ],
        "kontrola": [rf"Y_{{C1}}^{{(k)}} = {C1_ctrl[0]:.2f}\text{{ m}},\quad X_{{C1}}^{{(k)}} = {C1_ctrl[1]:.2f}\text{{ m}}\text{{ (из PPK1)}}"],
        "zavisnosti": ["T1", "PPK1"],
    }

    details["T2"] = {
        "naslov": "Теме друге кривине T2 (пресек 108–105 и нормале из 106)",
        "tip": "Главна тачка друге кружне кривине",
        "dato": [
            rf"105({T105[0]:.2f},\; {T105[1]:.2f}),\quad 106({T106[0]:.2f},\; {T106[1]:.2f}),\quad 108({T108[0]:.2f},\; {T108[1]:.2f})",
        ],
        "parametri": [
            rf"\nu_{{108}}^{{105}} = {rad_to_dms_latex(NI108_105)},\quad \nu_{{T2}}^{{106}} = \nu_{{103}}^{{104}} - 90^\circ = {rad_to_dms_latex(NI_T2_106)}",
            rf"\alpha = {rad_to_dms_latex(a_t2)},\quad \beta = {rad_to_dms_latex(b_t2)},\quad \gamma = {rad_to_dms_latex(c_t2)}\;(\Sigma = 180^\circ 00' 00'')",
            rf"d_{{106-T2}} = {d106_T2:.2f}\text{{ m}}",
        ],
        "rezultat": [
            rf"Y_{{T2}} = Y_{{106}} + d_{{106-T2}}\cdot \sin\nu_{{106}}^{{T2}} = {T2[0]:.2f}\text{{ m}}",
            rf"X_{{T2}} = X_{{106}} + d_{{106-T2}}\cdot \cos\nu_{{106}}^{{T2}} = {T2[1]:.2f}\text{{ m}}",
        ],
        "kontrola": [rf"Y_{{T2}}^{{(k)}} = Y_{{105}} + d_{{105-T2}}\cdot \sin\nu_{{108}}^{{105}} = {T2_ctrl[0]:.2f}\text{{ m}},\quad X_{{T2}}^{{(k)}} = {T2_ctrl[1]:.2f}\text{{ m}}"],
        "zavisnosti": ["105", "106", "108"],
    }

    c2_params = [
        rf"\alpha_2 = {rad_to_dms_latex(alfa2)},\quad T_{{g2}} = R_2\tan(\alpha_2/2) = {Tg2:.2f}\text{{ m}},\quad B_{{s2}} = {Bs2:.2f}\text{{ m}},\quad D_2 = {D2:.2f}\text{{ m}}",
    ]
    for nm, lbl, d_use, ang_use, pt_v in [
        ("PK2", "Почетак друге кривине (PK2)", Tg2, NI_T2_108, PK2),
        ("KK2", "Крај друге кривине (KK2)", Tg2, NI_T2_106, KK2),
        ("SK2", "Средина друге кривине (SK2)", Bs2, NI_T2_SKK2, SK2),
        ("C2", "Центар друге кривине (C2)", r_C2, NI_T2_SKK2, C2_pt),
    ]:
        details[nm] = {
            "naslov": lbl,
            "tip": "Главна тачка друге кривине" if nm != "C2" else "Центар кривине",
            "dato": [rf"T2({T2[0]:.2f},\; {T2[1]:.2f}),\quad R_2 = {R2:.2f}\text{{ m}}"],
            "parametri": c2_params + [rf"d = {d_use:.2f}\text{{ m}},\quad \nu = {rad_to_dms_latex(ang_use)}"],
            "rezultat": [
                rf"Y_{{{nm}}} = Y_{{T2}} + {d_use:.2f}\cdot \sin({rad_to_dms_latex(ang_use)}) = {pt_v[0]:.2f}\text{{ m}}",
                rf"X_{{{nm}}} = X_{{T2}} + {d_use:.2f}\cdot \cos({rad_to_dms_latex(ang_use)}) = {pt_v[1]:.2f}\text{{ m}}",
            ],
            "kontrola": [] if nm == "C2" else [rf"d_{{C2-{nm}}} = {dist(C2_pt, pt_v):.3f}\text{{ m}} = R_2"],
            "zavisnosti": ["T2"],
        }

    details["S2'"] = {
        "naslov": "Помоћна тачка S2' (пресек осовина кружних кривина C1 и C2)",
        "tip": "Пресек кружница",
        "dato": [
            rf"C1({C1_pt[0]:.2f},\; {C1_pt[1]:.2f}),\; R_1 = {R1:.2f}\text{{ m}}",
            rf"C2({C2_pt[0]:.2f},\; {C2_pt[1]:.2f}),\; R_2 = {R2:.2f}\text{{ m}}",
        ],
        "parametri": [
            rf"d_{{C1-C2}} = {d_C1_C2:.2f}\text{{ m}},\quad \nu_{{C1}}^{{C2}} = {rad_to_dms_latex(NI_C1_C2)}",
            rf"k_1 = \arccos\frac{{R_1^2 + d_{{C1-C2}}^2 - R_2^2}}{{2 R_1 d_{{C1-C2}}}} = {rad_to_dms_latex(k1)}",
        ],
        "rezultat": [
            rf"Y_{{S2'}} = Y_{{C1}} + R_1\cdot \sin(\nu_{{C1}}^{{C2}} - k_1) = {S2p[0]:.2f}\text{{ m}}",
            rf"X_{{S2'}} = X_{{C1}} + R_1\cdot \cos(\nu_{{C1}}^{{C2}} - k_1) = {S2p[1]:.2f}\text{{ m}}",
        ],
        "kontrola": [rf"d_{{C1-S2'}} = {dist(C1_pt, S2p):.3f}\text{{ m}} = R_1,\quad d_{{C2-S2'}} = {dist(C2_pt, S2p):.3f}\text{{ m}} = R_2"],
        "zavisnosti": ["C1", "C2"],
    }

    details["S2"] = {
        "naslov": "Стуб S2 (тачан пресек тангенте померене за 1 m и кружнице C1)",
        "tip": "Стуб моста",
        "dato": [
            rf"S2'({S2p[0]:.2f},\; {S2p[1]:.2f}),\quad C1({C1_pt[0]:.2f},\; {C1_pt[1]:.2f}),\quad C2({C2_pt[0]:.2f},\; {C2_pt[1]:.2f})",
            rf"\text{{Померај }} \Delta r = {pomeraj_S2:.2f}\text{{ m}}\text{{ радијално од }} C2",
        ],
        "parametri": [
            rf"S2''({S2pp[0]:.2f},\; {S2pp[1]:.2f})\text{{ на растојању }} R_2 + {pomeraj_S2:.2f} = {R2 + pomeraj_S2:.2f}\text{{ m од }} C2",
            rf"\nu_{{\text{{танг.}}}} = \nu_{{C2}}^{{S2'}} + 90^\circ = {rad_to_dms_latex(NI_tang_S2pp)},\quad t = {t_s2:.4f}\text{{ m}}",
            rf"\nu_{{C1}}^{{S2}} = {rad_to_dms_latex(NI_C1_S2)}",
        ],
        "rezultat": [
            rf"Y_{{S2}} = {S2[0]:.2f}\text{{ m}},\quad X_{{S2}} = {S2[1]:.2f}\text{{ m}}",
        ],
        "kontrola": [
            rf"d_{{C1-S2}} = {dist(C1_pt, S2):.3f}\text{{ m}} = R_1,\quad d_{{C2-S2}} = {dist(C2_pt, S2):.3f}\text{{ m}}",
            rf"\text{{Пресецање напред (106–107): }} S2^{{(k)}}({S2_ctrl[0]:.2f},\; {S2_ctrl[1]:.2f})",
        ],
        "zavisnosti": ["S2'", "C1", "C2", "106", "107"],
    }

    details["S1"] = {
        "naslov": "Стуб S1 (на кружном луку Ks = 25 m од S2)",
        "tip": "Стуб моста",
        "dato": [rf"C1({C1_pt[0]:.2f},\; {C1_pt[1]:.2f}),\quad R_1 = {R1:.2f}\text{{ m}},\quad K_s = {Ks:.2f}\text{{ m}}"],
        "parametri": [
            rf"\gamma_{{S1}} = \frac{{K_s}}{{R_1}} = {rad_to_dms_latex(gamma_s1)}",
            rf"\nu_{{C1}}^{{S1}} = \nu_{{C1}}^{{S2}} - \gamma_{{S1}} = {rad_to_dms_latex(NI_C1_S1)}",
        ],
        "rezultat": [
            rf"Y_{{S1}} = Y_{{C1}} + R_1\cdot \sin\nu_{{C1}}^{{S1}} = {S1[0]:.2f}\text{{ m}}",
            rf"X_{{S1}} = X_{{C1}} + R_1\cdot \cos\nu_{{C1}}^{{S1}} = {S1[1]:.2f}\text{{ m}}",
        ],
        "kontrola": [
            rf"d_{{C1-S1}} = {dist(C1_pt, S1):.3f}\text{{ m}} = R_1,\quad \text{{тетива }} d_{{S1-S2}} = {dist(S1, S2):.2f}\text{{ m}}",
            rf"\text{{Пресецање напред (106–107): }} S1^{{(k)}}({S1_ctrl[0]:.2f},\; {S1_ctrl[1]:.2f})",
        ],
        "zavisnosti": ["S2", "C1", "106", "107"],
    }

    details["O1"] = {
        "naslov": "Обални стуб O1 (на улазној клокоиди, лук O1–S1 = 25 m)",
        "tip": "Стуб моста",
        "dato": [rf"PPK1({PPK1[0]:.2f},\; {PPK1[1]:.2f}),\quad K_s = {Ks:.2f}\text{{ m}},\quad L_1 = {L1:.2f}\text{{ m}}"],
        "parametri": [
            rf"\xi = \nu_{{C1}}^{{S1}} - \nu_{{C1}}^{{PKK1}} = {rad_to_dms_latex(xi)},\quad D_{{oo}} = R_1\cdot \xi = {Doo:.3f}\text{{ m}}",
            rf"D_{{O1}} = K_s - D_{{oo}} = {Do1:.3f}\text{{ m}},\quad D_p = L_1 - D_{{O1}} = {Dp:.3f}\text{{ m}}",
            rf"x_{{O1}} = {x_O1:.3f}\text{{ m}},\quad y_{{O1}} = {y_O1:.3f}\text{{ m}}",
        ],
        "rezultat": [
            rf"Y_{{O1}} = Y_{{PPK1}} + x_{{O1}}\sin\nu_{{101}}^{{102}} + y_{{O1}}\sin(\nu_{{101}}^{{102}} + 90^\circ) = {O1[0]:.2f}\text{{ m}}",
            rf"X_{{O1}} = X_{{PPK1}} + x_{{O1}}\cos\nu_{{101}}^{{102}} + y_{{O1}}\cos(\nu_{{101}}^{{102}} + 90^\circ) = {O1[1]:.2f}\text{{ m}}",
        ],
        "kontrola": [rf"\text{{Тетива }} d_{{O1-S1}} = {dist(O1, S1):.2f}\text{{ m}}"],
        "zavisnosti": ["PPK1", "PKK1", "S1"],
    }

    details["O2"] = {
        "naslov": "Обални стуб O2 (на излазној клокоиди, Lx = 40 m од KPK1)",
        "tip": "Стуб моста",
        "dato": [rf"KPK1({KPK1[0]:.2f},\; {KPK1[1]:.2f}),\quad L_x = {Lx:.2f}\text{{ m}},\quad C = {C1_val:.2f}\text{{ m}}^2"],
        "parametri": [
            rf"x_{{O2}} = {x_O2:.3f}\text{{ m}},\quad y_{{O2}} = {y_O2:.3f}\text{{ m}}",
            rf"\text{{Распон }} S2\text{{–}}O2:\text{{ тетива }} = {d_S2_O2:.2f}\text{{ m}},\quad \text{{лук }} D_R = {DR_span:.2f}\text{{ m}}",
        ],
        "rezultat": [
            rf"Y_{{O2}} = Y_{{KPK1}} + x_{{O2}}\sin\nu_{{104}}^{{103}} + y_{{O2}}\sin(\nu_{{104}}^{{103}} - 90^\circ) = {O2[0]:.2f}\text{{ m}}",
            rf"X_{{O2}} = X_{{KPK1}} + x_{{O2}}\cos\nu_{{104}}^{{103}} + y_{{O2}}\cos(\nu_{{104}}^{{103}} - 90^\circ) = {O2[1]:.2f}\text{{ m}}",
        ],
        "kontrola": [rf"d_{{S2-O2}} = {d_S2_O2:.2f}\text{{ m}}\;\approx\;D_R = {DR_span:.2f}\text{{ m}}"],
        "zavisnosti": ["KPK1", "S2"],
    }

    # Zbirna tabela tacaka
    order = ["T1", "PPK1", "PKK1", "SKK1", "KKK1", "KPK1", "C1", "T2", "PK2", "SK2", "KK2", "C2", "S2'", "O1", "S1", "S2", "O2"]
    rows = []
    for k in order:
        pt = points[k]
        rows.append({"Тачка": k, "Y [m]": round(float(pt[0]), 2), "X [m]": round(float(pt[1]), 2), "Категорија": details[k]["tip"]})

    # Geometrija krivina za crtanje
    s_grid = np.linspace(0.0, L1, 60)
    x_cl, y_cl = _klotoida_xy(s_grid, C1_val)
    cl1_Y = PPK1[0] + x_cl * np.sin(NI101_102) + y_cl * np.sin(NI_PPK1_perp)
    cl1_X = PPK1[1] + x_cl * np.cos(NI101_102) + y_cl * np.cos(NI_PPK1_perp)
    cl2_Y = KPK1[0] + x_cl * np.sin(NI104_103) + y_cl * np.sin(NI_KPK1_perp)
    cl2_X = KPK1[1] + x_cl * np.cos(NI104_103) + y_cl * np.cos(NI_KPK1_perp)

    return {
        "points": points,
        "details": details,
        "table": pd.DataFrame(rows),
        "summary": {
            "alfa1": rad_to_dms(alfa1), "Tg1": Tg1, "Bs1": Bs1, "D1": D1,
            "alfa2": rad_to_dms(alfa2), "Tg2": Tg2, "Bs2": Bs2, "D2": D2,
            "d_S2_O2": d_S2_O2, "DR_span": DR_span,
        },
        "curves": {
            "cl1": (cl1_Y, cl1_X), "cl2": (cl2_Y, cl2_X),
            "C1": C1_pt, "R1": R1, "ang1_start": NI_C1_PKK1, "ang1_end": NI_C1_KKK1,
            "C2": C2_pt, "R2": R2, "ang2_start": ni_rad(C2_pt, PK2), "ang2_end": ni_rad(C2_pt, KK2),
        },
        "order_select": list(points.keys()),
    }


def make_figure(res):
    pts = res["points"]
    crv = res["curves"]
    fig = go.Figure()

    # Tangente krivine 1 i 2
    fig.add_trace(go.Scatter(
        x=[pts["101"][0], pts["T1"][0], pts["104"][0]],
        y=[pts["101"][1], pts["T1"][1], pts["104"][1]],
        mode="lines", name="Тангенте кривине 1",
        line=dict(color=PALETTE["slate"], width=1.6, dash="dash"), hoverinfo="skip",
    ))
    fig.add_trace(go.Scatter(
        x=[pts["108"][0], pts["T2"][0], pts["106"][0]],
        y=[pts["108"][1], pts["T2"][1], pts["106"][1]],
        mode="lines", name="Тангенте кривине 2",
        line=dict(color="#94A3B8", width=1.4, dash="dot"), hoverinfo="skip",
    ))

    # Klotoida 1 i 2 + kruzni luk 1
    fig.add_trace(go.Scatter(
        x=crv["cl1"][0], y=crv["cl1"][1], mode="lines", name="Клокоиде кривине 1",
        line=dict(color=PALETTE["amber"], width=3.0), hoverinfo="skip",
    ))
    fig.add_trace(go.Scatter(
        x=crv["cl2"][0], y=crv["cl2"][1], mode="lines", showlegend=False,
        line=dict(color=PALETTE["amber"], width=3.0), hoverinfo="skip",
    ))

    a1, a2 = crv["ang1_start"], crv["ang1_end"]
    th1 = a1 + np.linspace(0, (a2 - a1) % (2 * np.pi), 80)
    fig.add_trace(go.Scatter(
        x=crv["C1"][0] + crv["R1"] * np.sin(th1),
        y=crv["C1"][1] + crv["R1"] * np.cos(th1),
        mode="lines", name="Кружни лук 1 (R1)",
        line=dict(color=PALETTE["teal"], width=3.2), hoverinfo="skip",
    ))

    b1, b2 = crv["ang2_start"], crv["ang2_end"]
    th2 = b1 + np.linspace(0, (b2 - b1) % (2 * np.pi), 90)
    fig.add_trace(go.Scatter(
        x=crv["C2"][0] + crv["R2"] * np.sin(th2),
        y=crv["C2"][1] + crv["R2"] * np.cos(th2),
        mode="lines", name="Кружна кривина 2 (R2)",
        line=dict(color=PALETTE["blue"], width=2.8), hoverinfo="skip",
    ))

    # Vizure kontrole 106/107 ka S1 i S2
    for st_k in ["106", "107"]:
        for tg_k in ["S1", "S2"]:
            fig.add_trace(go.Scatter(
                x=[pts[st_k][0], pts[tg_k][0]], y=[pts[st_k][1], pts[tg_k][1]],
                mode="lines", line=dict(color="rgba(197,48,48,0.22)", width=1.1, dash="dot"),
                showlegend=False, hoverinfo="skip",
            ))

    add_clickable_points(fig, pts, ["101", "102", "103", "104", "105", "106", "107", "108"],
                         "Дате тачке основе", PALETTE["navy"], symbol="triangle-up", size=11, textpos="top left")
    add_clickable_points(fig, pts, ["T1", "PPK1", "PKK1", "SKK1", "KKK1", "KPK1", "T2", "PK2", "SK2", "KK2"],
                         "Главне тачке кривина", PALETTE["teal"], symbol="circle", size=9, textpos="top right")
    add_clickable_points(fig, pts, ["C1", "C2", "S2'"],
                         "Центри и помоћне тачке", PALETTE["amber"], symbol="diamond", size=9, textpos="bottom right")
    add_clickable_points(fig, pts, ["O1", "S1", "S2", "O2"],
                         "Стубови моста (O1, S1, S2, O2)", PALETTE["crimson"], symbol="star", size=13, textpos="bottom center")

    fig.update_layout(**base_planimetric_layout("Вежба 3 — Прелазна кривина (клокоида) и стубови моста"))
    return fig
