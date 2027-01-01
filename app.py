import copy
import pandas as pd
import streamlit as st
from vezbe import vezba1, vezba2, vezba3, vezba5, vezba6

st.set_page_config(
    page_title="Елаборат — Инжењерска геодезија 1 (1002/24)",
    page_icon="📐",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ==============================================================================
# СТИЛОВИ (лако прилагођавање боја преко CSS променљивих)
# ==============================================================================
st.markdown(
    """
    <style>
    :root {
        --ig-navy: #1B365D;
        --ig-slate: #486581;
        --ig-accent: #0F766E;
        --ig-border: #D9E2EC;
        --ig-card: #FFFFFF;
        --ig-soft: #F0F4F8;
    }
    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2.5rem;
        max-width: 1320px;
    }
   .stApp,
    [data-testid="stAppViewContainer"],
    [data-testid="stHeader"] {
        background-color: #F8F9FB !important;
        color: #102A43 !important;
    }
    section[data-testid="stSidebar"],
    section[data-testid="stSidebar"] * {
        color: #102A43 !important;
    }
    section[data-testid="stSidebar"] {
        background-color: #FFFFFF !important;
        border-right: 1px solid var(--ig-border) !important;
    }
    code,
    section[data-testid="stSidebar"] code,
    [data-testid="stSidebarCode"] {
        color: #FFFFFF !important;
        background-color: #1B365D !important;
        padding: 0.12rem 0.4rem !important;
        border-radius: 4px !important;
    }
    .cover-card {
        background: var(--ig-card);
        border: 1px solid var(--ig-border);
        border-top: 5px solid var(--ig-navy);
        border-radius: 10px;
        padding: 3.2rem 2.8rem;
        margin: 0.5rem auto 1.5rem auto;
        max-width: 820px;
        box-shadow: 0 6px 24px rgba(16, 42, 67, 0.06);
        text-align: center;
    }
    .cover-uni {
        font-size: 1.05rem;
        letter-spacing: 0.08em;
        color: var(--ig-slate);
        font-weight: 600;
        margin: 0.15rem 0;
    }
    .cover-dept {
        font-size: 0.95rem;
        letter-spacing: 0.06em;
        color: #627D98;
        margin-bottom: 2.2rem;
    }
    .cover-rule {
        height: 1px;
        background: linear-gradient(90deg, transparent, var(--ig-navy), transparent);
        margin: 1.5rem auto;
        width: 65%;
    }
    .cover-title {
        font-size: 2.25rem;
        font-weight: 800;
        color: var(--ig-navy);
        letter-spacing: 0.12em;
        margin: 0.4rem 0;
    }
    .cover-subtitle {
        font-size: 1.35rem;
        font-weight: 600;
        color: #243B53;
        margin: 0.3rem 0 1.8rem 0;
    }
    .cover-meta {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 1.4rem 2.2rem;
        text-align: left;
        max-width: 640px;
        margin: 2.2rem auto 2.4rem auto;
        padding: 1.4rem 1.8rem;
        background: var(--ig-soft);
        border-radius: 8px;
        border: 1px solid var(--ig-border);
    }
    .cover-meta-label {
        font-size: 0.80rem;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: var(--ig-slate);
        font-weight: 700;
        margin-bottom: 0.25rem;
    }
    .cover-meta-val {
        font-size: 1.00rem;
        color: #102A43;
        font-weight: 500;
    }
    .cover-footer {
        font-size: 0.95rem;
        color: var(--ig-slate);
        font-weight: 600;
        letter-spacing: 0.05em;
        margin-top: 1.6rem;
    }
    .section-banner {
        background: #FFFFFF;
        border: 1px solid var(--ig-border);
        border-left: 5px solid var(--ig-navy);
        border-radius: 8px;
        padding: 1rem 1.3rem;
        margin-bottom: 1rem;
    }
    .section-banner h2 {
        margin: 0;
        font-size: 1.45rem;
        color: var(--ig-navy);
    }
    .section-banner p {
        margin: 0.25rem 0 0 0;
        color: var(--ig-slate);
        font-size: 0.94rem;
    }
    .hint-pill {
        display: inline-block;
        background: #E6FFFA;
        color: #0F766E;
        border: 1px solid #B2F5EA;
        border-radius: 6px;
        padding: 0.35rem 0.75rem;
        font-size: 0.88rem;
        font-weight: 500;
        margin-bottom: 0.6rem;
    }
    .step-badge {
        display: inline-block;
        background: #EDF2F7;
        color: #1B365D;
        border-radius: 5px;
        padding: 0.2rem 0.6rem;
        font-size: 0.82rem;
        font-weight: 600;
        margin-bottom: 0.6rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ==============================================================================
# ИНИЦИЈАЛИЗАЦИЈА УЛАЗНИХ ПОДАТАКА У SESSION STATE
# ==============================================================================
def init_state():
    defaults = {
        "inp_v1": vezba1.default_inputs(),
        "inp_v2": vezba2.default_inputs(),
        "inp_v3": vezba3.default_inputs(),
        "inp_v5": vezba5.default_inputs(),
        "inp_v6": vezba6.default_inputs(),
    }
    for k, val in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = copy.deepcopy(val)
    if "last_click_token" not in st.session_state:
        st.session_state["last_click_token"] = {}


init_state()


# ==============================================================================
# ДИЈАЛОГ ПРОЗОР ЗА ДЕТАЉАН РАЧУН ТАЧКЕ (ОПЦИЈА Б)
# ==============================================================================
def _render_detail_body(info):
    st.markdown(f"<span class='step-badge'>{info['tip']}</span>", unsafe_allow_html=True)

    st.markdown("#### 1. Дато / Улаз за овај корак")
    for eq in info.get("dato", []):
        st.latex(eq)

    if info.get("parametri"):
        st.markdown("#### 2. Срачунато (потребни параметри)")
        for eq in info["parametri"]:
            st.latex(eq)

    st.markdown("#### 3. Резултат за тачку")
    for eq in info.get("rezultat", []):
        st.latex(eq)

    if info.get("kontrola"):
        st.success("**Контрола рачуна:**")
        for eq in info["kontrola"]:
            st.latex(eq)


@st.dialog("Детаљан геодетски рачун тачке", width="large")
def show_point_dialog(point_key, details_map):
    info = details_map.get(point_key)
    if not info:
        st.warning(f"Нема детаљног приказа за тачку {point_key}.")
        return

    st.markdown(f"### {info['naslov']}")
    _render_detail_body(info)

    deps = [d for d in info.get("zavisnosti", []) if d in details_map]
    if deps:
        st.divider()
        st.markdown("#### Претходне тачке од којих овај корак зависи (Опција Б)")
        st.caption("Отвори жељену секцију испод да видиш како је добијена било која претходна тачка.")
        for dep in deps:
            dep_info = details_map[dep]
            with st.expander(f"Како је добијена тачка {dep}? — {dep_info['naslov']}"):
                _render_detail_body(dep_info)


def render_interactive_chart(fig, details_map, point_keys, chart_key):
    """Приказује Plotly цртеж са кликом на тачку + резервни падајући избор."""
    st.markdown(
        "<div class='hint-pill'>💡 Кликни директно на било коју тачку на цртежу (или је изабери из менија десно) за приказ комплетног рачуна.</div>",
        unsafe_allow_html=True,
    )

    event = st.plotly_chart(
        fig,
        use_container_width=True,
        on_select="rerun",
        selection_mode="points",
        key=chart_key,
    )

    # Резервни избор тачке (корисно када су две тачке веома близу)
    c_sel, c_btn, _ = st.columns([2.2, 1.4, 3.4])
    with c_sel:
        chosen = st.selectbox(
            "Изабери тачку са списка:",
            options=point_keys,
            key=f"sel_{chart_key}",
            label_visibility="collapsed",
        )
    with c_btn:
        manual_open = st.button("Прикажи рачун тачке", key=f"btn_{chart_key}", use_container_width=True)

    if manual_open and chosen in details_map:
        show_point_dialog(chosen, details_map)
        return

    # Обрада клика на Plotly тачку
    if event and hasattr(event, "selection") and event.selection and event.selection.points:
        pt = event.selection.points[0]
        cd = pt.get("customdata")
        if isinstance(cd, list) and cd:
            cd = cd[0]
        if cd in details_map:
            token = f"{cd}|{pt.get('curve_number')}|{pt.get('point_number')}"
            prev_token = st.session_state["last_click_token"].get(chart_key)
            if token != prev_token:
                st.session_state["last_click_token"][chart_key] = token
                show_point_dialog(cd, details_map)


# ==============================================================================
# БОЧНА НАВИГАЦИЈА
# ==============================================================================
with st.sidebar:
    st.markdown("### 📐 Елаборат — ИГ1")
    st.caption("Грађевински факултет у Београду")
    st.divider()
    strana = st.radio(
        "Навигација",
        [
            "Насловна страна",
            "Улазни подаци",
            "Вежба 1 — Осовинске тачке",
            "Вежба 2 — Кружна кривина",
            "Вежба 3 — Прелазна кривина",
            "Вежба 5 — Попречни профили",
            "Вежба 6 — Вертикална кривина",
        ],
        label_visibility="collapsed",
    )
    st.divider()
    st.markdown("**Кандидат:** Вељко Васић  \n**Број индекса:** `1002/24`")


# ==============================================================================
# 1. НАСЛОВНА СТРАНА
# ==============================================================================
if strana == "Насловна страна":
    st.markdown(
        """
        <div class="cover-card">
            <div class="cover-uni">УНИВЕРЗИТЕТ У БЕОГРАДУ</div>
            <div class="cover-uni">ГРАЂЕВИНСКИ ФАКУЛТЕТ</div>
            <div class="cover-dept">ОДСЕК ЗА ГЕОДЕЗИЈУ И ГЕОИНФОРМАТИКУ</div>
            <div class="cover-rule"></div>
            <div class="cover-title">ЕЛАБОРАТ</div>
            <div class="cover-subtitle">из ИНЖЕЊЕРСКЕ ГЕОДЕЗИЈЕ 1</div>
            <div class="cover-meta">
                <div>
                    <div class="cover-meta-label">Предметни наставник</div>
                    <div class="cover-meta-val">Доц. др Милутин М. Пејовић, дипл. геод. инж.</div>
                </div>
                <div>
                    <div class="cover-meta-label">Асистент</div>
                    <div class="cover-meta-val">Василије З. Илић, дипл. геод. инж.</div>
                </div>
                <div>
                    <div class="cover-meta-label">Кандидат</div>
                    <div class="cover-meta-val">Вељко Васић</div>
                </div>
                <div>
                    <div class="cover-meta-label">Број индекса</div>
                    <div class="cover-meta-val">1002/24</div>
                </div>
            </div>
            <div class="cover-footer">Београд, 2026/27</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Преглед свих вежби испод насловне
    r1 = vezba1.solve(st.session_state["inp_v1"])
    r2 = vezba2.solve(st.session_state["inp_v2"])
    r3 = vezba3.solve(st.session_state["inp_v3"])
    r5 = vezba5.solve(st.session_state["inp_v5"])
    r6 = vezba6.solve(st.session_state["inp_v6"])

    st.markdown("#### Преглед кључних резултата елабората")
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Вежба 1 (d P1–P3)", f"{r1['summary']['d_P1P3']:.2f} m")
    c2.metric("Вежба 2 (Дужина L)", f"{r2['summary']['L']:.2f} m")
    c3.metric("Вежба 3 (Распон S2–O2)", f"{r3['summary']['DR_span']:.2f} m")
    c4.metric("Вежба 5 (Усек / Насип)", f"{r5['summary']['Usek']:.1f} / {r5['summary']['Nasip']:.1f} m³")
    c5.metric("Вежба 6 (Дужина L2)", f"{r6['deo2']['summary']['L_2']:.3f} m")


# ==============================================================================
# 2. УЛАЗНИ ПОДАЦИ (ЖИВА ИЗМЕНА ЗА СВЕ ВЕЖБЕ)
# ==============================================================================
elif strana == "Улазни подаци":
    st.markdown(
        """
        <div class="section-banner">
            <h2>Улазни подаци за све вежбе</h2>
            <p>Изменом било које вредности испод аутоматски се прерачунавају сви цртежи, прозори са формулама и збирне табеле.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.button("🔄 Врати све вежбе на подразумеване податке (индекс 1002/24)"):
        st.session_state["inp_v1"] = vezba1.default_inputs()
        st.session_state["inp_v2"] = vezba2.default_inputs()
        st.session_state["inp_v3"] = vezba3.default_inputs()
        st.session_state["inp_v5"] = vezba5.default_inputs()
        st.session_state["inp_v6"] = vezba6.default_inputs()
        st.rerun()

    t1, t2, t3, t5, t6 = st.tabs(["Вежба 1", "Вежба 2", "Вежба 3", "Вежба 5", "Вежба 6"])

    # --- Таб Вежба 1 ---
    with t1:
        inp1 = st.session_state["inp_v1"]
        col_a, col_b = st.columns([1.2, 1])
        with col_a:
            st.markdown("**Дате координате тачака основе**")
            df_t1 = pd.DataFrame(
                [{"Тачка": k, "Y [m]": v[0], "X [m]": v[1]} for k, v in inp1["tacke"].items()]
            )
            ed_t1 = st.data_editor(df_t1, hide_index=True, disabled=["Тачка"], key="ed_v1_pts", use_container_width=True)
            for _, row in ed_t1.iterrows():
                inp1["tacke"][row["Тачка"]] = [float(row["Y [m]"]), float(row["X [m]"])]
        with col_b:
            st.markdown("**Стационаже, дужине и висине**")
            inp1["st_A"] = st.number_input("St A [m]", value=float(inp1["st_A"]), format="%.2f", key="v1_stA")
            inp1["st_P"] = st.number_input("St P [m]", value=float(inp1["st_P"]), format="%.2f", key="v1_stP")
            inp1["st_P2"] = st.number_input("St P2 [m]", value=float(inp1["st_P2"]), format="%.2f", key="v1_stP2")
            inp1["d_P_Pp"] = st.number_input("d P–P' [m]", value=float(inp1["d_P_Pp"]), format="%.2f", key="v1_dpp")
            inp1["d_Pp_P1"] = st.number_input("d P'–P1 [m]", value=float(inp1["d_Pp_P1"]), format="%.2f", key="v1_dp1")
            inp1["d_Ppp_P3"] = st.number_input("d P''–P3 [m]", value=float(inp1["d_Ppp_P3"]), format="%.2f", key="v1_dp3")
            inp1["d_P2_P3"] = st.number_input("d P2–P3 [m]", value=float(inp1["d_P2_P3"]), format="%.2f", key="v1_d23")
            inp1["HG"] = st.number_input("Кота HG [m]", value=float(inp1["HG"]), format="%.2f", key="v1_hg")
            inp1["dH_GP"] = st.number_input("Висинска разлика ΔH G–P [m]", value=float(inp1["dH_GP"]), format="%.2f", key="v1_dh")
        if st.button("Врати Вежбу 1 на подразумевано", key="rst_v1"):
            st.session_state["inp_v1"] = vezba1.default_inputs()
            st.rerun()

    # --- Таб Вежба 2 ---
    with t2:
        inp2 = st.session_state["inp_v2"]
        col_a, col_b = st.columns([1.2, 1])
        with col_a:
            st.markdown("**Дате координате тачака**")
            df_t2 = pd.DataFrame(
                [{"Тачка": k, "Y [m]": v[0], "X [m]": v[1]} for k, v in inp2["tacke"].items()]
            )
            ed_t2 = st.data_editor(df_t2, hide_index=True, disabled=["Тачка"], key="ed_v2_pts", use_container_width=True)
            for _, row in ed_t2.iterrows():
                inp2["tacke"][row["Тачка"]] = [float(row["Y [m]"]), float(row["X [m]"])]
        with col_b:
            st.markdown("**Параметри кружне кривине и профила**")
            inp2["R"] = st.number_input("Полупречник R [m]", value=float(inp2["R"]), format="%.2f", key="v2_R")
            inp2["d_A_1"] = st.number_input("d A–1 [m]", value=float(inp2["d_A_1"]), format="%.2f", key="v2_d1")
            inp2["d_A_2"] = st.number_input("d A–2 [m]", value=float(inp2["d_A_2"]), format="%.2f", key="v2_d2")
            inp2["d_O_G"] = st.number_input("d O–G [m]", value=float(inp2["d_O_G"]), format="%.2f", key="v2_og")
            inp2["l_E_3"] = st.number_input("Лук E–3 [m]", value=float(inp2["l_E_3"]), format="%.2f", key="v2_e3")
            inp2["l_4_5"] = st.number_input("Лук 4–5 [m]", value=float(inp2["l_4_5"]), format="%.2f", key="v2_45")
            inp2["l_5_6"] = st.number_input("Лук 5–6 [m]", value=float(inp2["l_5_6"]), format="%.2f", key="v2_56")
            inp2["l_6_7"] = st.number_input("Дужина 6–7 [m]", value=float(inp2["l_6_7"]), format="%.2f", key="v2_67")
        if st.button("Врати Вежбу 2 на подразумевано", key="rst_v2"):
            st.session_state["inp_v2"] = vezba2.default_inputs()
            st.rerun()

    # --- Таб Вежба 3 ---
    with t3:
        inp3 = st.session_state["inp_v3"]
        col_a, col_b = st.columns([1.2, 1])
        with col_a:
            st.markdown("**Дате координате тачака основе (101–108)**")
            df_t3 = pd.DataFrame(
                [{"Тачка": k, "Y [m]": v[0], "X [m]": v[1]} for k, v in inp3["tacke"].items()]
            )
            ed_t3 = st.data_editor(df_t3, hide_index=True, disabled=["Тачка"], key="ed_v3_pts", use_container_width=True)
            for _, row in ed_t3.iterrows():
                inp3["tacke"][row["Тачка"]] = [float(row["Y [m]"]), float(row["X [m]"])]
        with col_b:
            st.markdown("**Параметри прелазне и кружне кривине**")
            inp3["R1"] = st.number_input("Полупречник R1 [m]", value=float(inp3["R1"]), format="%.2f", key="v3_R1")
            inp3["L1"] = st.number_input("Дужина клокоиде L1 [m]", value=float(inp3["L1"]), format="%.2f", key="v3_L1")
            inp3["R2"] = st.number_input("Полупречник R2 [m]", value=float(inp3["R2"]), format="%.2f", key="v3_R2")
            inp3["Lx"] = st.number_input("Дужина Lx за O2 [m]", value=float(inp3["Lx"]), format="%.2f", key="v3_Lx")
            inp3["Ks"] = st.number_input("Распон стубова Ks [m]", value=float(inp3["Ks"]), format="%.2f", key="v3_Ks")
            inp3["pomeraj_S2"] = st.number_input("Радијални померај за S2 [m]", value=float(inp3["pomeraj_S2"]), format="%.2f", key="v3_pom")
        if st.button("Врати Вежбу 3 на подразумевано", key="rst_v3"):
            st.session_state["inp_v3"] = vezba3.default_inputs()
            st.rerun()

    # --- Таб Вежба 5 ---
    with t5:
        inp5 = st.session_state["inp_v5"]
        c_top1, c_top2 = st.columns(2)
        inp5["d_profil"] = c_top1.number_input("Растојање између профила [m]", value=float(inp5["d_profil"]), format="%.2f", key="v5_dp")
        inp5["nagib_kosine"] = c_top2.number_input("Нагиб косине m (1:2 = 0.50)", value=float(inp5["nagib_kosine"]), format="%.2f", key="v5_m")

        cp1, cp2 = st.columns(2)
        with cp1:
            st.markdown("**Профил P1 (усек)**")
            for k in ["HL", "HD", "H2", "H3", "H5", "H6", "H7"]:
                inp5["P1"][k] = st.number_input(f"P1 — {k} [m]", value=float(inp5["P1"][k]), format="%.2f", key=f"v5_p1_{k}")
            st.markdown("**Профил P3 (насип)**")
            for k in ["HL", "HD", "H2", "H4", "H5", "H6"]:
                inp5["P3"][k] = st.number_input(f"P3 — {k} [m]", value=float(inp5["P3"][k]), format="%.2f", key=f"v5_p3_{k}")
        with cp2:
            st.markdown("**Профил P2 (усек)**")
            for k in ["HL", "HD", "H2", "H3", "H5", "H6", "H7"]:
                inp5["P2"][k] = st.number_input(f"P2 — {k} [m]", value=float(inp5["P2"][k]), format="%.2f", key=f"v5_p2_{k}")
            st.markdown("**Профил P4 (насип)**")
            for k in ["HL", "HD", "H2", "H4", "H5", "H6"]:
                inp5["P4"][k] = st.number_input(f"P4 — {k} [m]", value=float(inp5["P4"][k]), format="%.2f", key=f"v5_p4_{k}")

        if st.button("Врати Вежбу 5 на подразумевано", key="rst_v5"):
            st.session_state["inp_v5"] = vezba5.default_inputs()
            st.rerun()

    # --- Таб Вежба 6 ---
    with t6:
        inp6 = st.session_state["inp_v6"]
        c_d1, c_d2 = st.columns(2)
        with c_d1:
            st.markdown("**Први део — Симетрична парабола (индекс 1002/24)**")
            inp6["deo1"]["i1_pct"] = st.number_input("Нагиб i1 [%]", value=float(inp6["deo1"]["i1_pct"]), format="%.2f", key="v6_i1")
            inp6["deo1"]["i2_pct"] = st.number_input("Нагиб i2 [%]", value=float(inp6["deo1"]["i2_pct"]), format="%.2f", key="v6_i2")
            inp6["deo1"]["L"] = st.number_input("Дужина кривине L [m]", value=float(inp6["deo1"]["L"]), format="%.2f", key="v6_L")
            inp6["deo1"]["ST_TVK"] = st.number_input("Стационажа TVK [m]", value=float(inp6["deo1"]["ST_TVK"]), format="%.2f", key="v6_sttvk")
            inp6["deo1"]["H_TVK"] = st.number_input("Кота H(TVK) [m]", value=float(inp6["deo1"]["H_TVK"]), format="%.2f", key="v6_htvk")
            inp6["deo1"]["korak"] = st.number_input("Корак тачака [m]", value=float(inp6["deo1"]["korak"]), format="%.1f", key="v6_korak")
        with c_d2:
            st.markdown("**Други део — Вертикална кривина испод надвожњака**")
            inp6["deo2"]["i1_pct"] = st.number_input("Нагиб i1 [%]", value=float(inp6["deo2"]["i1_pct"]), format="%.2f", key="v6_2_i1")
            inp6["deo2"]["i2_pct"] = st.number_input("Нагиб i2 [%]", value=float(inp6["deo2"]["i2_pct"]), format="%.2f", key="v6_2_i2")
            inp6["deo2"]["ST_PVK"] = st.number_input("Стационажа PVK [m]", value=float(inp6["deo2"]["ST_PVK"]), format="%.2f", key="v6_2_stpvk")
            inp6["deo2"]["H_PVK"] = st.number_input("Кота H(PVK) [m]", value=float(inp6["deo2"]["H_PVK"]), format="%.2f", key="v6_2_hpvk")
            inp6["deo2"]["ST_C"] = st.number_input("Стационажа тачке C [m]", value=float(inp6["deo2"]["ST_C"]), format="%.2f", key="v6_2_stc")
            inp6["deo2"]["H_P"] = st.number_input("Кота подножја надвожњака H(P) [m]", value=float(inp6["deo2"]["H_P"]), format="%.2f", key="v6_2_hp")
            inp6["deo2"]["razlika_min"] = st.number_input("Минимална висинска разлика [m]", value=float(inp6["deo2"]["razlika_min"]), format="%.2f", key="v6_2_raz")
        if st.button("Врати Вежбу 6 на подразумевано", key="rst_v6"):
            st.session_state["inp_v6"] = vezba6.default_inputs()
            st.rerun()


# ==============================================================================
# 3. ВЕЖБА 1
# ==============================================================================
elif strana == "Вежба 1 — Осовинске тачке":
    st.markdown(
        """
        <div class="section-banner">
            <h2>Вежба бр. 1 — Рачунање координата и кота осовинских тачака</h2>
        </div>
        """,
        unsafe_allow_html=True,
    )
    res = vezba1.solve(st.session_state["inp_v1"])
    fig = vezba1.make_figure(res)
    render_interactive_chart(fig, res["details"], res["order_select"], "chart_v1")

    st.divider()
    st.markdown("### Збирни резултати прорачуна")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Дужина d(A–B)", f"{res['summary']['d_AB']:.2f} m")
    m2.metric("Дирекциони угао ν(A–B)", res["summary"]["nu_AB"])
    m3.metric("Дужина d(P1–P3)", f"{res['summary']['d_P1P3']:.2f} m")
    m4.metric("Дирекциони угао ν(P1–P3)", res["summary"]["nu_P1P3"])

    st.dataframe(res["table"], use_container_width=True, hide_index=True)


# ==============================================================================
# 4. ВЕЖБА 2
# ==============================================================================
elif strana == "Вежба 2 — Кружна кривина":
    st.markdown(
        """
        <div class="section-banner">
            <h2>Вежба бр. 2 — Хоризонтална кружна кривина и елементи обележавања</h2>
        </div>
        """,
        unsafe_allow_html=True,
    )
    res = vezba2.solve(st.session_state["inp_v2"])
    fig = vezba2.make_figure(res)
    render_interactive_chart(fig, res["details"], res["order_select"], "chart_v2")

    st.divider()
    st.markdown("### Елементи кружне кривине и збирни резултати")
    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("Полупречник R", f"{res['summary']['R']:.2f} m")
    m2.metric("Угао скретања α", res["summary"]["alfa"])
    m3.metric("Тангента Tg", f"{res['summary']['Tg']:.2f} m")
    m4.metric("Бисектриса Bs", f"{res['summary']['Bs']:.2f} m")
    m5.metric("Дужина лука L", f"{res['summary']['L']:.2f} m")

    tab_k, tab_o = st.tabs(["Координате и стационаже тачака", "Оријентације са станице M (0 на 200)"])
    with tab_k:
        st.dataframe(res["table"], use_container_width=True, hide_index=True)
    with tab_o:
        st.dataframe(res["orientations"], use_container_width=True, hide_index=True)


# ==============================================================================
# 5. ВЕЖБА 3
# ==============================================================================
elif strana == "Вежба 3 — Прелазна кривина":
    st.markdown(
        """
        <div class="section-banner">
            <h2>Вежба бр. 3 — Прелазна кривина (клокоида) и положај стубова моста</h2>
        </div>
        """,
        unsafe_allow_html=True,
    )
    res = vezba3.solve(st.session_state["inp_v3"])
    fig = vezba3.make_figure(res)
    render_interactive_chart(fig, res["details"], res["order_select"], "chart_v3")

    st.divider()
    st.markdown("### Елементи кривина и распон стубова")
    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("Клокоида α1", res["summary"]["alfa1"])
    m2.metric("Тангента Tg1", f"{res['summary']['Tg1']:.2f} m")
    m3.metric("Дужина кривине D1", f"{res['summary']['D1']:.2f} m")
    m4.metric("Распон S2–O2 (тетива)", f"{res['summary']['d_S2_O2']:.2f} m")
    m5.metric("Распон S2–O2 (лук DR)", f"{res['summary']['DR_span']:.2f} m")

    st.dataframe(res["table"], use_container_width=True, hide_index=True)


# ==============================================================================
# 6. ВЕЖБА 5
# ==============================================================================
elif strana == "Вежба 5 — Попречни профили":
    st.markdown(
        """
        <div class="section-banner">
            <h2>Вежба бр. 5 — Попречни профили (P1–P4) и кубатуре земљаних радова</h2>
        </div>
        """,
        unsafe_allow_html=True,
    )
    res = vezba5.solve(st.session_state["inp_v5"])
    s = res["summary"]

    izbor_p = st.radio("Изабери попречни профил за приказ:", ["P1", "P2", "P3", "P4"], horizontal=True)
    prof = res["profiles"][izbor_p]
    fig = vezba5.make_profile_figure(prof)
    render_interactive_chart(fig, prof["details"], list(prof["pts"].keys()), f"chart_v5_{izbor_p}")

    st.divider()
    st.markdown("### Површине профила и укупне кубатуре")
    m1, m2, m3, m4, m5, m6 = st.columns(6)
    m1.metric("P1 (Усек)", f"{s['P1']:.2f} m²")
    m2.metric("P2 (Усек)", f"{s['P2']:.2f} m²")
    m3.metric("P3 (Насип)", f"{s['P3']:.2f} m²")
    m4.metric("P4 (Насип)", f"{s['P4']:.2f} m²")
    m5.metric("УКУПАН УСЕК", f"{s['Usek']:.2f} m³")
    m6.metric("УКУПАН НАСИП", f"{s['Nasip']:.2f} m³")

    c_tbl1, c_tbl2 = st.columns([1, 1.35])
    with c_tbl1:
        st.markdown(f"**Координате темена профила {izbor_p}**")
        st.dataframe(prof["table"], use_container_width=True, hide_index=True)
    with c_tbl2:
        st.markdown("**Прорачун кубатура по деоницама**")
        st.dataframe(res["kub_table"], use_container_width=True, hide_index=True)


# ==============================================================================
# 7. ВЕЖБА 6
# ==============================================================================
elif strana == "Вежба 6 — Вертикална кривина":
    st.markdown(
        """
        <div class="section-banner">
            <h2>Вежба бр. 6 — Реконструкција нивелете осовине пута (вертикалне кривине)</h2>
        </div>
        """,
        unsafe_allow_html=True,
    )
    res = vezba6.solve(st.session_state["inp_v6"])

    tab_1, tab_2 = st.tabs(["Први део — Симетрична парабола", "Други део — Вертикална кривина испод надвожњака"])

    with tab_1:
        r1 = res["deo1"]
        fig1 = vezba6.make_figure_deo1(r1)
        render_interactive_chart(fig1, r1["details"], list(r1["pts"].keys()), "chart_v6_d1")

        st.divider()
        s1 = r1["summary"]
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("PVK", f"{s1['ST_PVK']}  |  {s1['H_PVK']:.3f} m")
        m2.metric("KVK", f"{s1['ST_KVK']}  |  {s1['H_KVK']:.3f} m")
        m3.metric("Максимум Smax (ST)", s1["ST_max"])
        m4.metric("Највиша кота Hmax", f"{s1['H_max']:.3f} m")

        st.markdown("### Табела кота тачака вертикалне кривине")
        st.dataframe(r1["table"], use_container_width=True, hide_index=True)

    with tab_2:
        r2 = res["deo2"]
        fig2 = vezba6.make_figure_deo2(r2)
        render_interactive_chart(fig2, r2["details"], list(r2["pts"].keys()), "chart_v6_d2")

        st.divider()
        s2 = r2["summary"]
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Растојање Xc", f"{s2['Xc']:.1f} m")
        m2.metric("Кота H(C')", f"{s2['H_C_prim']:.3f} m")
        m3.metric("Пројектна кота H(C)", f"{s2['H_C']:.3f} m")
        m4.metric("Тражена дужина L", f"{s2['L_2']:.3f} m")
