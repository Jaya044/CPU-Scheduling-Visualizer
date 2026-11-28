"""Scheduling algorithms and metric calculations."""
from dataclasses import dataclass
from collections import deque

@dataclass
class Process:
    pid: str
    arrival: int
    burst: int
    priority: int = 0

def _metrics(processes, first_start, completion):
    rows = []
    for p in processes:
        ct = completion[p.pid]
        tat = ct - p.arrival
        wt = tat - p.burst
        rt = first_start[p.pid] - p.arrival
        rows.append({"pid": p.pid, "start": first_start[p.pid], "completion": ct,
                     "waiting": wt, "turnaround": tat, "response": rt})
    return sorted(rows, key=lambda r: r["pid"])

def calculate_averages(metrics):
    n = len(metrics)
    return {
        "waiting": sum(x["waiting"] for x in metrics) / n,
        "turnaround": sum(x["turnaround"] for x in metrics) / n,
        "response": sum(x["response"] for x in metrics) / n,
    }

def schedule(processes, algorithm, quantum=2):
    """Return {'timeline': [(pid,start,end),...], 'metrics': [...] }.

    SJF and Priority are non-preemptive. Lower numeric priority means higher priority.
    Round Robin is preemptive.
    """
    ps = list(processes)
    if not ps:
        raise ValueError("At least one process is required.")
    if any(p.arrival < 0 or p.burst <= 0 for p in ps):
        raise ValueError("Arrival times must be non-negative and burst times positive.")
    if len({p.pid for p in ps}) != len(ps):
        raise ValueError("Process IDs must be unique.")
    if algorithm not in {"FCFS", "SJF", "Priority", "Round Robin"}:
        raise ValueError("Unknown scheduling algorithm.")

    timeline = []
    first = {}
    completion = {}
    time = 0

    def add(pid, start, end):
        if end > start:
            timeline.append((pid, start, end))

    if algorithm in {"FCFS", "SJF", "Priority"}:
        pending = list(ps)
        while pending:
            ready = [p for p in pending if p.arrival <= time]
            if not ready:
                next_time = min(p.arrival for p in pending)
                add("IDLE", time, next_time)
                time = next_time
                ready = [p for p in pending if p.arrival <= time]
            if algorithm == "FCFS":
                chosen = min(ready, key=lambda p: (p.arrival, ps.index(p)))
            elif algorithm == "SJF":
                chosen = min(ready, key=lambda p: (p.burst, p.arrival, ps.index(p)))
            else:
                chosen = min(ready, key=lambda p: (p.priority, p.arrival, ps.index(p)))
            start = time
            first.setdefault(chosen.pid, start)
            time += chosen.burst
            add(chosen.pid, start, time)
            completion[chosen.pid] = time
            pending.remove(chosen)
    else:
        if quantum <= 0:
            raise ValueError("Time quantum must be positive.")
        ordered = sorted(enumerate(ps), key=lambda x: (x[1].arrival, x[0]))
        remaining = {p.pid: p.burst for p in ps}
        queue = deque()
        idx = 0
        while idx < len(ordered) or queue:
            if not queue and idx < len(ordered) and time < ordered[idx][1].arrival:
                next_time = ordered[idx][1].arrival
                add("IDLE", time, next_time)
                time = next_time
            while idx < len(ordered) and ordered[idx][1].arrival <= time:
                queue.append(ordered[idx][1])
                idx += 1
            if not queue:
                continue
            p = queue.popleft()
            first.setdefault(p.pid, time)
            run_for = min(quantum, remaining[p.pid])
            start = time
            time += run_for
            remaining[p.pid] -= run_for
            add(p.pid, start, time)
            while idx < len(ordered) and ordered[idx][1].arrival <= time:
                queue.append(ordered[idx][1])
                idx += 1
            if remaining[p.pid] > 0:
                queue.append(p)
            else:
                completion[p.pid] = time

    return {"timeline": timeline, "metrics": _metrics(ps, first, completion)}
