"""
Simulation History & Analytics Export Dashboard View
"""

import streamlit as st
import pandas as pd

from database.db_manager import db_manager
from analytics.export import (
    export_simulation_runs_to_csv,
    export_simulation_runs_to_json,
    export_telemetry_to_csv,
    export_telemetry_to_json,
)
from dashboard.components.theme import (
    render_page_hero,
    render_section_header,
    render_info_banner,
)


def render_history_view():
    """Renders the historical persistence and benchmark reports view."""
    runs_all = db_manager.get_simulation_runs(limit=500)
    snaps_all = db_manager.get_telemetry_snapshots(limit=500)

    render_page_hero(
        title="Historical Database & Analytics",
        subtitle=(
            "Inspect simulation execution traces persisted in SQLite, review archived host "
            "telemetry snapshots, and export datasets cleanly to CSV or JSON."
        ),
        badge="SQLITE PERSISTENCE · DATA EXPORT",
        icon="🗄️",
        accent_start="#1E293B",
        accent_mid="#334155",
        accent_end="#0F766E",
        stats=[
            ("Saved Runs", str(len(runs_all))),
            ("Telemetry Logs", str(len(snaps_all))),
        ],
    )

    tab_runs, tab_telemetry, tab_maint = st.tabs(
        [
            "📊 Simulation Run Records",
            "📡 Telemetry Archive",
            "🧹 Database Maintenance",
        ]
    )

    with tab_runs:
        render_section_header(
            "Saved Simulation Benchmark Runs",
            "Filter persisted runs by subsystem and export structured reports.",
            badge="SIMULATION RUNS",
            accent="#4F46E5",
        )

        col_f1, col_f2 = st.columns([1.5, 1])
        with col_f1:
            cat_filter = st.selectbox(
                "Filter by Category",
                ["All Categories", "CPU Scheduling", "Memory Allocation", "Page Replacement", "Disk Scheduling"],
            )
        with col_f2:
            limit_val = st.number_input("Max Records", min_value=10, max_value=200, value=50, step=10)

        query_cat = None if cat_filter == "All Categories" else cat_filter
        runs = db_manager.get_simulation_runs(category=query_cat, limit=int(limit_val))

        if runs:
            table_rows = [
                {
                    "Run ID": r["run_id"],
                    "Category": r["category"],
                    "Algorithm": r["algorithm_name"],
                    "Metrics": str(r["metrics"]),
                    "Executed At": r["created_at"],
                }
                for r in runs
            ]
            st.dataframe(pd.DataFrame(table_rows), use_container_width=True, hide_index=True)

            c_csv, c_json = st.columns(2)
            with c_csv:
                csv_data = export_simulation_runs_to_csv(runs)
                st.download_button(
                    "📥 Export Runs to CSV",
                    data=csv_data,
                    file_name="os_sim_runs.csv",
                    mime="text/csv",
                    use_container_width=True,
                )
            with c_json:
                json_data = export_simulation_runs_to_json(runs)
                st.download_button(
                    "📥 Export Runs to JSON",
                    data=json_data,
                    file_name="os_sim_runs.json",
                    mime="application/json",
                    use_container_width=True,
                )
        else:
            st.info("No saved simulation records found in database. Run simulations to log benchmarks.")

    with tab_telemetry:
        render_section_header(
            "Archived System Telemetry Snapshots",
            "Historical CPU, RAM, and Swap utilization snapshots saved to SQLite.",
            badge="TELEMETRY LOGS",
            accent="#06B6D4",
        )
        snaps = db_manager.get_telemetry_snapshots(limit=100)

        if snaps:
            st.dataframe(pd.DataFrame(snaps), use_container_width=True, hide_index=True)

            c_tcsv, c_tjson = st.columns(2)
            with c_tcsv:
                t_csv = export_telemetry_to_csv(snaps)
                st.download_button(
                    "📥 Export Telemetry to CSV",
                    data=t_csv,
                    file_name="os_sim_telemetry.csv",
                    mime="text/csv",
                    use_container_width=True,
                )
            with c_tjson:
                t_json = export_telemetry_to_json(snaps)
                st.download_button(
                    "📥 Export Telemetry to JSON",
                    data=t_json,
                    file_name="os_sim_telemetry.json",
                    mime="application/json",
                    use_container_width=True,
                )
        else:
            st.info("No telemetry logs found in database.")

    with tab_maint:
        render_section_header(
            "Database Maintenance",
            "Manage local SQLite storage in data/os_sim.db.",
            badge="ADMIN",
            accent="#EF4444",
        )
        render_info_banner(
            "⚠️ Destructive Action Warning",
            "Purging the database permanently deletes all saved simulation runs and telemetry snapshots.",
            tone="warning",
        )

        if st.button("🗑️ Purge Database Records", type="secondary"):
            db_manager.clear_all()
            st.success("Database records successfully purged.")
            st.rerun()
