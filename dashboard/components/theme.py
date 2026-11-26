"""
KernelPulse / OS-SIM Modern UI Theme & Reusable Components
Provides typography, animated gradient surfaces, color tokens, hero banners,
status badges, and unified Plotly chart styling across all dashboard views.
"""

from typing import Optional, List, Tuple
import html
import streamlit as st
import plotly.graph_objects as go

# Cohesive Modern Engineering Color Palette
PALETTE: List[str] = [
    "#4F46E5",  # Indigo
    "#06B6D4",  # Cyan
    "#10B981",  # Emerald
    "#F59E0B",  # Amber
    "#8B5CF6",  # Violet
    "#EC4899",  # Pink
    "#EF4444",  # Rose
    "#0EA5E9",  # Sky
    "#14B8A6",  # Teal
    "#6366F1",  # Soft Indigo
]

TONE_STYLES = {
    "info": ("#EFF6FF", "#BFDBFE", "#1D4ED8", "#1E3A8A"),
    "success": ("#ECFDF5", "#A7F3D0", "#059669", "#065F46"),
    "warning": ("#FFFBEB", "#FDE68A", "#D97706", "#92400E"),
    "danger": ("#FEF2F2", "#FECACA", "#DC2626", "#991B1B"),
    "purple": ("#F5F3FF", "#DDD6FE", "#7C3AED", "#4C1D95"),
}


