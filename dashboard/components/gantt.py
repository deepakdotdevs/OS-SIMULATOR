"""
Plotly Gantt Chart & Comparative Metrics Visualizer
"""

from typing import Dict
import plotly.graph_objects as go
import pandas as pd

from algorithms.cpu.base import ScheduleResult
from dashboard.components.theme import PALETTE, apply_plotly_theme


def build_gantt_chart(result: ScheduleResult) -> go.Figure:
    """
    Renders an interactive Plotly horizontal Gantt chart from simulation timeline slices.
    """
    fig = go.Figure()

    if not result or not result.timeline:
        fig.add_annotation(
            text="No simulation trace available. Configure processes to run.",
            showarrow=False,
            font=dict(size=14, color="#64748B", family="Plus Jakarta Sans, sans-serif"),
        )
        fig.update_layout(
            xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            height=210,
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
        )
        return fig

    unique_pids = [p.pid for p in sorted(result.processes, key=lambda x: x.pid)]
    color_map: Dict[str, str] = {
        pid: PALETTE[idx % len(PALETTE)] for idx, pid in enumerate(unique_pids)
    }
    color_map["IDLE"] = "#E2E8F0"

    seen_in_legend = set()

    for s in result.timeline:
        is_idle = s.pid == "IDLE" or s.state == "IDLE"
        color = color_map.get(s.pid, "#94A3B8")
        show_legend = s.pid not in seen_in_legend and not is_idle
        if show_legend:
            seen_in_legend.add(s.pid)

        fig.add_trace(
            go.Bar(
                name=s.pid if not is_idle else "CPU Idle",
                y=["CPU Execution"],
                x=[s.duration],
                base=[s.start_time],
                orientation="h",
                marker=dict(
                    color=color,
                    line=dict(color="#FFFFFF" if not is_idle else "#94A3B8", width=2),
                ),
                text=f"<b>{s.pid}</b><br><span style='font-size:10px'>{s.duration}u</span>" if not is_idle else "IDLE",
                textposition="inside",
                insidetextanchor="middle",
                textfont=dict(
                    color="#FFFFFF" if not is_idle else "#475569",
                    size=12,
                    family="JetBrains Mono, monospace",
                ),
                customdata=[[s.pid, s.end_time, s.duration]],
                hovertemplate=(
                    "<b>Process:</b> %{customdata[0]}<br>"
                    "<b>Window:</b> [%{base}, %{customdata[1]}]<br>"
                    "<b>Duration:</b> %{customdata[2]} time units<extra></extra>"
                ),
                showlegend=show_legend,
            )
        )

    max_time = result.total_time
    tick_step = max(1, max_time // 20)

    apply_plotly_theme(fig, title=f"CPU Execution Timeline · {result.algorithm_name}", height=255)
    fig.update_layout(
        barmode="stack",
        xaxis=dict(
            title="Simulation Time Units",
            dtick=tick_step,
            range=[0, max(max_time + 1, 10)],
            showgrid=True,
            gridcolor="#F1F5F9",
            zeroline=True,
            zerolinecolor="#94A3B8",
        ),
        yaxis=dict(
            title="",
            showticklabels=False,
            showgrid=False,
        ),
        margin=dict(l=30, r=30, t=55, b=40),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.06,
            xanchor="right",
            x=1,
        ),
    )

    return fig


def build_comparison_barchart(comparison_df: pd.DataFrame) -> go.Figure:
    """
    Renders grouped bar chart comparing Average Waiting Time and Turnaround Time across algorithms.
    """
    fig = go.Figure()

    if comparison_df is None or comparison_df.empty:
        return fig

    fig.add_trace(
        go.Bar(
            name="Avg Waiting Time",
            x=comparison_df["Algorithm"],
            y=comparison_df["Avg Waiting Time"],
            marker=dict(color="#4F46E5", line=dict(color="#3730A3", width=1)),
            text=comparison_df["Avg Waiting Time"],
            textposition="auto",
            textfont=dict(family="JetBrains Mono, monospace", size=11),
        )
    )

    fig.add_trace(
        go.Bar(
            name="Avg Turnaround Time",
            x=comparison_df["Algorithm"],
            y=comparison_df["Avg Turnaround Time"],
            marker=dict(color="#06B6D4", line=dict(color="#0E7490", width=1)),
            text=comparison_df["Avg Turnaround Time"],
            textposition="auto",
            textfont=dict(family="JetBrains Mono, monospace", size=11),
        )
    )

    apply_plotly_theme(fig, title="Multi-Algorithm Efficiency Leaderboard", height=420)
    fig.update_layout(
        barmode="group",
        xaxis=dict(
            title="Algorithm",
            tickangle=-22,
            showgrid=False,
        ),
        yaxis=dict(
            title="Time Units (Lower is Better)",
            showgrid=True,
            gridcolor="#F1F5F9",
        ),
        margin=dict(l=40, r=40, t=55, b=100),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
        ),
    )

    return fig
