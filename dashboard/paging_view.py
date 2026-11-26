"""
Interactive Virtual Memory & Page Replacement Visualizer
Renders step-by-step frame matrices, hit/fault donut charts, and Belady anomaly curves.
"""

from typing import List, Dict, Any
import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from algorithms.paging.replacers import (
    FIFOPageReplacer,
    LRUPageReplacer,
    OptimalPageReplacer,
    ClockPageReplacer,
    detect_belady_anomaly,
)
from dashboard.components.theme import (
    apply_plotly_theme,
    render_page_hero,
    render_section_header,
    render_info_banner,
)
from core.logger import activity_logger

PAGING_PRESETS: Dict[str, List[int]] = {
    "Standard Textbook Sequence": [7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2, 1, 2, 0, 1, 7, 0, 1],
    "Belady's Anomaly Demo (FIFO)": [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5],
    "High Locality Loop": [1, 2, 3, 1, 2, 3, 1, 2, 3, 4, 1, 2, 3],
    "Sequential Scan": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
}


def render_paging_view():
    """Renders the virtual memory page replacement simulator."""
    render_page_hero(
        title="Virtual Memory & Page Replacement",
        subtitle=(
            "Trace physical frame allocations step-by-step, compare Hit vs. Fault ratios, "
            "and detect Belady's Anomaly across FIFO, LRU, Optimal, and Clock algorithms."
        ),
        badge="PAGING ENGINE · BELADY DETECTOR",
        icon="📄",
        accent_start="#2E1065",
        accent_mid="#5B21B6",
        accent_end="#7C3AED",
    )

    c1, c2, c3 = st.columns([1.2, 1.2, 0.8])
    with c1:
        preset_choice = st.selectbox("Reference Sequence Preset", list(PAGING_PRESETS.keys()) + ["Custom"])
    with c2:
        algo_choice = st.selectbox(
            "Page Replacement Algorithm",
            [
                "First-In First-Out (FIFO)",
                "Least Recently Used (LRU)",
                "Optimal (OPT / Belady's Min)",
                "Clock (Second Chance)",
            ],
            index=1,
        )
    with c3:
        num_frames = st.slider("Physical Frames", min_value=1, max_value=8, value=3)

    if preset_choice in PAGING_PRESETS:
        default_str = ", ".join(map(str, PAGING_PRESETS[preset_choice]))
    else:
        default_str = "1, 2, 3, 4, 1, 2, 5"

    ref_str_input = st.text_input(
        "Page Reference String (comma-separated integers)",
        value=default_str,
        help="Enter integers separated by commas or spaces.",
    )

    clean_tokens = ref_str_input.replace(",", " ").split()
    reference_string: List[int] = []
    for t in clean_tokens:
        try:
            reference_string.append(int(t))
        except ValueError:
            continue

    if not reference_string:
        st.warning("Please provide at least one valid integer page reference.")
        return

    if "FIFO" in algo_choice:
        replacer = FIFOPageReplacer()
    elif "LRU" in algo_choice:
        replacer = LRUPageReplacer()
    elif "Optimal" in algo_choice:
        replacer = OptimalPageReplacer()
    else:
        replacer = ClockPageReplacer()

    result = replacer.simulate(reference_string, num_frames=num_frames)
    activity_logger.success("Paging", f"Simulated {len(reference_string)} refs with {algo_choice.split()[0]} ({result.page_faults} faults)")

    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("Total Requests", result.total_requests)
    m2.metric("Page Faults", result.page_faults, f"{result.fault_rate}% fault rate", delta_color="inverse")
    m3.metric("Page Hits", result.page_hits, f"{result.hit_rate}% hit rate")
    m4.metric("Physical Frames", num_frames)
    m5.metric("Algorithm", algo_choice.split()[0])

    col_matrix, col_chart = st.columns([2.4, 1.2])

    with col_matrix:
        render_section_header(
            "Frame Allocation Matrix",
            "Step-by-step physical frame residency and page eviction log.",
            badge=f"{len(result.steps)} STEPS",
            accent="#8B5CF6",
        )
        matrix_dict: Dict[str, List[Any]] = {"Step": [f"#{s.step}" for s in result.steps]}
        matrix_dict["Page Ref"] = [str(s.page) for s in result.steps]

        for f_idx in range(num_frames):
            matrix_dict[f"Frame {f_idx}"] = [
                str(s.frames[f_idx]) if s.frames[f_idx] is not None else "-"
                for s in result.steps
            ]

        matrix_dict["Status"] = [
            "HIT" if s.is_hit else f"FAULT (evicted {s.victim_page})" if s.victim_page is not None else "FAULT (cold)"
            for s in result.steps
        ]

        matrix_df = pd.DataFrame(matrix_dict)
        st.dataframe(matrix_df, use_container_width=True, hide_index=True)

    with col_chart:
        render_section_header(
            "Hit vs. Fault Ratio",
            "Memory access efficiency distribution.",
            badge=f"{result.hit_rate}% HIT",
            accent="#10B981",
        )
        pie_fig = go.Figure(
            data=[
                go.Pie(
                    labels=["Page Hits", "Page Faults"],
                    values=[result.page_hits, result.page_faults],
                    hole=0.62,
                    marker=dict(colors=["#10B981", "#EF4444"], line=dict(color="#FFFFFF", width=2)),
                    textinfo="percent+value",
                    textfont=dict(family="JetBrains Mono, monospace", size=12),
                )
            ]
        )
        pie_fig.add_annotation(
            text=f"<b>{result.hit_rate}%</b><br><span style='font-size:11px'>Hit Rate</span>",
            x=0.5,
            y=0.5,
            showarrow=False,
            font=dict(size=16, color="#0F172A", family="Space Grotesk, sans-serif"),
        )
        apply_plotly_theme(pie_fig, height=310)
        pie_fig.update_layout(
            margin=dict(l=15, r=15, t=20, b=30),
            legend=dict(orientation="h", yanchor="bottom", y=-0.12, xanchor="center", x=0.5),
        )
        st.plotly_chart(pie_fig, use_container_width=True)

    render_section_header(
        "Belady's Anomaly Analyzer (FIFO Frame Scaling)",
        "Evaluates total page faults as physical frame capacity scales from 2 to 8 frames.",
        badge="ANOMALY SCAN",
        accent="#EC4899",
    )

    analysis = detect_belady_anomaly(reference_string, min_frames=2, max_frames=8)
    frame_counts = list(analysis["frame_faults"].keys())
    fault_counts = list(analysis["frame_faults"].values())

    curve_fig = go.Figure()
    curve_fig.add_trace(
        go.Scatter(
            x=frame_counts,
            y=fault_counts,
            mode="lines+markers+text",
            text=fault_counts,
            textposition="top center",
            textfont=dict(family="JetBrains Mono, monospace", size=11, color="#4F46E5"),
            line=dict(color="#7C3AED", width=3),
            marker=dict(size=10, color="#4F46E5", line=dict(color="#FFFFFF", width=2)),
            fill="tozeroy",
            fillcolor="rgba(124, 58, 237, 0.10)",
            name="FIFO Faults",
        )
    )

    if analysis["anomaly_detected"]:
        for pt in analysis["anomaly_points"]:
            curve_fig.add_annotation(
                x=pt["to_frames"],
                y=pt["faults_after"],
                text=f"⚠️ Belady Anomaly! ({pt['faults_before']} ➔ {pt['faults_after']} faults)",
                showarrow=True,
                arrowhead=2,
                arrowcolor="#DC2626",
                bgcolor="#FEF2F2",
                bordercolor="#FECACA",
                font=dict(color="#DC2626", size=12, family="Plus Jakarta Sans, sans-serif"),
            )
        render_info_banner(
            "⚠️ Belady's Anomaly Confirmed",
            (
                f"Page faults <b>increased</b> when adding more frames: "
                f"<b>{analysis['anomaly_points'][0]['faults_before']} faults</b> at {analysis['anomaly_points'][0]['from_frames']} frames ➔ "
                f"<b>{analysis['anomaly_points'][0]['faults_after']} faults</b> at {analysis['anomaly_points'][0]['to_frames']} frames."
            ),
            tone="warning",
        )
    else:
        render_info_banner(
            "✅ Monotonic Frame Scaling",
            "No Belady's Anomaly detected on this trace: page faults decrease or remain flat as physical frames increase.",
            tone="success",
        )

    apply_plotly_theme(curve_fig, title="Page Faults vs. Physical Frame Allocation (FIFO)", height=340)
    curve_fig.update_layout(
        xaxis=dict(title="Physical Frames Allocated", dtick=1),
        yaxis=dict(title="Total Page Faults"),
        margin=dict(l=30, r=30, t=50, b=35),
    )
    st.plotly_chart(curve_fig, use_container_width=True)