def inject_global_styles() -> None:
    """Injects Google Fonts, custom CSS theme tokens, micro-animations, and component styling."""
    st.markdown(
        """<style>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@500;600;700&display=swap');

:root {
  --kp-primary: #4F46E5;
  --kp-primary-dark: #3730A3;
  --kp-cyan: #06B6D4;
  --kp-emerald: #10B981;
  --kp-amber: #F59E0B;
  --kp-rose: #EF4444;
  --kp-violet: #8B5CF6;
  --kp-bg: #F4F7FB;
  --kp-surface: #FFFFFF;
  --kp-border: #E2E8F0;
  --kp-ink: #0F172A;
  --kp-muted: #64748B;
}

@keyframes kpFadeUp {
  0% { opacity: 0; transform: translateY(10px); }
  100% { opacity: 1; transform: translateY(0); }
}

@keyframes kpGradientFlow {
  0% { background-position: 0% 50%; }
  50% { background-position: 100% 50%; }
  100% { background-position: 0% 50%; }
}

@keyframes kpPulse {
  0%, 100% { transform: scale(1); box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.55); }
  50% { transform: scale(1.12); box-shadow: 0 0 0 6px rgba(16, 185, 129, 0); }
}

html, body, [data-testid="stAppViewContainer"], .stMarkdown, p, li, label, input, textarea, select {
  font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
  color: var(--kp-ink);
}

[data-testid="stAppViewContainer"] {
  background:
    radial-gradient(circle at 8% 4%, rgba(79, 70, 229, 0.08) 0%, transparent 38%),
    radial-gradient(circle at 92% 8%, rgba(6, 182, 212, 0.09) 0%, transparent 36%),
    radial-gradient(circle at 50% 96%, rgba(139, 92, 246, 0.05) 0%, transparent 40%),
    var(--kp-bg) !important;
}

[data-testid="stHeader"] {
  background: rgba(244, 247, 251, 0.72) !important;
  backdrop-filter: blur(10px);
}

/* Sidebar Surface & Navigation */
[data-testid="stSidebar"] {
  background: linear-gradient(180deg, #FFFFFF 0%, #F8FAFC 100%) !important;
  border-right: 1px solid var(--kp-border) !important;
  box-shadow: 4px 0 24px rgba(15, 23, 42, 0.03);
}

[data-testid="stSidebar"] [role="radiogroup"] {
  gap: 4px !important;
}

[data-testid="stSidebar"] [role="radiogroup"] label {
  padding: 8px 12px !important;
  border-radius: 10px !important;
  border: 1px solid transparent !important;
  transition: all 0.2s cubic-bezier(0.16, 1, 0.3, 1) !important;
  margin-bottom: 2px !important;
}

[data-testid="stSidebar"] [role="radiogroup"] label:hover {
  background: #EEF2FF !important;
  border-color: #C7D2FE !important;
  transform: translateX(3px);
}

[data-testid="stSidebar"] [role="radiogroup"] label[data-checked="true"],
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
  background: linear-gradient(135deg, #4F46E5 0%, #2563EB 100%) !important;
  color: #FFFFFF !important;
  box-shadow: 0 6px 14px -4px rgba(79, 70, 229, 0.45) !important;
}

[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p,
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) span {
  color: #FFFFFF !important;
  font-weight: 600 !important;
}

/* Headings */
h1, h2, h3, .kp-display-font {
  font-family: 'Space Grotesk', 'Plus Jakarta Sans', sans-serif !important;
  letter-spacing: -0.025em !important;
}

h1 { font-size: 1.75rem !important; font-weight: 700 !important; color: #0F172A !important; }
h2 { font-size: 1.28rem !important; font-weight: 700 !important; color: #1E293B !important; }
h3 { font-size: 1.05rem !important; font-weight: 600 !important; color: #334155 !important; }

code, pre, [data-testid="stMetricValue"], .kp-mono {
  font-family: 'JetBrains Mono', monospace !important;
}

/* Hero Banner */
.kp-hero {
  position: relative;
  overflow: hidden;
  border-radius: 16px;
  padding: 22px 26px;
  margin-bottom: 20px;
  background: linear-gradient(125deg, #0F172A 0%, #1E1B4B 48%, #0E7490 100%);
  background-size: 200% 200%;
  animation: kpFadeUp 0.45s cubic-bezier(0.16, 1, 0.3, 1), kpGradientFlow 12s ease infinite;
  border: 1px solid rgba(255, 255, 255, 0.14);
  box-shadow: 0 16px 36px -12px rgba(15, 23, 42, 0.32);
  color: #FFFFFF;
}

.kp-hero-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 16px;
}

.kp-hero-badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 4px 11px;
  border-radius: 999px;
  font-size: 0.72rem;
  font-weight: 700;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  background: rgba(255, 255, 255, 0.14);
  border: 1px solid rgba(255, 255, 255, 0.24);
  color: #E0F2FE;
  margin-bottom: 10px;
}

.kp-hero-title {
  font-family: 'Space Grotesk', sans-serif !important;
  font-size: 1.65rem;
  font-weight: 700;
  line-height: 1.2;
  color: #FFFFFF;
  margin: 0 0 6px 0;
}

.kp-hero-sub {
  font-size: 0.9rem;
  color: #CBD5E1;
  line-height: 1.45;
  max-width: 780px;
  margin: 0;
}

.kp-hero-stats {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

.kp-hero-pill {
  background: rgba(255, 255, 255, 0.10);
  backdrop-filter: blur(8px);
  border: 1px solid rgba(255, 255, 255, 0.18);
  border-radius: 12px;
  padding: 10px 14px;
  min-width: 105px;
  text-align: center;
}

.kp-hero-pill-val {
  font-family: 'JetBrains Mono', monospace !important;
  font-size: 1.05rem;
  font-weight: 700;
  color: #FFFFFF;
}

.kp-hero-pill-lbl {
  font-size: 0.68rem;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: #BAE6FD;
  margin-top: 2px;
}

/* Section Headers */
.kp-section-hdr {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 10px 14px;
  margin: 10px 0 14px 0;
  background: #FFFFFF;
  border: 1px solid var(--kp-border);
  border-left: 4px solid var(--kp-primary);
  border-radius: 10px;
  box-shadow: 0 2px 8px rgba(15, 23, 42, 0.03);
  animation: kpFadeUp 0.35s ease;
}

.kp-section-title {
  font-family: 'Space Grotesk', sans-serif !important;
  font-size: 1.05rem;
  font-weight: 700;
  color: #0F172A;
  margin: 0;
}

.kp-section-sub {
  font-size: 0.8rem;
  color: var(--kp-muted);
  margin: 2px 0 0 0;
}

.kp-badge {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 3px 10px;
  border-radius: 999px;
  font-size: 0.72rem;
  font-weight: 600;
  font-family: 'JetBrains Mono', monospace !important;
  background: #EEF2FF;
  color: #4338CA;
  border: 1px solid #C7D2FE;
}

/* Interactive Cards */
.kp-card {
  background: #FFFFFF;
  border: 1px solid var(--kp-border);
  border-radius: 14px;
  padding: 16px 18px;
  margin-bottom: 12px;
  box-shadow: 0 4px 14px -4px rgba(15, 23, 42, 0.05);
  transition: transform 0.22s ease, box-shadow 0.22s ease, border-color 0.22s ease;
  animation: kpFadeUp 0.4s ease;
}

.kp-card:hover {
  transform: translateY(-3px);
  box-shadow: 0 14px 28px -10px rgba(79, 70, 229, 0.16);
  border-color: #A5B4FC;
}

.kp-card-accent {
  height: 4px;
  border-radius: 999px;
  margin-bottom: 12px;
}

/* Metric Cards */
[data-testid="stMetric"] {
  background: #FFFFFF !important;
  border: 1px solid var(--kp-border) !important;
  border-top: 3px solid var(--kp-primary) !important;
  border-radius: 14px !important;
  padding: 14px 16px !important;
  box-shadow: 0 4px 14px -4px rgba(15, 23, 42, 0.06) !important;
  transition: transform 0.2s ease, box-shadow 0.2s ease !important;
  animation: kpFadeUp 0.4s ease;
}

[data-testid="stMetric"]:hover {
  transform: translateY(-3px);
  box-shadow: 0 12px 24px -8px rgba(79, 70, 229, 0.18) !important;
}

[data-testid="stMetricValue"] {
  font-size: 1.45rem !important;
  font-weight: 700 !important;
  color: #0F172A !important;
}

[data-testid="stMetricLabel"] {
  font-size: 0.72rem !important;
  text-transform: uppercase !important;
  letter-spacing: 0.06em !important;
  color: var(--kp-muted) !important;
  font-weight: 700 !important;
}

/* Callout Banner */
.kp-callout {
  border-radius: 12px;
  padding: 13px 16px;
  margin: 10px 0 14px 0;
  border: 1px solid;
  border-left-width: 5px;
  animation: kpFadeUp 0.35s ease;
}

.kp-callout-title {
  font-family: 'Space Grotesk', sans-serif !important;
  font-weight: 700;
  font-size: 0.94rem;
  margin-bottom: 3px;
}

.kp-callout-body {
  font-size: 0.85rem;
  line-height: 1.45;
}

/* Status Tags & Pulsing Beacon */
.status-tag {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  padding: 5px 11px;
  border-radius: 999px;
  font-size: 0.74rem;
  font-weight: 600;
  font-family: 'JetBrains Mono', monospace !important;
}

.status-tag-active {
  background: #ECFDF5;
  color: #065F46;
  border: 1px solid #6EE7B7;
}

.status-tag-standby {
  background: #EFF6FF;
  color: #1E40AF;
  border: 1px solid #93C5FD;
}

.kp-pulse-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #10B981;
  display: inline-block;
  animation: kpPulse 1.8s infinite;
}

/* Buttons */
.stButton > button, .stDownloadButton > button {
  background: linear-gradient(135deg, #4F46E5 0%, #2563EB 100%) !important;
  color: #FFFFFF !important;
  border-radius: 10px !important;
  border: none !important;
  font-size: 0.85rem !important;
  font-weight: 600 !important;
  padding: 8px 16px !important;
  box-shadow: 0 4px 12px -2px rgba(79, 70, 229, 0.35) !important;
  transition: transform 0.18s ease, box-shadow 0.18s ease, filter 0.18s ease !important;
}

.stButton > button:hover, .stDownloadButton > button:hover {
  transform: translateY(-2px) !important;
  box-shadow: 0 10px 20px -4px rgba(79, 70, 229, 0.45) !important;
  filter: brightness(1.06);
}

/* Pill-Style Modern Tabs */
.stTabs [data-baseweb="tab-list"] {
  gap: 6px !important;
  background: #E2E8F0 !important;
  padding: 5px !important;
  border-radius: 12px !important;
  border-bottom: none !important;
  margin-bottom: 14px !important;
}

.stTabs [data-baseweb="tab"] {
  border-radius: 9px !important;
  padding: 8px 16px !important;
  color: #475569 !important;
  font-size: 0.86rem !important;
  font-weight: 600 !important;
  border: none !important;
  background: transparent !important;
  transition: all 0.2s ease !important;
}

.stTabs [data-baseweb="tab"]:hover {
  color: #0F172A !important;
  background: rgba(255, 255, 255, 0.55) !important;
}

.stTabs [aria-selected="true"] {
  color: #4F46E5 !important;
  background: #FFFFFF !important;
  font-weight: 700 !important;
  box-shadow: 0 2px 8px rgba(15, 23, 42, 0.08) !important;
}

.stTabs [data-baseweb="tab-highlight"] {
  display: none !important;
}

/* Charts, DataFrames, Expanders */
[data-testid="stPlotlyChart"] {
  background: #FFFFFF;
  border: 1px solid var(--kp-border);
  border-radius: 14px;
  padding: 8px;
  box-shadow: 0 4px 16px -6px rgba(15, 23, 42, 0.06);
  animation: kpFadeUp 0.45s ease;
}

[data-testid="stDataFrame"] {
  border: 1px solid var(--kp-border) !important;
  border-radius: 12px !important;
  overflow: hidden;
  box-shadow: 0 2px 10px -4px rgba(15, 23, 42, 0.05);
}

[data-testid="stExpander"] {
  background: #FFFFFF !important;
  border: 1px solid var(--kp-border) !important;
  border-radius: 12px !important;
}

hr {
  margin: 1.25rem 0 !important;
  border-color: var(--kp-border) !important;
}
</style>""",
        unsafe_allow_html=True,
    )


