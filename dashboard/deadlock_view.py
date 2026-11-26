"""
Interactive Deadlock Management Visualizer (Banker's Algorithm & Graph Detection).
"""

from typing import Dict, List, Tuple
import copy
import math
import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from algorithms.deadlock.base import DeadlockState
from algorithms.deadlock.banker import BankerAlgorithm
from algorithms.deadlock.detection import DeadlockDetector
from dashboard.components.theme import (
    apply_plotly_theme,
    render_page_hero,
    render_section_header,
    render_info_banner,
)
from core.logger import activity_logger


PRESETS: Dict[str, Dict] = {
    "Silberschatz Textbook (Safe State)": {
        "processes": ["P0", "P1", "P2", "P3", "P4"],
        "resources": ["A", "B", "C"],
        "allocation": {
            "P0": {"A": 0, "B": 1, "C": 0},
            "P1": {"A": 2, "B": 0, "C": 0},
            "P2": {"A": 3, "B": 0, "C": 2},
            "P3": {"A": 2, "B": 1, "C": 1},
            "P4": {"A": 0, "B": 0, "C": 2},
        },
        "max_matrix": {
            "P0": {"A": 7, "B": 5, "C": 3},
            "P1": {"A": 3, "B": 2, "C": 2},
            "P2": {"A": 9, "B": 0, "C": 2},
            "P3": {"A": 2, "B": 2, "C": 2},
            "P4": {"A": 4, "B": 3, "C": 3},
        },
        "available": {"A": 3, "B": 3, "C": 2},
        "request": {
            "P0": {"A": 0, "B": 0, "C": 0},
            "P1": {"A": 1, "B": 0, "C": 2},
            "P2": {"A": 0, "B": 0, "C": 0},
            "P3": {"A": 0, "B": 0, "C": 0},
            "P4": {"A": 0, "B": 0, "C": 0},
        },
    },
    "Resource-Constrained (Unsafe / Deadlock)": {
        "processes": ["P0", "P1", "P2", "P3"],
        "resources": ["A", "B"],
        "allocation": {
            "P0": {"A": 2, "B": 0},
            "P1": {"A": 1, "B": 2},
            "P2": {"A": 0, "B": 1},
            "P3": {"A": 1, "B": 1},
        },
        "max_matrix": {
            "P0": {"A": 4, "B": 2},
            "P1": {"A": 3, "B": 3},
            "P2": {"A": 2, "B": 2},
            "P3": {"A": 2, "B": 2},
        },
        "available": {"A": 0, "B": 0},
        "request": {
            "P0": {"A": 1, "B": 1},
            "P1": {"A": 1, "B": 0},
            "P2": {"A": 1, "B": 0},
            "P3": {"A": 0, "B": 1},
        },
    },
    "Cyclic Dependency Deadlock (WFG)": {
        "processes": ["P0", "P1", "P2"],
        "resources": ["R0", "R1"],
        "allocation": {
            "P0": {"R0": 1, "R1": 0},
            "P1": {"R0": 0, "R1": 1},
            "P2": {"R0": 1, "R1": 1},
        },
        "max_matrix": {
            "P0": {"R0": 2, "R1": 2},
            "P1": {"R0": 2, "R1": 2},
            "P2": {"R0": 2, "R1": 2},
        },
        "available": {"R0": 0, "R1": 0},
        "request": {
            "P0": {"R0": 0, "R1": 1},
            "P1": {"R0": 1, "R1": 0},
            "P2": {"R0": 1, "R1": 1},
        },
    },
}


def build_wfg_figure(processes: List[str], edges: List[Tuple[str, str]], deadlocked: List[str]) -> go.Figure:
    """Builds a circular directed Wait-For Graph diagram with Plotly."""
    n = max(1, len(processes))
    positions = {}
    for i, p in enumerate(processes):
        angle = 2 * math.pi * i / n
        positions[p] = (math.cos(angle), math.sin(angle))

    fig = go.Figure()

    for u, v in edges:
        x0, y0 = positions[u]
        x1, y1 = positions[v]
        is_cycle_edge = u in deadlocked and v in deadlocked
        fig.add_annotation(
            x=x1,
            y=y1,
            ax=x0,
            ay=y0,
            xref="x",
            yref="y",
            axref="x",
            ayref="y",
            showarrow=True,
            arrowhead=3,
            arrowsize=1.6,
            arrowwidth=2.5 if is_cycle_edge else 1.8,
            arrowcolor="#EF4444" if is_cycle_edge else "#64748B",
            opacity=0.9,
        )

    node_x = [positions[p][0] for p in processes]
    node_y = [positions[p][1] for p in processes]
    node_colors = ["#EF4444" if p in deadlocked else "#10B981" for p in processes]
    hover_texts = [f"<b>{p}</b>: {'DEADLOCKED' if p in deadlocked else 'SAFE'}" for p in processes]

    fig.add_trace(
        go.Scatter(
            x=node_x,
            y=node_y,
            mode="markers+text",
            text=processes,
            textposition="middle center",
            textfont=dict(color="#FFFFFF", size=13, family="JetBrains Mono, monospace"),
            hoverinfo="text",
            hovertext=hover_texts,
            marker=dict(
                size=46,
                color=node_colors,
                line=dict(width=3, color="#FFFFFF"),
            ),
        )
    )

    apply_plotly_theme(fig, title="Wait-For Dependency Graph (WFG)", height=390)
    fig.update_layout(
        showlegend=False,
        hovermode="closest",
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[-1.45, 1.45]),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[-1.45, 1.45]),
        margin=dict(l=20, r=20, t=50, b=20),
        plot_bgcolor="#F8FAFC",
    )
    return fig


