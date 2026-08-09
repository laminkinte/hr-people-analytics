"""
HR / People Analytics — Interactive Streamlit Dashboard
===========================================================

Headcount & attrition trends, department-level attrition, tenure
distribution, compensation equity by gender/level, performance mix, and
the recruiting funnel — each with a plain-language explainer built in.

Run:
    pip install -r ../requirements.txt
    streamlit run app.py
"""

import json
import os

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from theme import COLORS, PERFORMANCE_COLORS, GENDER_COLORS, PLOTLY_LAYOUT_DEFAULTS, CUSTOM_CSS

DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "dashboard_data.json")

st.set_page_config(page_title="HR People Analytics", page_icon="🧑‍🤝‍🧑", layout="wide", initial_sidebar_state="expanded")
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


@st.cache_data
def load_data():
    with open(DATA_PATH) as f:
        return json.load(f)


DATA = load_data()


def fmt_pct(n):
    return f"{n * 100:.1f}%"


def section_header(eyebrow, title, explainer=None):
    st.markdown(f'<div class="eyebrow">{eyebrow}</div>', unsafe_allow_html=True)
    st.markdown(f"### {title}")
    if explainer:
        with st.expander("💡 What is this?"):
            st.markdown(f'<div class="explainer">{explainer}</div>', unsafe_allow_html=True)
    st.write("")


def apply_layout(fig, height=320, **kwargs):
    layout = {**PLOTLY_LAYOUT_DEFAULTS, "height": height, **kwargs}
    fig.update_layout(**layout)
    return fig


