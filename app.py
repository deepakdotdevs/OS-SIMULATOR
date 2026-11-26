"""
KernelPulse · OS-SIM Engineering Studio
Integrated Operating System Simulation & Real-Time Telemetry Workstation
"""

import sys
import platform
import streamlit as st
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from core.config import (
    APP_NAME,
    APP_VERSION,
    UI_PAGE_TITLE,
    UI_PAGE_ICON,
    UI_LAYOUT,
    UI_INITIAL_SIDEBAR_STATE,
)
from core.executor import BashExecutor
from dashboard.components.theme import (
    inject_global_styles,
    render_page_hero,
    render_section_header,
)

# Import View Modules
from dashboard.design_view import render_design_view
from dashboard.cpu_view import render_cpu_view
from dashboard.memory_view import render_memory_view
from dashboard.paging_view import render_paging_view
from dashboard.disk_view import render_disk_view
from dashboard.deadlock_view import render_deadlock_view
from dashboard.system_view import render_system_view
from dashboard.analysis_view import render_analysis_view
from dashboard.reliability_view import render_reliability_view
from dashboard.report_view import render_report_view
from dashboard.history_view import render_history_view

# Configure Streamlit page
st.set_page_config(
    page_title=UI_PAGE_TITLE,
    page_icon=UI_PAGE_ICON,
    layout=UI_LAYOUT,
    initial_sidebar_state=UI_INITIAL_SIDEBAR_STATE,
)

# Inject cohesive KernelPulse design system
inject_global_styles()

NAV_ITEMS = [
    "🏠 Overview & Quick Launch",
    "⚙️ CPU Scheduling",
    "🧠 Memory Management",
    "📄 Page Replacement",
    "💿 Disk Scheduling",
    "🔒 Deadlock Management",
    "📡 Host Telemetry (Bash)",
    "📊 Benchmark Studio",
    "🛡️ Reliability & Test Suite",
    "🏗️ Architecture & Specs",
    "📘 Documentation & Traces",
    "🗄️ Historical Database",
]


def _navigate_to(page_label: str) -> None:
    """Callback to switch active navigation page cleanly."""
    st.session_state["nav_radio"] = page_label


def render_sidebar() -> str:
    """Renders application navigation, brand card, and runtime status in the sidebar."""
    st.sidebar.markdown(
        f'<div style="background:linear-gradient(135deg,#0F172A 0%,#1E1B4B 60%,#0E7490 100%);border-radius:14px;padding:16px;margin-bottom:16px;color:#FFFFFF;box-shadow:0 8px 20px -8px rgba(15,23,42,0.45);">'
        f'<div style="display:flex;align-items:center;justify-content:space-between;">'
        f'<span style="font-family:\'Space Grotesk\',sans-serif;font-size:1.15rem;font-weight:700;letter-spacing:-0.02em;">⚡ {APP_NAME}</span>'
        f'<span style="font-family:\'JetBrains Mono\',monospace;font-size:0.7rem;background:rgba(255,255,255,0.16);padding:2px 8px;border-radius:999px;color:#E0F2FE;">v{APP_VERSION}</span>'
        f'</div>'
        f'<div style="font-size:0.76rem;color:#CBD5E1;margin-top:5px;">OS-SIM Engineering Studio</div>'
        f'</div>',
        unsafe_allow_html=True,
    )

    if "nav_radio" not in st.session_state:
        st.session_state["nav_radio"] = NAV_ITEMS[0]

    navigation = st.sidebar.radio(
        "Navigation",
        NAV_ITEMS,
        key="nav_radio",
        label_visibility="collapsed",
    )

    executor = BashExecutor()
    has_bash = executor.is_bash_available()
    status_badge = (
        '<span class="status-tag status-tag-active"><span class="kp-pulse-dot"></span> Bash Subprocess Live</span>'
        if has_bash
        else '<span class="status-tag status-tag-standby">○ psutil Telemetry Mode</span>'
    )

    st.sidebar.markdown(
        f'<div style="margin-top:18px;border-top:1px solid #E2E8F0;padding-top:14px;">'
        f'<div style="font-size:0.7rem;font-weight:700;text-transform:uppercase;letter-spacing:0.08em;color:#64748B;margin-bottom:8px;">Runtime Environment</div>'
        f'<div style="font-size:0.78rem;color:#334155;margin-bottom:4px;"><b>Host:</b> {platform.system()} ({platform.machine()})</div>'
        f'<div style="font-size:0.78rem;color:#334155;margin-bottom:10px;"><b>Python:</b> <code>{platform.python_version()}</code></div>'
        f'{status_badge}'
        f'</div>',
        unsafe_allow_html=True,
    )

    return navigation


