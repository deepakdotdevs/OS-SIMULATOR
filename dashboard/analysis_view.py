"""
Phase 3: Comparative Analysis & Benchmarking Studio View
Evaluates standard OS workloads across all implemented algorithms,
producing comparative metrics tables, labelled Plotly visual charts,
and in-depth technical observations.
"""

from typing import Dict, Any
import json
import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from core.config import DATA_DIR
from algorithms.cpu.base import Process
from algorithms.cpu.metrics import compare_all_schedulers
from algorithms.disk.schedulers import (
    FCFSDiskScheduler,
    SSTFDiskScheduler,
    SCANDiskScheduler,
    CSCANDiskScheduler,
    LOOKDiskScheduler,
    CLOOKDiskScheduler,
)
from algorithms.paging.replacers import (
    FIFOPageReplacer,
    LRUPageReplacer,
    OptimalPageReplacer,
    ClockPageReplacer,
)
from dashboard.components.theme import (
    apply_plotly_theme,
    render_page_hero,
    render_section_header,
    render_info_banner,
)


def load_sample_inputs() -> Dict[str, Any]:
    """Load pre-configured standard datasets from sample_inputs.json."""
    sample_file = DATA_DIR / "sample_inputs.json"
    if sample_file.exists():
        try:
            with open(sample_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {}


def render_analysis_view():
    """Renders the comprehensive Comparative Analysis Studio."""
    render_page_hero(
        title="Comparative Benchmark Studio",
        subtitle=(
            "Quantitative cross-algorithmic evaluation on standardized OS workloads producing "
            "comparative leaderboards, visual charts, and synthesized technical insights."
        ),
        badge="MULTI-ENGINE BENCHMARKS · PHASE 3",
        icon="📊",
        accent_start="#1E1B4B",
        accent_mid="#4338CA",
        accent_end="#06B6D4",
    )

    sample_inputs = load_sample_inputs()

    tab_cpu, tab_disk, tab_paging, tab_insights = st.tabs(
        [
            "⚙️ CPU Scheduling",
            "💿 Disk Arm Trajectory",
            "📄 Page Replacement",
            "🔬 Technical Observations",
        ]
    )

    with tab_cpu:
        render_section_header(
            "CPU Scheduling Multi-Algorithm Benchmark",
            "Executes all 7 scheduling policies against identical standardized workloads.",
            badge="7 SCHEDULERS",
            accent="#4F46E5",
        )

        cpu_presets = sample_inputs.get("cpu_scheduling", {})
        selected_workload = st.selectbox(
            "Select Standard Workload",
            list(cpu_presets.keys()) if cpu_presets else ["standard_workload"],
            format_func=lambda x: x.replace("_", " ").title(),
        )

        raw_procs = cpu_presets.get(
            selected_workload,
            [
                {"pid": "P1", "arrival_time": 0, "burst_time": 5, "priority": 2},
                {"pid": "P2", "arrival_time": 1, "burst_time": 3, "priority": 1},
                {"pid": "P3", "arrival_time": 2, "burst_time": 8, "priority": 4},
                {"pid": "P4", "arrival_time": 3, "burst_time": 6, "priority": 3},
            ],
        )

        processes = [Process(**p) for p in raw_procs]
        df_inputs = pd.DataFrame(raw_procs)

        c1, c2 = st.columns([1, 2])
        with c1:
            st.markdown("**Workload Process Table**")
            st.dataframe(df_inputs, use_container_width=True, hide_index=True)

        comp_df = compare_all_schedulers(processes, rr_quantum=2, mlfq_q0=2, mlfq_q1=4)

        with c2:
            st.markdown("**Comparative Performance Metrics**")
            st.dataframe(comp_df, use_container_width=True, hide_index=True)

        fig_cpu = go.Figure()
        fig_cpu.add_trace(
            go.Bar(
                name="Avg Waiting Time",
                x=comp_df["Algorithm"],
                y=comp_df["Avg Waiting Time"],
                marker_color="#4F46E5",
                text=comp_df["Avg Waiting Time"],
                textposition="auto",
                textfont=dict(family="JetBrains Mono, monospace", size=11),
            )
        )
        fig_cpu.add_trace(
            go.Bar(
                name="Avg Turnaround Time",
                x=comp_df["Algorithm"],
                y=comp_df["Avg Turnaround Time"],
                marker_color="#06B6D4",
                text=comp_df["Avg Turnaround Time"],
                textposition="auto",
                textfont=dict(family="JetBrains Mono, monospace", size=11),
            )
        )
        apply_plotly_theme(fig_cpu, title="CPU Schedulers: Waiting Time vs. Turnaround Time (Lower is Better)", height=390)
        fig_cpu.update_layout(
            barmode="group",
            xaxis=dict(title="Scheduling Algorithm", tickangle=-20),
            yaxis=dict(title="Time Units"),
            margin=dict(l=30, r=30, t=55, b=85),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        )
        st.plotly_chart(fig_cpu, use_container_width=True)

        render_info_banner(
            f"📌 Observation on {selected_workload.replace('_', ' ').title()}",
            (
                f"<b>{comp_df.iloc[0]['Algorithm']}</b> achieved the lowest average waiting time of "
                f"<b>{comp_df.iloc[0]['Avg Waiting Time']} units</b>. Preemptive policies (SRTF / Round Robin) "
                "prevent long compute bursts from starving short I/O-bound jobs."
            ),
            tone="info",
        )

    with tab_disk:
        render_section_header(
            "Disk Scheduling Head Movement Benchmark",
            "Compares cumulative seek cylinder travel across 6 disk arm policies.",
            badge="6 POLICIES",
            accent="#F59E0B",
        )

        disk_presets = sample_inputs.get("disk_scheduling", {})
        disk_choice = st.selectbox(
            "Select Disk Request Scenario",
            list(disk_presets.keys()) if disk_presets else ["standard_cylinders"],
            format_func=lambda x: x.replace("_", " ").title(),
        )

        d_config = disk_presets.get(
            disk_choice,
            {
                "requests": [98, 183, 37, 122, 14, 124, 65, 67],
                "initial_head": 53,
                "max_cylinder": 199,
                "direction": "RIGHT",
            },
        )

        reqs = d_config["requests"]
        init_h = d_config["initial_head"]
        max_c = d_config["max_cylinder"]
        dir_val = d_config["direction"]

        disk_schedulers = [
            ("FCFS", FCFSDiskScheduler().schedule(reqs, init_h, cylinder_max=max_c)),
            ("SSTF", SSTFDiskScheduler().schedule(reqs, init_h, cylinder_max=max_c)),
            ("SCAN", SCANDiskScheduler().schedule(reqs, init_h, direction=dir_val, cylinder_max=max_c)),
            ("C-SCAN", CSCANDiskScheduler().schedule(reqs, init_h, direction=dir_val, cylinder_max=max_c)),
            ("LOOK", LOOKDiskScheduler().schedule(reqs, init_h, direction=dir_val, cylinder_max=max_c)),
            ("C-LOOK", CLOOKDiskScheduler().schedule(reqs, init_h, direction=dir_val, cylinder_max=max_c)),
        ]

        disk_records = [
            {
                "Algorithm": name,
                "Total Head Movement (Cylinders)": res.total_head_movement,
                "Average Seek Length": round(res.total_head_movement / max(1, len(reqs)), 2),
                "Traversal Sequence": " ➔ ".join(map(str, res.seek_sequence[:8])) + ("..." if len(res.seek_sequence) > 8 else ""),
            }
            for name, res in disk_schedulers
        ]

        df_disk = pd.DataFrame(disk_records).sort_values("Total Head Movement (Cylinders)")

        c_d1, c_d2 = st.columns([1.2, 1.8])
        with c_d1:
            st.markdown(f"**Workload Parameters:** Initial Head = `{init_h}`, Requests = `{reqs}`")
            st.dataframe(df_disk[["Algorithm", "Total Head Movement (Cylinders)", "Average Seek Length"]], use_container_width=True, hide_index=True)

        with c_d2:
            fig_disk = go.Figure()
            fig_disk.add_trace(
                go.Bar(
                    x=df_disk["Algorithm"],
                    y=df_disk["Total Head Movement (Cylinders)"],
                    marker_color=["#10B981" if idx == 0 else "#4F46E5" for idx in range(len(df_disk))],
                    text=df_disk["Total Head Movement (Cylinders)"],
                    textposition="auto",
                    textfont=dict(family="JetBrains Mono, monospace", size=11),
                )
            )
            apply_plotly_theme(fig_disk, title="Total Seek Cylinders Traveled (Lower is Better)", height=330)
            fig_disk.update_layout(
                xaxis=dict(title="Algorithm"),
                yaxis=dict(title="Total Head Movement (Cylinders)"),
                margin=dict(l=30, r=30, t=50, b=40),
            )
            st.plotly_chart(fig_disk, use_container_width=True)

        best_disk = df_disk.iloc[0]
        render_info_banner(
            f"🏆 Disk Benchmark Winner: {best_disk['Algorithm']}",
            f"Incurred the minimal mechanical head travel of <b>{best_disk['Total Head Movement (Cylinders)']} cylinders</b>.",
            tone="success",
        )

    with tab_paging:
        render_section_header(
            "Virtual Memory Page Replacement Benchmark",
            "Compares Page Faults and Hit Ratios across FIFO, LRU, Optimal, and Clock.",
            badge="4 REPLACERS",
            accent="#8B5CF6",
        )

        paging_presets = sample_inputs.get("page_replacement", {})
        paging_choice = st.selectbox(
            "Select Page Reference Stream",
            list(paging_presets.keys()) if paging_presets else ["standard_textbook_trace"],
            format_func=lambda x: x.replace("_", " ").title(),
        )

        p_ref = paging_presets.get(paging_choice, [7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2, 1, 2, 0, 1, 7, 0, 1])
        frame_slider = st.slider("Benchmark Frame Count", min_value=2, max_value=6, value=3)

        res_fifo = FIFOPageReplacer().simulate(p_ref, num_frames=frame_slider)
        res_lru = LRUPageReplacer().simulate(p_ref, num_frames=frame_slider)
        res_opt = OptimalPageReplacer().simulate(p_ref, num_frames=frame_slider)
        res_clock = ClockPageReplacer().simulate(p_ref, num_frames=frame_slider)

        paging_records = [
            {"Algorithm": "FIFO", "Page Faults": res_fifo.page_faults, "Page Hits": res_fifo.page_hits, "Fault Rate (%)": res_fifo.fault_rate, "Hit Rate (%)": res_fifo.hit_rate},
            {"Algorithm": "LRU", "Page Faults": res_lru.page_faults, "Page Hits": res_lru.page_hits, "Fault Rate (%)": res_lru.fault_rate, "Hit Rate (%)": res_lru.hit_rate},
            {"Algorithm": "Optimal (OPT)", "Page Faults": res_opt.page_faults, "Page Hits": res_opt.page_hits, "Fault Rate (%)": res_opt.fault_rate, "Hit Rate (%)": res_opt.hit_rate},
            {"Algorithm": "Clock (2nd Chance)", "Page Faults": res_clock.page_faults, "Page Hits": res_clock.page_hits, "Fault Rate (%)": res_clock.fault_rate, "Hit Rate (%)": res_clock.hit_rate},
        ]

        df_paging = pd.DataFrame(paging_records).sort_values("Page Faults")

        cp1, cp2 = st.columns([1.2, 1.8])
        with cp1:
            st.markdown(f"**Reference Stream ({len(p_ref)} refs, {frame_slider} frames):**")
            st.code(", ".join(map(str, p_ref)))
            st.dataframe(df_paging, use_container_width=True, hide_index=True)

        with cp2:
            fig_p = go.Figure()
            fig_p.add_trace(go.Bar(name="Hits", x=df_paging["Algorithm"], y=df_paging["Page Hits"], marker_color="#10B981"))
            fig_p.add_trace(go.Bar(name="Faults", x=df_paging["Algorithm"], y=df_paging["Page Faults"], marker_color="#EF4444"))
            apply_plotly_theme(fig_p, title="Page Hits vs. Page Faults Breakdown", height=330)
            fig_p.update_layout(
                barmode="stack",
                xaxis=dict(title="Algorithm"),
                yaxis=dict(title="Total Memory Accesses"),
                margin=dict(l=30, r=30, t=50, b=40),
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            )
            st.plotly_chart(fig_p, use_container_width=True)

    with tab_insights:
        render_section_header(
            "Synthesized Technical Observations & Algorithmic Trade-offs",
            "Key theoretical guarantees, pathological bottlenecks, and practical kernel choices.",
            badge="ANALYSIS",
            accent="#06B6D4",
        )

        c_i1, c_i2, c_i3 = st.columns(3)
        with c_i1:
            st.markdown(
                '<div class="kp-card">'
                '<div class="kp-card-accent" style="background:#4F46E5;"></div>'
                '<div style="font-family:\'Space Grotesk\',sans-serif;font-weight:700;font-size:1rem;margin-bottom:8px;">⚙️ Process Scheduling</div>'
                '<ul style="font-size:0.84rem;color:#334155;padding-left:18px;margin:0;line-height:1.55;">'
                '<li><b>SJF / SRTF Optimality:</b> Yields minimum average waiting time, approximated via exponential burst smoothing.</li>'
                '<li><b>FCFS Convoy Effect:</b> Compute-heavy head jobs block short I/O tasks, spiking turnaround times.</li>'
                '<li><b>MLFQ Balance:</b> Demotes CPU-bound tasks and promotes I/O-bound tasks dynamically.</li>'
                '</ul></div>',
                unsafe_allow_html=True,
            )
        with c_i2:
            st.markdown(
                '<div class="kp-card">'
                '<div class="kp-card-accent" style="background:#F59E0B;"></div>'
                '<div style="font-family:\'Space Grotesk\',sans-serif;font-weight:700;font-size:1rem;margin-bottom:8px;">💿 Disk Arm Trajectory</div>'
                '<ul style="font-size:0.84rem;color:#334155;padding-left:18px;margin:0;line-height:1.55;">'
                '<li><b>SSTF Starvation:</b> Minimizes immediate seek distance but can starve outer-edge cylinders.</li>'
                '<li><b>SCAN Fairness:</b> Sweeps end-to-end like an elevator for bounded waiting time.</li>'
                '<li><b>C-SCAN / C-LOOK:</b> Enforces uniform wait distribution across inner and outer tracks.</li>'
                '</ul></div>',
                unsafe_allow_html=True,
            )
        with c_i3:
            st.markdown(
                '<div class="kp-card">'
                '<div class="kp-card-accent" style="background:#8B5CF6;"></div>'
                '<div style="font-family:\'Space Grotesk\',sans-serif;font-weight:700;font-size:1rem;margin-bottom:8px;">📄 Virtual Memory Paging</div>'
                '<ul style="font-size:0.84rem;color:#334155;padding-left:18px;margin:0;line-height:1.55;">'
                '<li><b>Stack Property (LRU/OPT):</b> Immune to Belady\'s Anomaly via strict inclusion invariant.</li>'
                '<li><b>FIFO Anomaly:</b> Can produce more faults with 4 frames than 3 on adversarial traces.</li>'
                '<li><b>Clock Algorithm:</b> Delivers near-LRU efficiency in O(1) amortized overhead.</li>'
                '</ul></div>',
                unsafe_allow_html=True,
            )

        st.download_button(
            "📥 Export CPU Benchmark Data (CSV)",
            comp_df.to_csv(index=False),
            file_name="cpu_benchmark_results.csv",
            mime="text/csv",
        )
