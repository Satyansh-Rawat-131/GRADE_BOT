"""
dashboard.py

Streamlit analytics dashboard for the Automated Training Performance
Management System (ML & Agentic AI Summer Training).

Run with:
    streamlit run dashboard.py

Reads processed CSVs from data/processed/ (produced by main.py / api.py).
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from pathlib import Path

# ─────────────────────────────────────────────────────────────────────────
# Page config
# ─────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="LIET Training Performance",
    page_icon="◆",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────────────────────────────────
# Theme — near-black command-center palette, electric violet + amber accents
# ─────────────────────────────────────────────────────────────────────────
BG = "#08090D"
PANEL = "#111319"
LINE = "#23262F"
INK = "#EDEDF2"
MUTED = "#787E8C"
VIOLET = "#8B5CF6"
AMBER = "#F5A623"
CYAN = "#22D3EE"
RED = "#F0546B"
GREEN = "#34D399"

GRADE_COLORS = {"A+": GREEN, "A": CYAN, "B": AMBER, "C": "#FB923C", "F": RED}

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=IBM+Plex+Mono:wght@400;500;600&display=swap');

[data-testid="stAppViewContainer"] {{ background: {BG}; }}
[data-testid="stSidebar"] {{ background: {PANEL} !important; border-right: 1px solid {LINE}; }}
[data-testid="stSidebar"] * {{ color: {INK} !important; font-family: 'Space Grotesk', sans-serif; }}
#MainMenu, footer, header {{ visibility: hidden; }}
html, body, [class*="css"] {{ font-family: 'Space Grotesk', sans-serif; color: {INK}; }}

.eyebrow {{
    font-family: 'IBM Plex Mono', monospace;
    font-size: 11px;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    color: {VIOLET};
    margin-bottom: 6px;
}}
.hero {{ font-size: 30px; font-weight: 700; color: {INK}; margin-bottom: 22px; }}

.stat {{
    background: {PANEL};
    border: 1px solid {LINE};
    border-top: 2px solid {VIOLET};
    padding: 16px 18px;
}}
.stat-num {{
    font-family: 'IBM Plex Mono', monospace;
    font-size: 28px;
    font-weight: 600;
    color: {INK};
    line-height: 1;
}}
.stat-lbl {{ font-size: 11px; color: {MUTED}; margin-top: 6px; text-transform: uppercase; letter-spacing: 0.06em; }}

.blk-hdr {{
    font-family: 'IBM Plex Mono', monospace;
    font-size: 12px;
    color: {MUTED};
    letter-spacing: 0.1em;
    text-transform: uppercase;
    margin: 26px 0 10px 0;
}}

.person {{
    display: grid;
    grid-template-columns: 26px 1fr auto auto;
    align-items: center;
    gap: 12px;
    padding: 9px 14px;
    background: {PANEL};
    border: 1px solid {LINE};
    border-left: 3px solid {VIOLET};
    margin-bottom: 6px;
}}
.person.flag {{ border-left-color: {RED}; }}
.p-rank {{ font-family: 'IBM Plex Mono', monospace; color: {MUTED}; font-size: 12px; }}
.p-name {{ font-size: 13.5px; font-weight: 500; }}
.p-pct {{ font-family: 'IBM Plex Mono', monospace; font-size: 13px; }}
.p-chip {{ font-family: 'IBM Plex Mono', monospace; font-size: 10px; font-weight: 600;
           padding: 2px 8px; color: {BG}; }}

.idcard {{
    background: {PANEL};
    border: 1px solid {LINE};
    border-left: 3px solid {VIOLET};
    padding: 22px 26px;
    margin-bottom: 20px;
    display: flex;
    justify-content: space-between;
    align-items: center;
}}
.idcard-name {{ font-size: 24px; font-weight: 700; }}
.idcard-email {{ font-family: 'IBM Plex Mono', monospace; font-size: 12px; color: {MUTED}; margin-top: 3px; }}
.idcard-grade {{ font-family: 'IBM Plex Mono', monospace; font-size: 30px; font-weight: 700; }}

div[data-baseweb="tab-list"] {{ gap: 2px; border-bottom: 1px solid {LINE}; }}
</style>
""", unsafe_allow_html=True)