def render_deadlock_view() -> None:
    """Renders the Deadlock Management dashboard page."""
    render_page_hero(
        title="Deadlock Avoidance & Detection",
        subtitle=(
            "Verify system safety using Dijkstra's Banker's Algorithm, test dynamic resource-request "
            "allocations, and detect directed Wait-For Graph (WFG) cycles."
        ),
        badge="BANKER'S ALGORITHM · WFG CYCLE DETECTOR",
        icon="🔒",
        accent_start="#450A0A",
        accent_mid="#991B1B",
        accent_end="#DC2626",
    )

    chosen_preset = st.selectbox("Scenario Preset", list(PRESETS.keys()), index=0)

    cfg = copy.deepcopy(PRESETS[chosen_preset])
    processes = cfg["processes"]
    resources = cfg["resources"]

    state = DeadlockState(
        processes=processes,
        resources=resources,
        allocation=cfg["allocation"],
        max_matrix=cfg["max_matrix"],
        available=cfg["available"],
    )

    tab_banker, tab_detect = st.tabs(["🏦 Banker's Algorithm (Avoidance)", "🕸️ Wait-For Graph (Detection)"])

    with tab_banker:
        render_section_header(
            "System Matrices & Available Resources",
            "Live view of Available, Allocation, Max Claim, and Need (Max - Allocation) matrices.",
            badge=f"{len(processes)} PROCESSES · {len(resources)} RESOURCES",
            accent="#4F46E5",
        )

        col_avail, col_alloc, col_max, col_need = st.columns(4)

        with col_avail:
            st.markdown("**Available Vector**")
            st.dataframe(pd.DataFrame([state.available]), use_container_width=True)

        with col_alloc:
            st.markdown("**Allocation Matrix**")
            st.dataframe(pd.DataFrame.from_dict(state.allocation, orient="index"), use_container_width=True)

        with col_max:
            st.markdown("**Max Claim Matrix**")
            st.dataframe(pd.DataFrame.from_dict(state.max_matrix, orient="index"), use_container_width=True)

        with col_need:
            st.markdown("**Need Matrix** *(Max - Alloc)*")
            st.dataframe(pd.DataFrame.from_dict(state.get_need_matrix(), orient="index"), use_container_width=True)

        banker = BankerAlgorithm(state)
        safety_result = banker.check_safety()
        activity_logger.success("Deadlock", f"Checked Banker safety: safe={safety_result.is_safe}")

        render_section_header(
            "Safety Verification",
            "Determines whether a deadlock-free execution order exists for all processes.",
            badge="SAFE" if safety_result.is_safe else "UNSAFE",
            accent="#10B981" if safety_result.is_safe else "#EF4444",
        )

        if safety_result.is_safe:
            seq_display = " ➔ ".join([f"<b>{p}</b>" for p in safety_result.safe_sequence])
            render_info_banner(
                "✅ SAFE STATE CONFIRMED",
                f"System is deadlock-free. Safe execution sequence: {seq_display}",
                tone="success",
            )
        else:
            render_info_banner(
                "❌ UNSAFE STATE DETECTED",
                safety_result.message,
                tone="danger",
            )

        with st.expander("📝 View Step-by-Step Safety Algorithm Execution Trace", expanded=True):
            if safety_result.steps:
                trace_rows = [
                    {
                        "Step": s.step_number,
                        "Process": s.process_id,
                        "Work Before": str(s.work_before),
                        "Need": str(s.need),
                        "Allocation Released": str(s.allocation),
                        "Work After": str(s.work_after),
                    }
                    for s in safety_result.steps
                ]
                st.dataframe(pd.DataFrame(trace_rows), use_container_width=True, hide_index=True)
            else:
                st.warning("No process could satisfy its needs with the initial Available resources.")

        render_section_header(
            "Interactive Resource-Request Evaluation",
            "Simulate a dynamic runtime resource request to verify if Banker's Algorithm grants or blocks it.",
            badge="REQUEST SIMULATOR",
            accent="#06B6D4",
        )

        c_req_p, c_req_vals = st.columns([1, 2])
        with c_req_p:
            req_process = st.selectbox("Requesting Process", processes, index=1 if len(processes) > 1 else 0)

        with c_req_vals:
            req_inputs = {}
            col_res = st.columns(len(resources))
            for i, r in enumerate(resources):
                with col_res[i]:
                    max_allowable = state.get_need_matrix()[req_process].get(r, 0)
                    req_inputs[r] = st.number_input(
                        f"Req {r} (Max Need: {max_allowable})",
                        min_value=0,
                        max_value=max(10, max_allowable),
                        value=min(1, max_allowable),
                        key=f"req_{r}",
                    )

        if st.button("Evaluate Resource Request", type="primary"):
            req_res = banker.request_resources(req_process, req_inputs)
            if req_res.granted:
                render_info_banner(
                    "🎉 Request GRANTED",
                    f"{req_res.reason}"
                    + (
                        f"<br>Safe sequence post-allocation: <code>&lt;{', '.join(req_res.safety_result.safe_sequence)}&gt;</code>"
                        if req_res.safety_result
                        else ""
                    ),
                    tone="success",
                )
            else:
                render_info_banner("🚫 Request REJECTED", req_res.reason, tone="danger")

    with tab_detect:
        render_section_header(
            "Matrix Deadlock Detection & Wait-For Dependency Graph",
            "Evaluates pending request matrices and directed Wait-For Graph cycles without advance claims.",
            badge="CYCLE DETECTOR",
            accent="#EF4444",
        )

        col_det_alloc, col_det_req, col_det_avail = st.columns(3)
        with col_det_alloc:
            st.markdown("**Current Allocation**")
            st.dataframe(pd.DataFrame.from_dict(cfg["allocation"], orient="index"), use_container_width=True)

        with col_det_req:
            st.markdown("**Pending Requests**")
            st.dataframe(pd.DataFrame.from_dict(cfg["request"], orient="index"), use_container_width=True)

        with col_det_avail:
            st.markdown("**Available Resources**")
            st.dataframe(pd.DataFrame([cfg["available"]]), use_container_width=True)

        detector = DeadlockDetector(
            processes=processes,
            resources=resources,
            allocation=cfg["allocation"],
            request=cfg["request"],
            available=cfg["available"],
        )
        det_result = detector.detect_matrix()

        if det_result.has_deadlock:
            deadlocked_str = ", ".join([f"<b>{p}</b>" for p in det_result.deadlocked_processes])
            cycles_html = ""
            if det_result.cycles:
                cycles_str = " | ".join([" ➔ ".join(c) for c in det_result.cycles])
                cycles_html = f"<br>🔄 <b>Culprit Dependency Cycle(s):</b> <code>{cycles_str}</code>"
            render_info_banner(
                "🚨 DEADLOCK DETECTED",
                f"Deadlocked processes: {deadlocked_str}{cycles_html}",
                tone="danger",
            )
        else:
            render_info_banner(
                "✅ NO DEADLOCK DETECTED",
                "All processes can acquire needed resources and complete cleanly.",
                tone="success",
            )

        c_graph, c_info = st.columns([1.4, 1])
        with c_graph:
            fig_wfg = build_wfg_figure(processes, det_result.wait_for_edges, det_result.deadlocked_processes)
            st.plotly_chart(fig_wfg, use_container_width=True)

        with c_info:
            st.markdown("**Wait-For Dependency Edges ($P_i \\to P_j$)**")
            if det_result.wait_for_edges:
                edge_df = pd.DataFrame(det_result.wait_for_edges, columns=["Waiting Process", "Holding Process"])
                st.dataframe(edge_df, use_container_width=True, hide_index=True)
            else:
                st.info("No active wait-for dependencies.")

            st.markdown("**Resolution Order / Steps**")
            if det_result.steps:
                det_trace = [
                    {"Step": s.step_number, "Resolved Process": s.process_id, "New Work": str(s.work_after)}
                    for s in det_result.steps
                ]
                st.dataframe(pd.DataFrame(det_trace), use_container_width=True, hide_index=True)
            else:
                st.write("No processes could be resolved.")