def render_page_hero(
    title: str,
    subtitle: str,
    badge: str = "KERNELPULSE WORKBENCH",
    icon: str = "⚡",
    accent_start: str = "#0F172A",
    accent_mid: str = "#1E1B4B",
    accent_end: str = "#0E7490",
    stats: Optional[List[Tuple[str, str]]] = None,
) -> None:
    """Renders a modern animated gradient hero banner at the top of a page."""
    safe_title = html.escape(title)
    safe_sub = html.escape(subtitle)
    safe_badge = html.escape(badge)

    stats_html = ""
    if stats:
        pills = "".join(
            f'<div class="kp-hero-pill">'
            f'<div class="kp-hero-pill-val">{html.escape(str(val))}</div>'
            f'<div class="kp-hero-pill-lbl">{html.escape(str(lbl))}</div>'
            f'</div>'
            for lbl, val in stats
        )
        stats_html = f'<div class="kp-hero-stats">{pills}</div>'

    st.markdown(
        f'<div class="kp-hero" style="background: linear-gradient(125deg, {accent_start} 0%, {accent_mid} 50%, {accent_end} 100%); background-size: 200% 200%;">'
        f'<div class="kp-hero-row">'
        f'<div>'
        f'<div class="kp-hero-badge">{icon} {safe_badge}</div>'
        f'<div class="kp-hero-title">{safe_title}</div>'
        f'<p class="kp-hero-sub">{safe_sub}</p>'
        f'</div>'
        f'{stats_html}'
        f'</div>'
        f'</div>',
        unsafe_allow_html=True,
    )


