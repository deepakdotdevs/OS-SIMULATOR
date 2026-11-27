# KernelPulse · OS-SIM: Operating System Simulation & Live Telemetry Studio

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python: 3.10 | 3.11 | 3.12](https://img.shields.io/badge/Python-3.10%20%7C%203.11%20%7C%203.12-brightgreen.svg)](https://www.python.org/)
[![Framework: Streamlit](https://img.shields.io/badge/Framework-Streamlit-red.svg)](https://streamlit.io/)
[![CI: Passing](https://img.shields.io/badge/CI-Passing-brightgreen.svg)](.github/workflows/ci.yml)
[![Coverage: 88.64%](https://img.shields.io/badge/Coverage-88.64%25-success.svg)](.coveragerc)
[![UI: KernelPulse Light](https://img.shields.io/badge/UI-KernelPulse%20Light-4F46E5.svg)](.streamlit/config.toml)

**KernelPulse (OS-SIM)** is an integrated educational and analytical OS engineering workstation that combines **5 core Operating System resource-management simulation engines** with **live host system telemetry** powered by non-destructive POSIX Bash scripts and secure Python subprocess controls.

Built with a cohesive **KernelPulse** light-mode design system ([`dashboard/components/theme.py`](dashboard/components/theme.py) & [`.streamlit/config.toml`](.streamlit/config.toml)), the app features `Space Grotesk` / `Plus Jakarta Sans` / `JetBrains Mono` typography, animated gradient hero banners, interactive Quick Launch cards, and unified Plotly visualizations across **9 streamlined pages**.

---

## ✨ Dashboard Pages & Capabilities

| Page | Module | Key Capabilities |
|---|---|---|
| **🏠 Overview & Quick Launch** | `app.py` | Animated hero overview, KPI strip, and one-click Quick Launch cards for every workbench. |
| **⚙️ CPU Scheduling** | `dashboard/cpu_view.py` | FCFS, SJF, SRTF, Round Robin, Priority (Pre/Non-Preemptive), and MLFQ with Gantt timelines, cycle tick playback, and 7-way leaderboards. |
| **🧠 Memory Management** | `dashboard/memory_view.py` | Contiguous First/Best/Worst/Next Fit allocation, address map visualizer, hole coalescing, fragmentation tracking, and compaction. |
| **📄 Page Replacement** | `dashboard/paging_view.py` | FIFO, LRU, Optimal, and Clock frame allocation matrices, hit/fault donut ratios, and automated Belady's Anomaly curve detection. |
| **💿 Disk Scheduling** | `dashboard/disk_view.py` | 2D seek trajectory plots and leaderboards comparing FCFS, SSTF, SCAN, C-SCAN, LOOK, and C-LOOK. |
| **🔒 Deadlock Management** | `dashboard/deadlock_view.py` | Dijkstra's Banker's Algorithm safety matrices, dynamic resource-request evaluation, and Wait-For Graph (WFG) cycle detection. |
| **📡 Host Telemetry (Bash)** | `dashboard/system_view.py` | Live CPU, RAM, and Swap gauges, streaming circular-buffer trendlines, disk partition meters, and searchable process tables (`psutil` fallback on Windows). |
| **📊 Benchmark Studio** | `dashboard/analysis_view.py` | Standardized multi-algorithm comparisons across CPU, Disk, and Paging workloads with technical insights and CSV export. |
| **🛡️ Reliability & Test Suite** | `dashboard/reliability_view.py` | Live in-app `pytest` runner, adversarial boundary/security stress sandbox, and filterable activity audit log. |

---

## 🗂️ Project Directory Structure

```text
OS-SIMULATOR/
├── .github/workflows/
│   └── ci.yml                 # Multi-OS CI pipeline (Lint, Pytest + Coverage, Import Check)
├── .streamlit/
│   └── config.toml            # KernelPulse Light Theme (primaryColor #4F46E5, bg #F4F7FB)
├── app.py                     # Main Streamlit workstation & 9-page sidebar navigation
├── core/
│   ├── config.py              # Application settings, metadata, and Bash script whitelist
│   ├── executor.py            # Sandboxed Bash subprocess controller with psutil fallback
│   ├── logger.py              # Thread-safe activity audit logger (data/activity.log)
│   ├── models.py              # Pydantic v2 schemas for telemetry validation
│   └── buffer.py              # Thread-safe circular time-series telemetry buffer
├── algorithms/
│   ├── cpu/                   # FCFS, SJF, SRTF, RR, Priority (Pre/Non), MLFQ
│   ├── memory/                # Contiguous First/Best/Worst/Next Fit & Compaction
│   ├── paging/                # FIFO, LRU, Optimal, Clock, Belady Detector
│   ├── disk/                  # FCFS, SSTF, SCAN, C-SCAN, LOOK, C-LOOK
│   └── deadlock/              # Banker's Algorithm & WFG Cycle Detector
├── bash/                      # Native POSIX monitoring scripts
│   ├── system_info.sh         # OS, kernel, and hardware metadata
│   ├── resource_monitor.sh    # CPU, RAM, and Swap live metrics
│   ├── disk_monitor.sh        # Storage and partition usage
│   ├── process_monitor.sh     # Active processes inspection
│   └── health_check.sh        # Tooling and /proc subsystem health check
├── dashboard/
│   ├── components/
│   │   ├── theme.py           # Shared typography, CSS3 animations, hero & Plotly theming
│   │   └── gantt.py           # Interactive Gantt chart & multi-scheduler bar charts
│   ├── cpu_view.py            # CPU Scheduling workbench
│   ├── memory_view.py         # Physical Memory Manager
│   ├── paging_view.py         # Virtual Memory & Page Replacement
│   ├── disk_view.py           # Disk Head Scheduling & Trajectory
│   ├── deadlock_view.py       # Deadlock Avoidance & WFG Detection
│   ├── system_view.py         # Live Host Telemetry (Bash + psutil)
│   ├── analysis_view.py       # Comparative Benchmark Studio
│   └── reliability_view.py    # Test Runner, Boundary Sandbox & Audit Log
├── analytics/
│   └── export.py              # CSV & JSON benchmark/telemetry exporters
├── database/
│   └── db_manager.py          # SQLite persistence layer (data/os_sim.db)
├── data/
│   ├── sample_inputs.json     # Standardized benchmark workloads
│   └── output_traces.json     # Verified deterministic output traces
├── docs/
│   ├── architecture.md        # System architecture blueprint
│   └── OS_SIM_Technical_Project_Report.pdf  # Compiled 7-page technical PDF report
├── scripts/
│   └── generate_pdf_report.py # ReportLab PDF generator script
├── tests/                     # 75 automated pytest cases (88.64% coverage)
├── Dockerfile                 # Container image definition
├── docker-compose.yml         # Docker Compose deployment on port 8501
├── requirements.txt           # Python dependencies
├── pytest.ini                 # Pytest & coverage configuration
├── REPORT.md                  # Academic technical project report
└── README.md                  # Quickstart & documentation
```

---

## 🚀 Quickstart & Execution Guide

### Option A: Local Python Environment
```bash
# 1. Clone repository & navigate to directory
git clone https://github.com/deepakdotdevs/OS-SIMULATOR.git
cd OS-SIMULATOR

# 2. Create & Activate Virtual Environment (Python 3.10+)
python -m venv .venv
# On Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# On Linux / macOS:
source .venv/bin/activate

# 3. Install Dependencies
pip install -r requirements.txt

# 4. Launch KernelPulse Studio
streamlit run app.py --server.headless=true --server.port=8501
```

Once started, open your browser at **[http://localhost:8501](http://localhost:8501)**.

### Option B: Docker Container Deployment
```bash
docker compose up --build
# Access at http://localhost:8501
```

---

## 🧪 Testing, Code Coverage & Reliability

Run the full automated suite of **75 tests** with statement coverage reporting:
```bash
pytest
```

### Coverage Summary
```text
TOTAL: 1584 statements, 180 missed -> 88.64% coverage
Required test coverage target: 85.0% (Exceeded by +3.64%)
Status: 75 passed
```

You can also run the test suite and test adversarial inputs directly inside the app under **🛡️ Reliability & Test Suite**.

---

## 📄 Documentation & Reports
- **Technical PDF Report**: [`docs/OS_SIM_Technical_Project_Report.pdf`](docs/OS_SIM_Technical_Project_Report.pdf) (regenerated via `python scripts/generate_pdf_report.py`)
- **Markdown Report**: [`REPORT.md`](REPORT.md)
- **System Architecture**: [`docs/architecture.md`](docs/architecture.md)
- **Sample Benchmark Inputs**: [`data/sample_inputs.json`](data/sample_inputs.json)
- **Verified Output Traces**: [`data/output_traces.json`](data/output_traces.json)

---

## 📄 License
This project is licensed under the [MIT License](LICENSE).
