# CPU Scheduling Visualizer & Performance Analyzer

A Python desktop application that simulates and compares four CPU scheduling algorithms:
- First Come First Serve (FCFS)
- Shortest Job First (SJF, non-preemptive)
- Priority Scheduling (non-preemptive; lower number = higher priority)
- Round Robin (preemptive)

It displays per-process completion, waiting, turnaround and response times, generates Gantt charts, compares average metrics, and exports results to CSV.

## Features
- Add, remove and load sample processes
- Input validation (unique IDs, non-negative arrival time, positive burst time)
- Gantt chart with idle CPU intervals
- Average waiting, turnaround and response time
- Algorithm comparison chart
- Export results as CSV

## Requirements
- Python 3.9+
- Tkinter (usually included with standard Python installations)
- Matplotlib

## Setup

1. Download or clone this repository.
2. Open a terminal in the project folder.
3. (Recommended) Create and activate a virtual environment:

   **Windows**
   ```bash
   python -m venv .venv
   .venv\\Scripts\\activate
   ```

   **macOS/Linux**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
5. Run:
   ```bash
   python main.py
   ```

## Quick demo
Click **Load Sample**, choose **All Algorithms**, keep the time quantum at `2`, and click **Run**. Select an algorithm and click **Show Gantt Chart**. Click **Compare Algorithms** to view average metrics.

Sample input:

| Process | Arrival | Burst | Priority |
|---|---:|---:|---:|
| P1 | 0 | 5 | 2 |
| P2 | 1 | 3 | 1 |
| P3 | 2 | 4 | 3 |
| P4 | 3 | 2 | 2 |

## Definitions
- **Completion Time (CT):** time at which a process finishes.
- **Turnaround Time (TAT):** `CT - Arrival Time`.
- **Waiting Time (WT):** `TAT - Burst Time`.
- **Response Time (RT):** first CPU start time minus arrival time.

## Project structure
```text
cpu_scheduling_visualizer/
├── main.py
├── scheduler.py
├── charts.py
├── requirements.txt
├── README.md
└── tests/
    └── test_scheduler.py
```

## Run tests
```bash
python -m unittest discover -s tests -v
```

## Scheduling assumptions
- FCFS: non-preemptive; ties use the order entered.
- SJF: non-preemptive; shortest available burst is selected.
- Priority: non-preemptive; smaller numeric priority value means higher priority.
- Round Robin: preemptive; processes are queued in arrival order. Newly arrived processes are added to the ready queue before the just-run process is requeued.
- All times are integer time units. Context-switch overhead is not modelled.

## Limitations and future enhancements
- No context-switch overhead or multi-core CPU simulation.
- SJF and Priority are non-preemptive in this version.
- Future work could add SRTF, preemptive priority, context-switch cost, editable process rows, and PDF report generation.

## Academic note
Use this project as a learning starting point. Run it, test different workloads, understand the scheduling logic, and customize it before submitting. Follow your institution's rules for attribution and project submissions.