with st.sidebar:
    st.markdown(
        f"""
        <div style="display:flex;align-items:center;gap:10px;margin-bottom:24px;">
            <div style="width:34px;height:34px;border-radius:9px;background:{COLORS['amber']};
                        display:flex;align-items:center;justify-content:center;
                        font-family:'Space Grotesk',sans-serif;font-weight:700;color:#0D1117;">P</div>
            <div>
                <div style="font-family:'Space Grotesk',sans-serif;font-weight:600;color:{COLORS['text']};font-size:0.95rem;">People</div>
                <div style="font-family:'IBM Plex Mono',monospace;font-size:0.65rem;color:{COLORS['muted']};">Analytics</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    page = st.radio(
        "Navigate",
        ["Overview", "Attrition", "Tenure", "Compensation Equity", "Performance", "Recruiting Funnel"],
        label_visibility="collapsed",
    )
    st.markdown("---")
    st.markdown(
        f'<div style="font-family:\'IBM Plex Mono\',monospace;font-size:0.68rem;color:{COLORS["muted"]};">'
        f'Synthetic data · 24-month simulation</div>',
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# OVERVIEW
# ---------------------------------------------------------------------------
if page == "Overview":
    meta = DATA["meta"]
    section_header(
        "At a glance", "Workforce overview",
        "Current headcount, total hires and departures over the tracked period, and how headcount is "
        "distributed across departments — the numbers a People team reports to leadership every month."
    )
    c1, c2, c3 = st.columns(3)
    c1.metric("Current headcount", f"{meta['current_headcount']:,}")
    c2.metric("Total hired (24mo)", f"{meta['total_hired_ever']:,}")
    c3.metric("Total departures (24mo)", f"{meta['total_departures']:,}")

    st.write("")
    trend_df = pd.DataFrame(DATA["headcount_trend"])
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=trend_df["month"], y=trend_df["headcount"], mode="lines", fill="tozeroy",
                              line=dict(color=COLORS["amber"], width=2.5), fillcolor="rgba(224,164,88,0.15)",
                              name="Headcount", hovertemplate="%{x}<br>%{y} employees<extra></extra>"))
    fig.update_xaxes(showgrid=False, tickfont=dict(family="IBM Plex Mono", size=10))
    fig.update_yaxes(showgrid=True, gridcolor=COLORS["border"])
    apply_layout(fig, height=280, title="Headcount over time")
    st.plotly_chart(fig, width="stretch")

    fig2 = go.Figure()
    fig2.add_trace(go.Bar(x=trend_df["month"], y=trend_df["hires"], name="Hires", marker=dict(color=COLORS["sage"])))
    fig2.add_trace(go.Bar(x=trend_df["month"], y=-trend_df["departures"], name="Departures", marker=dict(color=COLORS["rose"])))
    fig2.update_layout(barmode="relative")
    fig2.update_xaxes(showgrid=False, tickfont=dict(family="IBM Plex Mono", size=9))
    fig2.update_yaxes(showgrid=True, gridcolor=COLORS["border"])
    apply_layout(fig2, height=280, title="Hires vs. departures per month", legend=dict(orientation="h", y=-0.2, font=dict(color=COLORS["muted"])))
    st.plotly_chart(fig2, width="stretch")

    dept_df = pd.DataFrame(DATA["headcount_by_dept"])
    fig3 = go.Figure(go.Bar(x=dept_df["headcount"], y=dept_df["department"], orientation="h",
                             marker=dict(color=COLORS["sky"]), hovertemplate="%{y}<br>%{x} employees<extra></extra>"))
    fig3.update_xaxes(showgrid=True, gridcolor=COLORS["border"])
    fig3.update_yaxes(showgrid=False, autorange="reversed")
    apply_layout(fig3, height=280, title="Current headcount by department")
    st.plotly_chart(fig3, width="stretch")


# ---------------------------------------------------------------------------
# ATTRITION
# ---------------------------------------------------------------------------
elif page == "Attrition":
    section_header(
        "Retention risk", "Attrition",
        "<strong>Attrition rate</strong> is the share of employees who leave in a given period. Splitting "
        "it into <strong>voluntary</strong> (employee chose to leave — often a signal about engagement, "
        "pay, or culture) and <strong>involuntary</strong> (performance-managed out) tells very different "
        "stories about the same number. A department with high involuntary attrition may have a hiring-bar "
        "problem; high voluntary attrition points to retention or management issues."
    )
    att_df = pd.DataFrame(DATA["attrition_rate"])
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=att_df["month"], y=att_df["voluntary_rate"], mode="lines", stackgroup="one",
                              line=dict(color=COLORS["rose"], width=0.5), name="Voluntary"))
    fig.add_trace(go.Scatter(x=att_df["month"], y=att_df["involuntary_rate"], mode="lines", stackgroup="one",
                              line=dict(color=COLORS["amber_dim"], width=0.5), name="Involuntary"))
    fig.update_xaxes(showgrid=False, tickfont=dict(family="IBM Plex Mono", size=9))
    fig.update_yaxes(showgrid=True, gridcolor=COLORS["border"], tickformat=".0%")
    apply_layout(fig, height=320, title="Monthly attrition rate (voluntary vs. involuntary)",
                 legend=dict(orientation="h", y=-0.2, font=dict(color=COLORS["muted"])))
    st.plotly_chart(fig, width="stretch")

    dept_df = pd.DataFrame(DATA["attrition_by_dept"])
    fig2 = go.Figure(go.Bar(
        x=dept_df["attrition_rate"], y=dept_df["department"], orientation="h",
        marker=dict(color=[COLORS["rose"] if r > 0.25 else COLORS["amber"] if r > 0.15 else COLORS["sage"] for r in dept_df["attrition_rate"]]),
        text=dept_df["attrition_rate"].apply(fmt_pct), textposition="outside", textfont=dict(color=COLORS["text"]),
        hovertemplate="%{y}<br>%{x:.1%} cumulative attrition<extra></extra>",
    ))
    fig2.update_xaxes(showgrid=True, gridcolor=COLORS["border"], tickformat=".0%")
    fig2.update_yaxes(showgrid=False, autorange="reversed")
    apply_layout(fig2, height=320, title="24-month cumulative attrition by department")
    st.plotly_chart(fig2, width="stretch")


# ---------------------------------------------------------------------------
# TENURE
# ---------------------------------------------------------------------------
elif page == "Tenure":
    section_header(
        "Workforce composition", "Tenure distribution",
        "How long the current workforce has been at the company. A large 0-6 month bucket relative to "
        "headcount means the company is growing fast (or churning fast) — either way, it means a large "
        "share of institutional knowledge is concentrated in a small group of longer-tenured employees."
    )
    tenure_df = pd.DataFrame(DATA["tenure_distribution"])
    fig = go.Figure(go.Bar(
        x=tenure_df["bucket"], y=tenure_df["count"],
        marker=dict(color=[COLORS["rose"], COLORS["amber"], COLORS["sage"], COLORS["sky"]]),
        text=tenure_df["count"], textposition="outside", textfont=dict(color=COLORS["text"]),
    ))
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(showgrid=True, gridcolor=COLORS["border"])
    apply_layout(fig, height=340, title="Current employees by tenure bucket")
    st.plotly_chart(fig, width="stretch")


# ---------------------------------------------------------------------------
# COMPENSATION EQUITY
# ---------------------------------------------------------------------------
elif page == "Compensation Equity":
    section_header(
        "Pay equity", "Compensation by gender & level",
        "Average salary by gender, controlled for level — comparing pay <em>within</em> the same level is "
        "what matters, since comparing raw averages across an entire company conflates pay equity with "
        "role mix. A persistent gap at the same level, especially one that widens at senior levels, is "
        "what a pay-equity audit specifically looks for."
    )
    equity_df = pd.DataFrame(DATA["comp_equity"])
    level_order = ["Associate", "Mid", "Senior", "Lead/Manager"]
    equity_df["level"] = pd.Categorical(equity_df["level"], categories=level_order, ordered=True)
    equity_df = equity_df.sort_values("level")

    fig = go.Figure()
    fig.add_trace(go.Bar(x=equity_df["level"], y=equity_df["women_avg"], name="Women", marker=dict(color=GENDER_COLORS["Woman"])))
    fig.add_trace(go.Bar(x=equity_df["level"], y=equity_df["men_avg"], name="Men", marker=dict(color=GENDER_COLORS["Man"])))
    fig.update_layout(barmode="group")
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(showgrid=True, gridcolor=COLORS["border"], tickprefix="$", tickformat="~s")
    apply_layout(fig, height=340, title="Average salary by gender and level",
                 legend=dict(orientation="h", y=-0.2, font=dict(color=COLORS["muted"])))
    st.plotly_chart(fig, width="stretch")

    display_df = equity_df.copy()
    display_df["women_avg"] = display_df["women_avg"].apply(lambda v: f"${v:,.0f}")
    display_df["men_avg"] = display_df["men_avg"].apply(lambda v: f"${v:,.0f}")
    display_df["gap_pct"] = display_df["gap_pct"].apply(lambda v: f"{v*100:+.1f}%")
    display_df = display_df[["level", "women_avg", "men_avg", "gap_pct", "women_count", "men_count"]]
    display_df.columns = ["Level", "Women avg", "Men avg", "Gap (women vs. men)", "# Women", "# Men"]
    st.dataframe(display_df, width="stretch", hide_index=True)


# ---------------------------------------------------------------------------
# PERFORMANCE
# ---------------------------------------------------------------------------
elif page == "Performance":
    section_header(
        "Talent quality", "Performance distribution by department",
        "The mix of performance ratings (Exceeds / Meets / Below expectations) in each department. A "
        "department with an unusually high share of 'Below' ratings alongside high involuntary attrition "
        "often points to a hiring-bar or role-fit problem, not an individual performance issue."
    )
    perf_df = pd.DataFrame(DATA["performance_by_dept"])
    pivot = perf_df.pivot(index="department", columns="performance", values="count").fillna(0)
    pivot = pivot[[c for c in ["Below", "Meets", "Exceeds"] if c in pivot.columns]]
    pivot["total"] = pivot.sum(axis=1)
    pivot = pivot.sort_values("total", ascending=True)

    fig = go.Figure()
    for perf in ["Below", "Meets", "Exceeds"]:
        if perf in pivot.columns:
            fig.add_trace(go.Bar(y=pivot.index, x=pivot[perf], name=perf, orientation="h",
                                  marker=dict(color=PERFORMANCE_COLORS[perf])))
    fig.update_layout(barmode="stack")
    fig.update_xaxes(showgrid=True, gridcolor=COLORS["border"])
    fig.update_yaxes(showgrid=False)
    apply_layout(fig, height=340, title="Performance mix by department",
                 legend=dict(orientation="h", y=-0.2, font=dict(color=COLORS["muted"])))
    st.plotly_chart(fig, width="stretch")


# ---------------------------------------------------------------------------
# RECRUITING FUNNEL
# ---------------------------------------------------------------------------
elif page == "Recruiting Funnel":
    section_header(
        "Talent acquisition", "Recruiting funnel",
        "How candidates move from application to hire. The biggest drop is almost always Applied → "
        "Screened — most applicants never meet the baseline bar. Watching conversion at each later stage "
        "(Interviewed → Offered → Hired) is what tells recruiting whether the bottleneck is sourcing "
        "quality, interview process, or offer competitiveness."
    )
    funnel = DATA["recruiting_funnel"]
    fig = go.Figure(go.Funnel(
        y=[s["stage"] for s in funnel], x=[s["count"] for s in funnel],
        textposition="inside", textinfo="value+percent initial",
        marker=dict(color=[COLORS["border"], "#3A4658", "#5A6A80", COLORS["muted"], COLORS["amber"]]),
        connector=dict(line=dict(color=COLORS["border"], width=1)),
    ))
    apply_layout(fig, height=420)
    st.plotly_chart(fig, width="stretch")
