"""Colors, CSS, Plotly template and small UI helpers."""
import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

C = dict(bg="#101827", side="#172235", card="#1E293B", sky="#38BDF8",
         purple="#A78BFA", rose="#FB7185", green="#34D399", text="#F8FAFC",
         muted="#94A3B8", border="#334155", amber="#FBBF24")
CHURN_COLORS = {"Yes": C["rose"], "No": C["green"]}
RISK_COLORS = {"Low": C["green"], "Medium": C["amber"], "High": C["rose"]}

CSS = f"""
<style>
.block-container {{padding-top: 2rem; max-width: 1300px;}}
[data-testid="stSidebar"] {{background: {C['side']}; border-right: 1px solid {C['border']};}}
h1, h2, h3 {{letter-spacing: -0.01em;}}
.kpi {{background: {C['card']}; border: 1px solid {C['border']}; border-left: 4px solid var(--accent);
      border-radius: 14px; padding: 16px 18px; box-shadow: 0 4px 14px rgba(0,0,0,.25);}}
.kpi .label {{color: {C['muted']}; font-size: .8rem; text-transform: uppercase; letter-spacing: .06em;}}
.kpi .value {{font-size: 1.8rem; font-weight: 700; color: {C['text']}; line-height: 1.3;}}
.kpi .sub {{color: {C['muted']}; font-size: .78rem;}}
.pill {{display:inline-block; padding: 4px 14px; border-radius: 999px; font-weight: 700; color: #101827;}}
[data-testid="stPlotlyChart"] {{background: {C['card']}; border: 1px solid {C['border']};
      border-radius: 14px; padding: 6px;}}
</style>
"""


def apply_theme():
    axis = dict(gridcolor=C["border"], zerolinecolor=C["border"], linecolor=C["border"])
    pio.templates["churn"] = go.layout.Template(layout=dict(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=C["text"]), xaxis=axis, yaxis=axis,
        colorway=[C["sky"], C["purple"], C["rose"], C["green"], C["amber"]],
        margin=dict(l=20, r=20, t=50, b=20), legend=dict(bgcolor="rgba(0,0,0,0)")))
    pio.templates.default = "churn"
    st.markdown(CSS, unsafe_allow_html=True)


def kpi(col, label, value, sub="", accent=None):
    col.markdown(
        f'<div class="kpi" style="--accent:{accent or C["sky"]}"><div class="label">{label}</div>'
        f'<div class="value">{value}</div><div class="sub">{sub}</div></div>',
        unsafe_allow_html=True)


def pill(text, color):
    return f'<span class="pill" style="background:{color}">{text}</span>'
