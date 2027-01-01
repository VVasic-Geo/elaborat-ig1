import numpy as np
import plotly.graph_objects as go


def ni_rad(A, B):
    """Direkcioni ugao od tacke A=(Y,X) ka B=(Y,X) u radijanima [0, 2*pi)."""
    return float(np.arctan2(B[0] - A[0], B[1] - A[1]) % (2 * np.pi))


def dist(A, B):
    """Horizontalna duzina izmedju A=(Y,X) i B=(Y,X)."""
    return float(np.hypot(B[0] - A[0], B[1] - A[1]))


def rad_to_dms(rad):
    """Konverzija ugla iz radijana u format stepeni-minuti-sekunde."""
    deg_total = float(np.degrees(rad))
    sign = "-" if deg_total < 0 else ""
    deg_total = abs(deg_total)
    d = int(deg_total)
    rem = (deg_total - d) * 60.0
    m = int(rem)
    s = (rem - m) * 60.0
    if s >= 59.995:
        s = 0.0
        m += 1
    if m >= 60:
        m = 0
        d += 1
    return f"{sign}{d}° {m:02d}' {s:05.2f}''"


def rad_to_dms_latex(rad):
    """Konverzija ugla iz radijana u LaTeX format."""
    deg_total = float(np.degrees(rad))
    sign = "-" if deg_total < 0 else ""
    deg_total = abs(deg_total)
    d = int(deg_total)
    rem = (deg_total - d) * 60.0
    m = int(rem)
    s = (rem - m) * 60.0
    if s >= 59.995:
        s = 0.0
        m += 1
    if m >= 60:
        m = 0
        d += 1
    return rf"{sign}{d}^\circ {m:02d}' {s:05.2f}''"


def fmt_st(st_val):
    """Format stacionaze u obliku km+mmm.mm (npr. 5+265.00 ili 0+870.40)."""
    km = int(st_val // 1000)
    m = st_val - km * 1000
    if abs(m - round(m)) < 1e-6:
        return f"{km}+{int(round(m)):03d}"
    return f"{km}+{m:06.2f}"


# Paleta boja za grafike (elegantna akademska / inzenjerska)
PALETTE = {
    "navy": "#1B365D",
    "slate": "#486581",
    "crimson": "#C53030",
    "teal": "#0F766E",
    "amber": "#B45309",
    "blue": "#2B6CB0",
    "grid": "#E2E8F0",
    "bg": "#FFFFFF",
    "cut_fill": "rgba(197, 48, 48, 0.16)",
    "embank_fill": "rgba(15, 118, 110, 0.16)",
}


def base_planimetric_layout(title, height=620):
    """Standardni geodetski layout sa razmerom 1:1 (Y desno, X gore)."""
    return dict(
        title=dict(text=title, font=dict(size=16, color=PALETTE["navy"])),
        xaxis=dict(
            title="Y [m]",
            gridcolor=PALETTE["grid"],
            zeroline=False,
            showline=True,
            linecolor="#CBD5E1",
        ),
        yaxis=dict(
            title="X [m]",
            gridcolor=PALETTE["grid"],
            zeroline=False,
            showline=True,
            linecolor="#CBD5E1",
            scaleanchor="x",
            scaleratio=1,
        ),
        plot_bgcolor=PALETTE["bg"],
        paper_bgcolor=PALETTE["bg"],
        height=height,
        margin=dict(l=60, r=30, t=105, b=55),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.06,
            xanchor="left",
            x=0.0,
            bgcolor="rgba(255,255,255,0.92)",
        ),
        hovermode="closest",
        clickmode="event+select",
    )


def add_clickable_points(fig, points_dict, keys, name, color, symbol="circle", size=10, textpos="top right"):
    """Dodaje klikabilne tacke sa customdata=naziv tacke radi otvaranja dijaloga."""
    xs = [float(points_dict[k][0]) for k in keys]
    ys = [float(points_dict[k][1]) for k in keys]
    fig.add_trace(
        go.Scatter(
            x=xs,
            y=ys,
            mode="markers+text",
            name=name,
            text=keys,
            textposition=textpos,
            textfont=dict(size=11, color=color),
            customdata=keys,
            marker=dict(
                size=size,
                color=color,
                symbol=symbol,
                line=dict(width=1.5, color="#FFFFFF"),
            ),
            hovertemplate=(
                "<b>Тачка %{customdata}</b><br>"
                "Y = %{x:.2f} m<br>"
                "X = %{y:.2f} m<br>"
                "<i>Кликни за детаљан рачун</i><extra></extra>"
            ),
        )
    )
