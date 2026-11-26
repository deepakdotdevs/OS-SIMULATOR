"""
Unit tests for KernelPulse theme helpers and Plotly theme application.
"""

from unittest.mock import patch
import plotly.graph_objects as go

from dashboard.components.theme import (
    PALETTE,
    inject_global_styles,
    render_page_hero,
    render_section_header,
    render_info_banner,
    apply_plotly_theme,
)


def test_palette_defined():
    assert len(PALETTE) >= 8
    assert all(c.startswith("#") for c in PALETTE)


def test_apply_plotly_theme():
    fig = go.Figure(go.Scatter(x=[1, 2], y=[3, 4]))
    themed = apply_plotly_theme(fig, title="Test Chart", height=320)
    assert themed is fig
    assert themed.layout.height == 320
    assert themed.layout.title.text == "<b>Test Chart</b>"
    assert themed.layout.paper_bgcolor == "#FFFFFF"


def test_theme_markdown_helpers():
    with patch("dashboard.components.theme.st.markdown") as mock_md:
        inject_global_styles()
        render_page_hero(
            title="Hero Title",
            subtitle="Hero Subtitle",
            badge="BADGE",
            stats=[("Modules", "5")],
        )
        render_section_header("Section", "Sub", badge="TAG")
        render_info_banner("Notice", "Body", tone="success")

        assert mock_md.call_count == 4
        hero_html = mock_md.call_args_list[1].args[0]
        assert "Hero Title" in hero_html
        assert "kp-hero-pill" in hero_html