PLOTLY_THEME = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="IBM Plex Mono", color=MUTED, size=11),
    margin=dict(l=0, r=0, t=20, b=0),
)


# ─────────────────────────────────────────────────────────────────────────
# Data loading
# ─────────────────────────────────────────────────────────────────────────
@st.cache_data(ttl=60)
def load_data():
    master_path = Path("data/processed/master_performance.csv")
    module_path = Path("data/processed/module_summary.csv")
    daily_path = Path("data/processed/daily_performance.csv")
    if not master_path.exists():
        return None, None, None
    master = pd.read_csv(master_path)
    module = pd.read_csv(module_path) if module_path.exists() else pd.DataFrame()
    daily = pd.read_csv(daily_path) if daily_path.exists() else pd.DataFrame()
    return master, module, daily


def stat(col, num, lbl, color=VIOLET):
    with col:
        st.markdown(f"""<div class="stat" style="border-top-color:{color}">
            <div class="stat-num">{num}</div><div class="stat-lbl">{lbl}</div></div>""",
            unsafe_allow_html=True)


with st.sidebar:
    st.markdown("<div style='font-size:18px;font-weight:700;'>◆ LIET COMMAND</div>", unsafe_allow_html=True)
    st.markdown("<div style='font-family:IBM Plex Mono;font-size:11px;color:#787E8C;margin-bottom:20px;'>ML & AGENTIC AI TRAINING</div>", unsafe_allow_html=True)
    page = st.radio("Navigate", ["Cohort Overview", "My Grade Card"], label_visibility="collapsed")
    st.markdown("---")
    st.caption("Data refreshes every 60s.")

master, module, daily = load_data()

if master is None:
    st.error("No processed data found. Run `python main.py` first.")
    st.stop()