def render_section_header(
    title: str,
    subtitle: str = "",
    badge: str = "",
    accent: str = "#4F46E5",
) -> None:
    """Renders a crisp section header bar with colored accent indicator."""
    safe_title = html.escape(title)
    sub_html = f'<p class="kp-section-sub">{html.escape(subtitle)}</p>' if subtitle else ""
    badge_html = f'<span class="kp-badge">{html.escape(badge)}</span>' if badge else ""
    st.markdown(
        f'<div class="kp-section-hdr" style="border-left-color: {accent};">'
        f'<div><div class="kp-section-title">{safe_title}</div>{sub_html}</div>'
        f'{badge_html}'
        f'</div>',
        unsafe_allow_html=True,
    )


def render_info_banner(title: str, body: str, tone: str = "info") -> None:
    """Renders a modern colored callout card."""
    bg, border, accent, ink = TONE_STYLES.get(tone, TONE_STYLES["info"])
    st.markdown(
        f'<div class="kp-callout" style="background:{bg}; border-color:{border}; border-left-color:{accent}; color:{ink};">'
        f'<div class="kp-callout-title">{html.escape(title)}</div>'
        f'<div class="kp-callout-body">{body}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )


def apply_plotly_theme(
    fig: go.Figure,
    title: Optional[str] = None,
    height: Optional[int] = None,
) -> go.Figure:
    """Applies unified KernelPulse typography, colors, and hover styling to any Plotly figure."""
    layout_kwargs = dict(
        font=dict(family="Plus Jakarta Sans, sans-serif", color="#0F172A", size=12),
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        hoverlabel=dict(
            bgcolor="#0F172A",
            bordercolor="#4F46E5",
            font=dict(family="JetBrains Mono, monospace", color="#FFFFFF", size=12),
        ),
        xaxis=dict(gridcolor="#F1F5F9", zerolinecolor="#CBD5E1"),
        yaxis=dict(gridcolor="#F1F5F9", zerolinecolor="#CBD5E1"),
    )
    if title is not None:
        layout_kwargs["title"] = dict(
            text=f"<b>{title}</b>",
            font=dict(family="Space Grotesk, sans-serif", size=16, color="#0F172A"),
        )
    if height is not None:
        layout_kwargs["height"] = height

    fig.update_layout(**layout_kwargs)
    return fig
