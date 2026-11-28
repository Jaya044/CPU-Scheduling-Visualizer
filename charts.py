"""Matplotlib charts for scheduling results."""
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from scheduler import calculate_averages

def show_gantt_chart(algorithm, timeline):
    fig, ax = plt.subplots(figsize=(11, 3.5))
    labels = list(dict.fromkeys(pid for pid, _, _ in timeline))
    palette = plt.get_cmap("tab20")
    color_map = {pid: palette(i % 20) for i, pid in enumerate(labels)}
    for pid, start, end in timeline:
        rect = patches.Rectangle((start, 0.25), end-start, 0.5,
                                 facecolor="#dbeafe" if pid == "IDLE" else color_map[pid],
                                 edgecolor="#1e293b")
        ax.add_patch(rect)
        ax.text((start+end)/2, 0.5, pid, ha="center", va="center", fontsize=9)
        ax.text(start, 0.12, str(start), ha="center", va="top", fontsize=8)
    if timeline:
        ax.text(timeline[-1][2], 0.12, str(timeline[-1][2]), ha="center", va="top", fontsize=8)
    ax.set_xlim(0, max((end for _, _, end in timeline), default=1) + 1)
    ax.set_ylim(0, 1)
    ax.set_yticks([])
    ax.set_xlabel("Time")
    ax.set_title(f"{algorithm} - Gantt Chart")
    ax.grid(axis="x", alpha=0.2)
    fig.tight_layout()
    plt.show()

def show_comparison_chart(results):
    names = list(results)
    avgs = [calculate_averages(results[n]["metrics"]) for n in names]
    metrics = ["waiting", "turnaround", "response"]
    fig, ax = plt.subplots(figsize=(9, 5))
    x = list(range(len(names)))
    width = 0.24
    for i, metric in enumerate(metrics):
        ax.bar([v + (i-1)*width for v in x], [a[metric] for a in avgs],
               width=width, label=metric.title() + " Time")
    ax.set_xticks(x, names)
    ax.set_ylabel("Average time units")
    ax.set_title("Scheduling Algorithm Performance Comparison")
    ax.legend()
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    plt.show()
