"""
Interactive CPU Scheduling Dashboard View
Enables interactive process configuration, cycle playback, and multi-algorithm benchmarking.
"""

from typing import List, Dict, Any
import streamlit as st
import pandas as pd

from algorithms.cpu.base import Process
from algorithms.cpu.schedulers import (
    FCFSScheduler,
    SJFScheduler,
    SRTFScheduler,
    RoundRobinScheduler,
    PriorityScheduler,
    MLFQScheduler,
)
from algorithms.cpu.metrics import (
    extract_process_metrics_dataframe,
    compare_all_schedulers,
)
from dashboard.components.gantt import build_gantt_chart, build_comparison_barchart
from dashboard.components.theme import (
    render_page_hero,
    render_section_header,
    render_info_banner,
)
from core.logger import activity_logger

PRESETS: Dict[str, List[Dict[str, Any]]] = {
    "Standard Mix": [
        {"pid": "P1", "arrival_time": 0, "burst_time": 5, "priority": 2},
        {"pid": "P2", "arrival_time": 1, "burst_time": 3, "priority": 1},
        {"pid": "P3", "arrival_time": 2, "burst_time": 8, "priority": 4},
        {"pid": "P4", "arrival_time": 3, "burst_time": 6, "priority": 3},
    ],
    "Convoy Effect (FCFS Bottleneck)": [
        {"pid": "P1", "arrival_time": 0, "burst_time": 24, "priority": 1},
        {"pid": "P2", "arrival_time": 1, "burst_time": 3, "priority": 2},
        {"pid": "P3", "arrival_time": 2, "burst_time": 3, "priority": 3},
    ],
    "High Concurrency": [
        {"pid": "P1", "arrival_time": 0, "burst_time": 2, "priority": 3},
        {"pid": "P2", "arrival_time": 0, "burst_time": 4, "priority": 2},
        {"pid": "P3", "arrival_time": 0, "burst_time": 1, "priority": 1},
        {"pid": "P4", "arrival_time": 0, "burst_time": 3, "priority": 4},
        {"pid": "P5", "arrival_time": 0, "burst_time": 5, "priority": 5},
    ],
}


