"""
Real-Time System Monitoring Dashboard View
Gathers and visualizes live host metrics via BashExecutor or cross-platform fallback.
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from core.executor import BashExecutor
from core.models import ResourceMetrics
from core.buffer import TelemetryBuffer
from dashboard.components.theme import (
    apply_plotly_theme,
    render_page_hero,
    render_section_header,
)


def create_gauge(title: str, value: float, max_val: float = 100.0, color: str = "#4F46E5") -> go.Figure:
    """Creates a sleek semi-circular gauge chart."""
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=value,
            title={"text": f"<b>{title}</b>", "font": {"size": 14, "color": "#0F172A", "family": "Space Grotesk, sans-serif"}},
            number={"suffix": "%", "font": {"size": 24, "color": "#0F172A", "family": "JetBrains Mono, monospace"}},
            gauge={
                "axis": {"range": [0, max_val], "tickwidth": 1, "tickcolor": "#94A3B8"},
                "bar": {"color": color},
                "bgcolor": "#F1F5F9",
                "borderwidth": 1,
                "bordercolor": "#E2E8F0",
                "steps": [
                    {"range": [0, 60], "color": "#ECFDF5"},
                    {"range": [60, 85], "color": "#FEF3C7"},
                    {"range": [85, 100], "color": "#FEE2E2"},
                ],
                "threshold": {
                    "line": {"color": "#EF4444", "width": 3},
                    "thickness": 0.75,
                    "value": 90,
                },
            },
        )
    )
    fig.update_layout(
        height=205,
        margin=dict(l=15, r=15, t=35, b=15),
        paper_bgcolor="#FFFFFF",
        font=dict(family="Plus Jakarta Sans, sans-serif"),
    )
    return fig


def render_system_view():
    """Renders the real-time host telemetry dashboard."""
    if "telemetry_buffer" not in st.session_state:
        st.session_state.telemetry_buffer = TelemetryBuffer(capacity=60)
    if "bash_executor" not in st.session_state:
        st.session_state.bash_executor = BashExecutor()

    executor: BashExecutor = st.session_state.bash_executor
    buffer: TelemetryBuffer = st.session_state.telemetry_buffer
    is_live = executor.is_bash_available()

    render_page_hero(
        title="Host Telemetry & Subprocess Monitor",
        subtitle=(
            "Live system telemetry gathered via whitelisted POSIX shell scripts and secure Python "
            "subprocess controls with automatic cross-platform psutil fallback."
        ),
        badge="LIVE HOST TELEMETRY · SANDBOXED BASH",
        icon="📡",
        accent_start="#0C4A6E",
        accent_mid="#0369A1",
        accent_end="#0891B2",
        stats=[
            ("Mode", "Bash Live" if is_live else "psutil"),
            ("Buffer", f"{len(buffer)}/60"),
        ],
    )

    col_refresh, col_mode = st.columns([1, 2.5])
    with col_refresh:
        st.button("🔄 Poll Live Metrics", use_container_width=True)
    with col_mode:
        if is_live:
            st.markdown(
                '<div style="padding-top:6px;"><span class="status-tag status-tag-active"><span class="kp-pulse-dot"></span> Native / Git Bash Subprocess Active</span></div>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                '<div style="padding-top:6px;"><span class="status-tag status-tag-standby">○ Cross-Platform psutil Fallback</span></div>',
                unsafe_allow_html=True,
            )

    sys_res = executor.execute("system_info.sh")
    res_res = executor.execute("resource_monitor.sh")
    disk_res = executor.execute("disk_monitor.sh")

    col_p1, col_p2 = st.columns([1, 1])
    with col_p1:
        proc_limit = st.selectbox("Process Limit", [10, 20, 30], index=0)
    with col_p2:
        proc_sort = st.selectbox("Sort Processes By", ["cpu", "memory"], index=0)

    proc_res = executor.execute("process_monitor.sh", args=[str(proc_limit), proc_sort])
    health_res = executor.execute("health_check.sh")

    sys_data = sys_res.data
    res_data = res_res.data
    disk_data = disk_res.data
    proc_data = proc_res.data
    health_data = health_res.data

    if res_data and "cpu" in res_data:
        try:
            rm = ResourceMetrics.model_validate(res_data)
            buffer.append(rm)
        except Exception:
            buffer.append(res_data)

    render_section_header(
        "Host Specifications",
        "Hardware, kernel, and uptime metadata reported by system_info.sh.",
        badge="HOST INFO",
        accent="#0EA5E9",
    )
    i1, i2, i3, i4 = st.columns(4)
    i1.metric("Hostname", sys_data.get("hostname", "unknown"))
    i2.metric("Operating System", sys_data.get("os_name", "Linux"))
    i3.metric("Kernel Release", sys_data.get("kernel_release", "unknown"))
    i4.metric("Uptime", sys_data.get("uptime_human", "unknown"))

    render_section_header(
        "Live Resource Utilization",
        "Real-time CPU load, physical memory, and virtual swap gauges.",
        badge="GAUGES",
        accent="#4F46E5",
    )
    cpu_info = res_data.get("cpu", {})
    mem_info = res_data.get("memory", {})
    swap_info = res_data.get("swap", {})

    cpu_val = float(cpu_info.get("usage_percent", 0.0))
    mem_val = float(mem_info.get("usage_percent", 0.0))
    swap_val = float(swap_info.get("usage_percent", 0.0))

    g1, g2, g3 = st.columns(3)
    with g1:
        st.plotly_chart(create_gauge("CPU Load", cpu_val, color="#4F46E5"), use_container_width=True)
        st.caption(f"1m: `{cpu_info.get('load_1m', 0.0)}` | 5m: `{cpu_info.get('load_5m', 0.0)}` | 15m: `{cpu_info.get('load_15m', 0.0)}`")
    with g2:
        st.plotly_chart(create_gauge("Memory (RAM)", mem_val, color="#10B981"), use_container_width=True)
        st.caption(f"Used: `{mem_info.get('used_mb', 0)} MB` / Total: `{mem_info.get('total_mb', 0)} MB`")
    with g3:
        st.plotly_chart(create_gauge("Swap Space", swap_val, color="#F59E0B"), use_container_width=True)
        st.caption(f"Used: `{swap_info.get('used_mb', 0)} MB` / Total: `{swap_info.get('total_mb', 0)} MB`")

    render_section_header(
        "Telemetry Time-Series (Circular Buffer)",
        "Streaming utilization trend across recent polling intervals.",
        badge=f"{len(buffer)} SAMPLES",
        accent="#06B6D4",
    )
    df_history = buffer.to_dataframe()

    if not df_history.empty and len(df_history) >= 1:
        trend_fig = go.Figure()
        trend_fig.add_trace(
            go.Scatter(
                x=df_history["timestamp"],
                y=df_history["cpu_usage_percent"],
                mode="lines+markers",
                name="CPU Utilization (%)",
                line=dict(color="#4F46E5", width=2.8),
                fill="tozeroy",
                fillcolor="rgba(79, 70, 229, 0.08)",
            )
        )
        trend_fig.add_trace(
            go.Scatter(
                x=df_history["timestamp"],
                y=df_history["memory_usage_percent"],
                mode="lines+markers",
                name="Memory Utilization (%)",
                line=dict(color="#10B981", width=2.8),
                fill="tozeroy",
                fillcolor="rgba(16, 185, 129, 0.08)",
            )
        )
        apply_plotly_theme(trend_fig, height=290)
        trend_fig.update_layout(
            margin=dict(l=30, r=30, t=30, b=30),
            yaxis=dict(title="Utilization (%)", range=[0, 100]),
            xaxis=dict(title="Time"),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        )
        st.plotly_chart(trend_fig, use_container_width=True)
    else:
        st.info("Collecting initial time-series history...")

    render_section_header(
        "Storage Partitions",
        "Mounted filesystem capacities and disk usage percentages.",
        badge=f"{len(disk_data.get('partitions', []))} MOUNTS",
        accent="#10B981",
    )
    partitions = disk_data.get("partitions", [])
    if partitions:
        d_cols = st.columns(min(len(partitions), 3))
        for idx, p in enumerate(partitions):
            with d_cols[idx % len(d_cols)]:
                p_used = p.get("used_gb", 0.0)
                p_total = p.get("total_gb", 0.0)
                p_pct = float(p.get("usage_percent", 0.0))
                bar_color = "#EF4444" if p_pct >= 85 else "#F59E0B" if p_pct >= 65 else "#10B981"
                st.markdown(
                    f'<div class="kp-card" style="padding:12px 14px;">'
                    f'<div style="display:flex;justify-content:space-between;margin-bottom:6px;">'
                    f'<span style="font-weight:700;font-size:0.88rem;"><code>{p.get("mountpoint", "/")}</code></span>'
                    f'<span style="font-family:\'JetBrains Mono\',monospace;font-size:0.78rem;font-weight:700;color:{bar_color};">{p_pct}%</span>'
                    f'</div>'
                    f'<div style="background:#E2E8F0;border-radius:999px;height:8px;overflow:hidden;margin-bottom:6px;">'
                    f'<div style="width:{min(max(p_pct, 0.0), 100.0)}%;height:100%;background:{bar_color};border-radius:999px;"></div>'
                    f'</div>'
                    f'<div style="font-size:0.75rem;color:#64748B;font-family:\'JetBrains Mono\',monospace;">{p_used} GB / {p_total} GB · {p.get("filesystem", "")}</div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )
    else:
        st.info("No partition metrics detected.")

    render_section_header(
        "Active Process Table",
        "Top host processes sorted by CPU or memory utilization.",
        badge=f"TOP {proc_limit}",
        accent="#8B5CF6",
    )
    procs = proc_data.get("processes", [])
    if procs:
        proc_df = pd.DataFrame(procs)
        search_term = st.text_input("Filter by Process Name / User", "")
        if search_term:
            proc_df = proc_df[
                proc_df["name"].str.contains(search_term, case=False, na=False)
                | proc_df["user"].str.contains(search_term, case=False, na=False)
            ]
        st.dataframe(proc_df, use_container_width=True, hide_index=True)
    else:
        st.info("No active process records.")

    with st.expander("🩺 Subsystem Health & Diagnostics (health_check.sh)", expanded=False):
        st.json(health_data)
