"""
Dashboard UI Components Package
"""

from dashboard.components.gantt import build_gantt_chart, build_comparison_barchart
from dashboard.components.theme import (
    PALETTE,
    inject_global_styles,
    render_page_hero,
    render_section_header,
    render_info_banner,
    apply_plotly_theme,
)

__all__ = [
    "PALETTE",
    "build_gantt_chart",
    "build_comparison_barchart",
    "inject_global_styles",
    "render_page_hero",
    "render_section_header",
    "render_info_banner",
    "apply_plotly_theme",
]
