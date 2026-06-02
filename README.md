# COE 302 Assignment 3 - CPU Scheduling Simulator

Java Swing CPU scheduling simulator for **FCFS**, **Round Robin**, and **STCF** with a dual-row Gantt chart that shows CPU and I/O activity at the same time.

## Project Summary

This project simulates process scheduling in a single-CPU, single-I/O-device environment. Processes arrive at configured times and follow alternating burst sequences such as:

```text
CPU:6, IO:4, CPU:5
```

The simulator uses a virtual system clock and a deterministic tick loop. It does not create one Java thread per process.

## Features

- Interactive Java Swing GUI
- Add/remove processes from the input table
- Load the default report sample data
- Algorithm selector for FCFS, Round Robin, and STCF
- Round Robin quantum input enabled only when Round Robin is selected
- Start, pause, reset, and run-to-end controls
- Dynamic dual-row Gantt chart
- Separate CPU and I/O rows with timeline labels
- Stable color coding for each process
- Metrics table for finish time, turnaround time, and waiting time
- Summary average waiting time and CPU utilization
- Command-line sample mode for report verification

## Requirements

- Java JDK 17 or newer
- No external Java libraries are required

The project was verified with:

```text
javac 26.0.1
```

## Repository Structure

```text
COE302_Assignment3/
  src/
    CpuSchedulingSimulator.java
  deliverables/
    Sercan_Ozkan_220611005_COE302_Assignment3_Report.pdf
    report_assets/
  tools/
    build_report.py
  README.md
  README_RUN.txt
```

## Compile

From the project root:

```bash
javac src/CpuSchedulingSimulator.java
```

## Run the GUI

```bash
java -cp src CpuSchedulingSimulator
```

## Run the Built-In Sample Verification

```bash
java -cp src CpuSchedulingSimulator --sample
```

This prints the CPU timeline, I/O timeline, process metrics, average waiting time, and CPU utilization for the report data set.

## Default Sample Data

| Process | Arrival | Burst Sequence |
|---|---:|---|
| P1 | 0 | CPU:6, IO:4, CPU:5 |
| P2 | 1 | CPU:3, IO:5, CPU:4 |
| P3 | 2 | CPU:8, IO:3, CPU:2 |
| P4 | 4 | CPU:4, IO:4, CPU:6 |

## Scheduling Rules

### FCFS

FCFS is non-preemptive. A process keeps the CPU until the current CPU burst completes. When that burst completes, the process either moves to I/O or exits if no bursts remain.

### Round Robin

Round Robin is preemptive. The simulator tracks a quantum counter for the currently running process. If the current CPU burst is not finished when the quantum expires, the process is interrupted and moved to the back of the ready queue with its remaining burst time preserved.

### STCF

STCF is strictly preemptive. At each tick, the scheduler checks new arrivals and processes returning from I/O. If a ready process has a shorter remaining CPU burst than the currently running process, the running process is preempted immediately.

## Metrics

- **Finish time:** time when the process completes its final CPU burst
- **Turnaround time:** finish time minus arrival time
- **Waiting time:** total time spent in the ready queue
- **Average waiting time:** mean waiting time across all processes
- **CPU utilization:** CPU busy ticks divided by total makespan

## Assignment Compliance Matrix

| Requirement | Status | Implementation |
|---|---|---|
| FCFS scheduling | Done | Non-preemptive ready queue |
| Round Robin scheduling | Done | Preemptive quantum counter |
| STCF scheduling | Done | Shortest remaining current CPU burst preemption |
| CPU-I/O-CPU bursts | Done | Alternating burst parser and state machine |
| Single CPU and single I/O device | Done | Independent CPU and I/O current slots |
| Interactive process input | Done | Editable Swing process table |
| Add/remove processes | Done | Input panel buttons |
| Algorithm selector | Done | Swing combo box |
| RR quantum input | Done | Enabled only for Round Robin |
| Start/pause/reset | Done | Simulation timer controls |
| Dual-row Gantt chart | Done | Custom Swing `GanttPanel` |
| Timeline axis | Done | Tick labels under both rows |
| Color coding | Done | Per-process palette |
| Finish/turnaround/waiting metrics | Done | Metrics panel |
| Average waiting and CPU utilization | Done | Summary label |
| Technical report | Done | PDF report in `deliverables/` |

## GUI Screenshots Included

The PDF report includes actual Java Swing application screenshots generated from the simulator:

1. Main input configuration panel with P1-P4 visible
2. Round Robin selected with quantum input enabled and set to `3`
3. Completed dual-row Gantt chart with CPU row, I/O row, timeline, and legend
4. Statistics panel after simulation completion

The screenshot files are stored under:

```text
deliverables/report_assets/app_screenshots/
```

## Submission Package

The submission ZIP can be generated from the PDF report and Java source. Generated ZIP files are intentionally ignored by git to keep the repository clean.

```text
deliverables/SercanOzkan_COE302_Asst3.zip
```

It contains:

- `CpuSchedulingSimulator.java`
- `Sercan_Ozkan_220611005_COE302_Assignment3_Report.pdf`

## Notes

- The GUI is intentionally implemented in a single Java source file to keep compilation simple for assignment submission.
- The report generator in `tools/build_report.py` is optional and is used only to regenerate report files and visual assets.