def render_cpu_view():
    """Renders the comprehensive CPU scheduling simulator dashboard."""
    render_page_hero(
        title="CPU Scheduling Laboratory",
        subtitle=(
            "Configure process arrival and burst workloads, inspect interactive Gantt execution "
            "strips, step through CPU clock ticks, and benchmark 7 scheduling strategies."
        ),
        badge="PROCESS SCHEDULER · 7 ALGORITHMS",
        icon="⚙️",
        accent_start="#1E1B4B",
        accent_mid="#312E81",
        accent_end="#2563EB",
    )

    col_preset, col_algo = st.columns([1, 1])

    with col_preset:
        preset_choice = st.selectbox(
            "Scenario Preset",
            ["Custom Input"] + list(PRESETS.keys()),
            index=1,
            help="Choose a pre-configured OS workload scenario or input your own.",
        )

    with col_algo:
        algo_choice = st.selectbox(
            "Scheduling Algorithm",
            [
                "First-Come, First-Served (FCFS)",
                "Shortest Job First (SJF - Non-Preemptive)",
                "Shortest Remaining Time First (SRTF - Preemptive)",
                "Round Robin (RR)",
                "Priority Scheduling (Non-Preemptive)",
                "Priority Scheduling (Preemptive)",
                "Multi-Level Feedback Queue (MLFQ)",
            ],
            index=3,
        )

    rr_quantum = 2
    mlfq_q0 = 2
    mlfq_q1 = 4

    if "Round Robin" in algo_choice:
        rr_quantum = st.slider("Time Quantum (q)", min_value=1, max_value=10, value=2)
    elif "MLFQ" in algo_choice:
        c1, c2 = st.columns(2)
        with c1:
            mlfq_q0 = st.slider("Queue 0 Quantum (q0)", 1, 5, 2)
        with c2:
            mlfq_q1 = st.slider("Queue 1 Quantum (q1)", 2, 10, 4)

    if "cpu_process_data" not in st.session_state or st.session_state.get("last_preset") != preset_choice:
        if preset_choice in PRESETS:
            st.session_state.cpu_process_data = pd.DataFrame(PRESETS[preset_choice])
        else:
            st.session_state.cpu_process_data = pd.DataFrame(
                [
                    {"pid": "P1", "arrival_time": 0, "burst_time": 4, "priority": 1},
                    {"pid": "P2", "arrival_time": 1, "burst_time": 2, "priority": 2},
                ]
            )
        st.session_state.last_preset = preset_choice

    render_section_header(
        "Process Workload Configuration",
        "Edit rows inline or add new processes dynamically to re-simulate immediately.",
        badge="INPUT MATRIX",
        accent="#4F46E5",
    )
    edited_df = st.data_editor(
        st.session_state.cpu_process_data,
        num_rows="dynamic",
        use_container_width=True,
        column_config={
            "pid": st.column_config.TextColumn("Process ID (PID)", required=True),
            "arrival_time": st.column_config.NumberColumn("Arrival Time", min_value=0, step=1, required=True),
            "burst_time": st.column_config.NumberColumn("Burst Time", min_value=1, step=1, required=True),
            "priority": st.column_config.NumberColumn("Priority (Lower = Higher)", min_value=0, step=1, required=True),
        },
        key="process_editor",
    )
    st.session_state.cpu_process_data = edited_df

    processes: List[Process] = []
    for _, row in edited_df.iterrows():
        pid_str = str(row.get("pid", "")).strip()
        if not pid_str:
            continue
        try:
            at = int(row.get("arrival_time", 0))
            bt = int(row.get("burst_time", 1))
            pr = int(row.get("priority", 0))
            processes.append(Process(pid=pid_str, arrival_time=max(0, at), burst_time=max(1, bt), priority=pr))
        except (ValueError, TypeError):
            continue

    if not processes:
        st.warning("Please configure at least one valid process in the table above.")
        return

    if "FCFS" in algo_choice:
        res = FCFSScheduler().schedule(processes)
    elif "SJF" in algo_choice:
        res = SJFScheduler().schedule(processes)
    elif "SRTF" in algo_choice:
        res = SRTFScheduler().schedule(processes)
    elif "Round Robin" in algo_choice:
        res = RoundRobinScheduler(quantum=rr_quantum).schedule(processes, quantum=rr_quantum)
    elif "Priority Scheduling (Non-Preemptive)" in algo_choice:
        res = PriorityScheduler(preemptive=False).schedule(processes, preemptive=False)
    elif "Priority Scheduling (Preemptive)" in algo_choice:
        res = PriorityScheduler(preemptive=True).schedule(processes, preemptive=True)
    elif "MLFQ" in algo_choice:
        res = MLFQScheduler(q0=mlfq_q0, q1=mlfq_q1).schedule(processes)
    else:
        res = FCFSScheduler().schedule(processes)

    activity_logger.success("CPU", f"Simulated {len(processes)} processes with {res.algorithm_name}")

    tab_timeline, tab_playback, tab_comparison = st.tabs(
        [
            "📈 Execution Timeline & Metrics",
            "⏱️ Cycle Step & Ready Queue",
            "🏆 Algorithm Leaderboard",
        ]
    )

    with tab_timeline:
        m1, m2, m3, m4, m5 = st.columns(5)
        m1.metric("Avg Waiting Time", f"{res.avg_waiting_time} ms")
        m2.metric("Avg Turnaround", f"{res.avg_turnaround_time} ms")
        m3.metric("Avg Response Time", f"{res.avg_response_time} ms")
        m4.metric("CPU Utilization", f"{res.cpu_utilization}%")
        m5.metric("Throughput", f"{res.throughput} p/t")

        fig = build_gantt_chart(res)
        st.plotly_chart(fig, use_container_width=True)

        render_section_header(
            "Process Execution Statistics",
            "Per-process arrival, completion, turnaround, waiting, and response breakdown.",
            badge=f"{len(res.processes)} PROCESSES",
            accent="#2563EB",
        )
        proc_df = extract_process_metrics_dataframe(res)
        st.dataframe(proc_df, use_container_width=True, hide_index=True)

    with tab_playback:
        render_section_header(
            "Simulation Cycle Inspector",
            "Scrub across individual clock ticks to inspect CPU state and ready queue occupancy.",
            badge="CYCLE DEBUGGER",
            accent="#06B6D4",
        )
        total_time = res.total_time

        if total_time > 0:
            step_time = st.slider("Simulation Clock Tick", min_value=0, max_value=total_time, value=0)

            active_pid = "IDLE"
            for s in res.timeline:
                if s.start_time <= step_time < s.end_time:
                    active_pid = s.pid
                    break

            c1, c2, c3 = st.columns(3)
            with c1:
                st.metric("Clock Tick", f"t = {step_time}")
            with c2:
                st.metric("CPU State", "BUSY" if active_pid != "IDLE" else "IDLE")
            with c3:
                st.metric("Active Process", active_pid)

            status_records = []
            for p in res.processes:
                if step_time < p.arrival_time:
                    state = "Not Arrived"
                elif step_time >= p.completion_time:
                    state = "Terminated"
                elif p.pid == active_pid:
                    state = "Running (On CPU)"
                else:
                    state = "Ready (In Queue)"

                status_records.append(
                    {
                        "PID": p.pid,
                        "Arrival": p.arrival_time,
                        "Burst": p.burst_time,
                        "State at Tick": state,
                        "Completion Time": p.completion_time if step_time >= p.completion_time else "-",
                    }
                )

            st.dataframe(pd.DataFrame(status_records), use_container_width=True, hide_index=True)
        else:
            st.info("No timeline slices to inspect.")

    with tab_comparison:
        render_section_header(
            "Algorithm Efficiency Comparison",
            "Head-to-head benchmark across all 7 CPU schedulers on the current process table.",
            badge="7-WAY BENCHMARK",
            accent="#10B981",
        )

        comp_df = compare_all_schedulers(processes, rr_quantum=rr_quantum, mlfq_q0=mlfq_q0, mlfq_q1=mlfq_q1)

        if not comp_df.empty:
            winner = comp_df.iloc[0]
            render_info_banner(
                f"🏆 Optimal Strategy: {winner['Algorithm']}",
                (
                    f"Achieved the lowest average waiting time of <b>{winner['Avg Waiting Time']} units</b> "
                    f"and average turnaround time of <b>{winner['Avg Turnaround Time']} units</b>."
                ),
                tone="success",
            )

            barchart = build_comparison_barchart(comp_df)
            st.plotly_chart(barchart, use_container_width=True)

            st.dataframe(comp_df, use_container_width=True, hide_index=True)