# ═════════════════════════════════════════════════════════════════════════
# COHORT OVERVIEW
# ═════════════════════════════════════════════════════════════════════════
if page == "Cohort Overview":
    st.markdown('<div class="eyebrow">Live Cohort Telemetry</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero">Performance Command Center</div>', unsafe_allow_html=True)

    with st.sidebar:
        st.markdown("**Filter**")
        grade_filter = st.multiselect("Grade", sorted(master["grade"].unique()), default=[])

    view = master if not grade_filter else master[master["grade"].isin(grade_filter)]

    c1, c2, c3, c4, c5 = st.columns(5)
    stat(c1, len(view), "Students", VIOLET)
    stat(c2, f"{view['avg_percentage'].mean():.1f}%", "Cohort Avg", CYAN)
    stat(c3, f"{view['avg_percentage'].max():.1f}%", "Top Score", GREEN)
    stat(c4, int((view['grade'] == 'A+').sum()), "A+ Count", AMBER)
    stat(c5, int((view['avg_percentage'] < 55).sum()), "Flagged", RED)

    tab1, tab2, tab3 = st.tabs(["OVERVIEW", "RANKINGS", "DATA"])

    with tab1:
        col_a, col_b = st.columns([1, 1.4])

        with col_a:
            st.markdown('<div class="blk-hdr">Grade Split</div>', unsafe_allow_html=True)
            gcounts = view["grade"].value_counts()
            fig = go.Figure(go.Pie(
                labels=gcounts.index, values=gcounts.values, hole=0.62,
                marker=dict(colors=[GRADE_COLORS.get(g, MUTED) for g in gcounts.index],
                            line=dict(color=BG, width=3)),
                textfont=dict(color=INK, size=12), textinfo="label+value",
            ))
            fig.update_layout(**PLOTLY_THEME, height=290, showlegend=False,
                               annotations=[dict(text=f"{len(view)}<br>total", x=0.5, y=0.5,
                                                  showarrow=False, font=dict(size=14, color=INK))])
            st.plotly_chart(fig, use_container_width=True)

        with col_b:
            st.markdown('<div class="blk-hdr">Score Spread</div>', unsafe_allow_html=True)
            fig = go.Figure(go.Violin(
                x=view["avg_percentage"], line_color=VIOLET, fillcolor="rgba(139,92,246,0.2)",
                points="all", pointpos=0, jitter=0.4,
                marker=dict(color=CYAN, size=4, opacity=0.6), orientation="h",
            ))
            fig.update_layout(**PLOTLY_THEME, height=290,
                               xaxis=dict(title="Average %", gridcolor=LINE, showgrid=True),
                               yaxis=dict(showticklabels=False))
            st.plotly_chart(fig, use_container_width=True)

        if not module.empty:
            st.markdown('<div class="blk-hdr">Module Load — Treemap</div>', unsafe_allow_html=True)
            mod_avg = module.groupby("module")["module_percentage"].mean().reset_index()
            mod_avg.columns = ["module", "avg_pct"]
            fig = go.Figure(go.Treemap(
                labels=mod_avg["module"], parents=[""] * len(mod_avg),
                values=mod_avg["avg_pct"],
                marker=dict(colors=mod_avg["avg_pct"],
                            colorscale=[[0, RED], [0.5, AMBER], [1, GREEN]],
                            line=dict(color=BG, width=2)),
                text=[f"{m}<br>{v:.1f}%" for m, v in zip(mod_avg["module"], mod_avg["avg_pct"])],
                textinfo="text", textfont=dict(color=BG, size=13, family="Space Grotesk"),
            ))
            fig.update_layout(**PLOTLY_THEME, height=280)
            st.plotly_chart(fig, use_container_width=True)

    with tab2:
        lb_col, weak_col = st.columns(2, gap="large")

        with lb_col:
            st.markdown('<div class="blk-hdr">Top Performers</div>', unsafe_allow_html=True)
            for _, row in view.sort_values("avg_percentage", ascending=False).head(10).iterrows():
                gcolor = GRADE_COLORS.get(str(row["grade"]), MUTED)
                st.markdown(f"""
                <div class="person">
                    <div class="p-rank">#{int(row['rank'])}</div>
                    <div class="p-name">{row['name']}</div>
                    <div class="p-pct" style="color:{CYAN}">{row['avg_percentage']}%</div>
                    <div class="p-chip" style="background:{gcolor}">{row['grade']}</div>
                </div>""", unsafe_allow_html=True)

        with weak_col:
            st.markdown('<div class="blk-hdr">Flagged — Below 55%</div>', unsafe_allow_html=True)
            weak = view[view["avg_percentage"] < 55].sort_values("avg_percentage")
            if weak.empty:
                st.markdown(f"<div style='color:{MUTED};font-size:13px;'>No flagged students in this view.</div>", unsafe_allow_html=True)
            else:
                for _, row in weak.iterrows():
                    gcolor = GRADE_COLORS.get(str(row["grade"]), MUTED)
                    st.markdown(f"""
                    <div class="person flag">
                        <div class="p-rank">#{int(row['rank'])}</div>
                        <div class="p-name">{row['name']}</div>
                        <div class="p-pct" style="color:{RED}">{row['avg_percentage']}%</div>
                        <div class="p-chip" style="background:{gcolor}">{row['grade']}</div>
                    </div>""", unsafe_allow_html=True)

    with tab3:
        st.markdown('<div class="blk-hdr">Raw Records</div>', unsafe_allow_html=True)
        search = st.text_input("Search", placeholder="name or email…", label_visibility="collapsed")
        cols = ["rank", "name", "email", "quizzes_attempted", "avg_percentage", "final_percentile", "grade"]
        table = view[cols].copy()
        if search:
            m = table["name"].str.contains(search, case=False, na=False) | table["email"].str.contains(search, case=False, na=False)
            table = table[m]
        st.dataframe(
            table.set_index("rank"), use_container_width=True, height=440,
            column_config={
                "avg_percentage": st.column_config.ProgressColumn("Average %", min_value=0, max_value=100, format="%.1f%%"),
                "final_percentile": st.column_config.NumberColumn("Percentile", format="%.1f"),
            },
        )


