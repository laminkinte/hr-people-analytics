"""Design tokens for HR / People Analytics — a warm navy/amber corporate
palette distinct from the other dashboards in this portfolio."""

COLORS = {
    "bg": "#0D1117",
    "surface_solid": "#151B24",
    "surface_elevated": "#1B2330",
    "border": "#2A3441",
    "text": "#F0EDE6",
    "muted": "#8D96A3",
    "amber": "#E0A458",
    "amber_dim": "#A87838",
    "plum": "#B07AA8",
    "sage": "#7FA88F",
    "rose": "#D97D7D",
    "sky": "#6FA8C9",
}

PERFORMANCE_COLORS = {"Exceeds": "#7FA88F", "Meets": "#6FA8C9", "Below": "#D97D7D"}
GENDER_COLORS = {"Woman": "#B07AA8", "Man": "#6FA8C9"}
FUNNEL_COLOR_SCALE = ["#2A3441", "#3A4658", "#5A6A80", "#8D96A3", "#E0A458"]

PLOTLY_LAYOUT_DEFAULTS = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Inter, ui-sans-serif, sans-serif", color=COLORS["muted"], size=12),
    margin=dict(l=10, r=10, t=30, b=10),
    legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color=COLORS["muted"])),
    hoverlabel=dict(
        bgcolor=COLORS["surface_elevated"],
        bordercolor=COLORS["border"],
        font=dict(family="IBM Plex Mono, monospace", color=COLORS["text"]),
    ),
)

CUSTOM_CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=Inter:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500&display=swap');

html, body, [class*="css"] {{ font-family: 'Inter', ui-sans-serif, system-ui, sans-serif; }}
.stApp {{ background-color: {COLORS['bg']}; }}

section[data-testid="stSidebar"] {{
    background-color: {COLORS['surface_solid']};
    border-right: 1px solid {COLORS['border']};
}}

h1, h2, h3 {{ font-family: 'Space Grotesk', ui-sans-serif, sans-serif !important; color: {COLORS['text']} !important; }}

div[data-testid="stMetric"] {{
    background-color: {COLORS['surface_solid']};
    border: 1px solid {COLORS['border']};
    border-radius: 16px;
    padding: 16px 18px;
}}
div[data-testid="stMetricLabel"] {{ color: {COLORS['muted']} !important; font-family: 'Inter', sans-serif !important; font-size: 0.78rem !important; }}
div[data-testid="stMetricValue"] {{ color: {COLORS['text']} !important; font-family: 'Space Grotesk', sans-serif !important; }}
div[data-testid="stMetricDelta"] {{ font-family: 'IBM Plex Mono', monospace !important; }}

.eyebrow {{
    font-family: 'IBM Plex Mono', monospace; font-size: 0.72rem; letter-spacing: 0.14em;
    text-transform: uppercase; color: {COLORS['amber']}; margin-bottom: 2px;
}}

.explainer {{
    background-color: {COLORS['surface_elevated']};
    border: 1px solid {COLORS['border']};
    border-radius: 12px; padding: 14px 18px; color: {COLORS['muted']};
    font-size: 0.88rem; line-height: 1.55; margin-bottom: 18px;
}}
.explainer strong {{ color: {COLORS['text']}; }}

div[data-testid="stDataFrame"] {{ border: 1px solid {COLORS['border']}; border-radius: 12px; overflow: hidden; }}

button[data-baseweb="tab"] {{ font-family: 'Inter', sans-serif; color: {COLORS['muted']}; }}
button[data-baseweb="tab"][aria-selected="true"] {{ color: {COLORS['amber']} !important; }}
div[data-baseweb="tab-highlight"] {{ background-color: {COLORS['amber']} !important; }}

.seg-card {{
    background-color: {COLORS['surface_solid']};
    border: 1px solid {COLORS['border']};
    border-radius: 14px; padding: 14px 16px; height: 100%;
}}
.seg-title {{ font-family: 'Inter', sans-serif; font-size: 0.85rem; color: {COLORS['text']}; display:flex; align-items:center; gap:8px; margin-bottom: 6px; }}
.seg-dot {{ width: 9px; height: 9px; border-radius: 50%; display: inline-block; }}
.seg-value {{ font-family: 'Space Grotesk', sans-serif; font-size: 1.4rem; color: {COLORS['text']}; font-weight: 600; }}
.seg-sub {{ font-family: 'IBM Plex Mono', monospace; font-size: 0.72rem; color: {COLORS['muted']}; margin-top: 4px; }}
</style>
"""