def render_overview() -> None:
    """Renders modern operational studio overview with interactive Quick Launch cards."""
    render_page_hero(
        title="KernelPulse · OS-SIM Engineering Studio",
        subtitle=(
            "Interactive Operating System resource-management laboratory paired with "
            "sandboxed live host telemetry, multi-algorithm benchmarking, and SQLite analytics."
        ),
        badge="PRODUCTION RELEASE · READY TO LAUNCH",
        icon="⚡",
        accent_start="#0F172A",
        accent_mid="#312E81",
        accent_end="#0891B2",
        stats=[
            ("Core Modules", "5"),
            ("Algorithms", "27"),
            ("Pytest Suite", "72 Pass"),
            ("Coverage", "88.4%"),
        ],
    )

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Process Schedulers", "7 Algorithms", "FCFS, SJF, SRTF, RR, Priority, MLFQ")
    m2.metric("Memory Allocators", "4 Strategies", "First, Best, Worst, Next Fit + Compact")
    m3.metric("Page Replacers", "4 Models", "FIFO, LRU, Optimal, Clock + Belady")
    m4.metric("Disk & Deadlock", "9 Engines", "6 Disk Seek + Banker & WFG Cycles")

    render_section_header(
        "Interactive Simulation Workbenches",
        "Launch any OS kernel module directly or jump into live host telemetry & benchmarking.",
        badge="QUICK LAUNCH",
        accent="#4F46E5",
    )

    workbenches = [
        {
            "title": "CPU Scheduling Lab",
            "desc": "Interactive Gantt strips, millisecond cycle playback, and 7-way scheduler leaderboards.",
            "badge": "7 ALGORITHMS",
            "color": "#4F46E5",
            "nav": "⚙️ CPU Scheduling",
            "btn": "Launch CPU Lab",
        },
        {
            "title": "Physical Memory Manager",
            "desc": "Contiguous partition address maps, hole coalescing, fragmentation tracking, and compaction.",
            "badge": "4 STRATEGIES",
            "color": "#10B981",
            "nav": "🧠 Memory Management",
            "btn": "Launch Memory Lab",
        },
        {
            "title": "Virtual Memory & Paging",
            "desc": "Step-by-step physical frame matrices, hit/fault donut ratios, and Belady anomaly detector.",
            "badge": "BELADY ENGINE",
            "color": "#8B5CF6",
            "nav": "📄 Page Replacement",
            "btn": "Launch Paging Lab",
        },
        {
            "title": "Disk Head Trajectory",
            "desc": "2D seek trajectory plots comparing FCFS, SSTF, SCAN, C-SCAN, LOOK, and C-LOOK.",
            "badge": "6 SCHEDULERS",
            "color": "#F59E0B",
            "nav": "💿 Disk Scheduling",
            "btn": "Launch Disk Lab",
        },
        {
            "title": "Deadlock Avoidance & WFG",
            "desc": "Banker's Algorithm safety matrices, dynamic resource requests, and Wait-For Graph cycles.",
            "badge": "BANKER + WFG",
            "color": "#EF4444",
            "nav": "🔒 Deadlock Management",
            "btn": "Launch Deadlock Lab",
        },
        {
            "title": "Live Host Telemetry",
            "desc": "Real-time CPU/RAM/Swap gauges, streaming time-series curves, disk mounts, and process table.",
            "badge": "BASH + PSUTIL",
            "color": "#06B6D4",
            "nav": "📡 Host Telemetry (Bash)",
            "btn": "Open Telemetry",
        },
    ]

    for row_start in range(0, len(workbenches), 3):
        cols = st.columns(3)
        for col, item in zip(cols, workbenches[row_start : row_start + 3]):
            with col:
                st.markdown(
                    f'<div class="kp-card">'
                    f'<div class="kp-card-accent" style="background:{item["color"]};"></div>'
                    f'<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">'
                    f'<span style="font-family:\'Space Grotesk\',sans-serif;font-weight:700;font-size:1.02rem;color:#0F172A;">{item["title"]}</span>'
                    f'<span style="font-family:\'JetBrains Mono\',monospace;font-size:0.65rem;font-weight:700;padding:2px 8px;border-radius:999px;background:{item["color"]}18;color:{item["color"]};border:1px solid {item["color"]}40;">{item["badge"]}</span>'
                    f'</div>'
                    f'<p style="font-size:0.84rem;color:#475569;line-height:1.45;margin-bottom:4px;min-height:40px;">{item["desc"]}</p>'
                    f'</div>',
                    unsafe_allow_html=True,
                )
                st.button(
                    item["btn"],
                    key=f"ql_{item['nav']}",
                    use_container_width=True,
                    on_click=_navigate_to,
                    args=(item["nav"],),
                )

    render_section_header(
        "Analytics, Verification & Documentation",
        "Automated benchmark suites, sandboxed stress tests, audit logs, and persistence export.",
        badge="STUDIO TOOLS",
        accent="#06B6D4",
    )

    c_left, c_right = st.columns(2)
    with c_left:
        st.markdown(
            '<div class="kp-card">'
            '<div class="kp-card-accent" style="background:linear-gradient(90deg,#4F46E5,#06B6D4);"></div>'
            '<div style="font-family:\'Space Grotesk\',sans-serif;font-weight:700;font-size:1rem;color:#0F172A;margin-bottom:6px;">📊 Comparative Benchmark & Persistence</div>'
            '<p style="font-size:0.84rem;color:#475569;margin:0;">Run standardized workloads across CPU, Disk, and Paging engines simultaneously, inspect technical trade-offs, and export historical SQLite logs to CSV or JSON.</p>'
            '</div>',
            unsafe_allow_html=True,
        )
        b1, b2 = st.columns(2)
        with b1:
            st.button("Open Benchmark Studio", key="ql_bench", use_container_width=True, on_click=_navigate_to, args=("📊 Benchmark Studio",))
        with b2:
            st.button("Open Historical DB", key="ql_hist", use_container_width=True, on_click=_navigate_to, args=("🗄️ Historical Database",))

    with c_right:
        st.markdown(
            '<div class="kp-card">'
            '<div class="kp-card-accent" style="background:linear-gradient(90deg,#10B981,#0EA5E9);"></div>'
            '<div style="font-family:\'Space Grotesk\',sans-serif;font-weight:700;font-size:1rem;color:#0F172A;margin-bottom:6px;">🛡️ Subprocess Security, Pytest & Reports</div>'
            '<p style="font-size:0.84rem;color:#475569;margin:0;">Execute all 72 automated pytest cases in-app, trigger adversarial boundary sandboxes, review live audit trails, and download the compiled PDF engineering report.</p>'
            '</div>',
            unsafe_allow_html=True,
        )
        b3, b4 = st.columns(2)
        with b3:
            st.button("Open Test Suite", key="ql_rel", use_container_width=True, on_click=_navigate_to, args=("🛡️ Reliability & Test Suite",))
        with b4:
            st.button("View Docs & PDF", key="ql_doc", use_container_width=True, on_click=_navigate_to, args=("📘 Documentation & Traces",))


def main():
    selected_page = render_sidebar()

    if selected_page == "🏠 Overview & Quick Launch":
        render_overview()
    elif selected_page == "⚙️ CPU Scheduling":
        render_cpu_view()
    elif selected_page == "🧠 Memory Management":
        render_memory_view()
    elif selected_page == "📄 Page Replacement":
        render_paging_view()
    elif selected_page == "💿 Disk Scheduling":
        render_disk_view()
    elif selected_page == "🔒 Deadlock Management":
        render_deadlock_view()
    elif selected_page == "📡 Host Telemetry (Bash)":
        render_system_view()
    elif selected_page == "📊 Benchmark Studio":
        render_analysis_view()
    elif selected_page == "🛡️ Reliability & Test Suite":
        render_reliability_view()
    elif selected_page == "🏗️ Architecture & Specs":
        render_design_view()
    elif selected_page == "📘 Documentation & Traces":
        render_report_view()
    elif selected_page == "🗄️ Historical Database":
        render_history_view()


if __name__ == "__main__":
    main()