# ═════════════════════════════════════════════════════════════════════════
# MY GRADE CARD
# ═════════════════════════════════════════════════════════════════════════
else:
    st.markdown('<div class="eyebrow">Self-Service Lookup</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero">My Grade Card</div>', unsafe_allow_html=True)

    email_input = st.text_input("Email", placeholder="yourname@liet.in", label_visibility="collapsed")
    if not email_input:
        st.info("Enter the email you used for quiz submissions.")
        st.stop()

    email_query = email_input.strip().lower()
    student = master[master["email"] == email_query]
    if student.empty:
        st.error(f"No record for `{email_input}`.")
        st.stop()

    row = student.iloc[0]
    grade = str(row["grade"])
    gcolor = GRADE_COLORS.get(grade, MUTED)
    total = len(master)

    st.markdown(f"""
    <div class="idcard" style="border-left-color:{gcolor}">
        <div>
            <div class="idcard-name">{row['name']}</div>
            <div class="idcard-email">{row['email']}</div>
        </div>
        <div class="idcard-grade" style="color:{gcolor}">{grade}</div>
    </div>""", unsafe_allow_html=True)

    m1, m2, m3 = st.columns(3)
    stat(m1, f"{row['avg_percentage']}%", "Average Score", CYAN)
    stat(m2, f"#{int(row['rank'])} / {total}", "Rank", VIOLET)
    stat(m3, f"{row['final_percentile']}", "Percentile", AMBER)

    if not module.empty:
        student_modules = module[module["email"] == email_query]
        if not student_modules.empty:
            st.markdown('<div class="blk-hdr">Module Radar</div>', unsafe_allow_html=True)
            fig = go.Figure()
            fig.add_trace(go.Scatterpolar(
                r=student_modules["module_percentage"], theta=student_modules["module"],
                fill="toself", line_color=VIOLET, fillcolor="rgba(139,92,246,0.3)",
            ))
            fig.update_layout(
                **PLOTLY_THEME, height=340, showlegend=False,
                polar=dict(
                    bgcolor="rgba(0,0,0,0)",
                    radialaxis=dict(range=[0, 100], gridcolor=LINE, tickfont=dict(color=MUTED, size=9)),
                    angularaxis=dict(gridcolor=LINE, tickfont=dict(color=INK, size=11)),
                ),
            )
            st.plotly_chart(fig, use_container_width=True)

            mod_display = student_modules[["module", "marks_scored", "marks_possible",
                                            "module_percentage", "module_percentile"]].copy()
            mod_display.columns = ["Module", "Scored", "Out of", "Percentage", "Percentile"]
            st.dataframe(mod_display.set_index("Module"), use_container_width=True)

    st.markdown('<div class="blk-hdr">Cohort Position</div>', unsafe_allow_html=True)
    fig = go.Figure()
    fig.add_trace(go.Histogram(x=master["avg_percentage"], marker_color=LINE, nbinsx=15))
    fig.add_vline(x=row["avg_percentage"], line_color=gcolor, line_width=2, line_dash="dash",
                  annotation_text=f"You — {row['avg_percentage']}%", annotation_font_color=gcolor)
    fig.update_layout(**PLOTLY_THEME, height=230, showlegend=False,
                       xaxis=dict(title="Average %", gridcolor=LINE, showgrid=False),
                       yaxis=dict(title="Students", gridcolor=LINE, showgrid=True))
    st.plotly_chart(fig, use_container_width=True)