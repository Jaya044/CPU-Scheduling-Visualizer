"""CPU Scheduling Visualizer & Performance Analyzer
Run: python main.py
"""
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from scheduler import Process, schedule, calculate_averages
from charts import show_gantt_chart, show_comparison_chart

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("CPU Scheduling Visualizer & Performance Analyzer")
        self.geometry("1120x760")
        self.minsize(900, 620)
        self.configure(bg="#f3f6fb")
        self.results = {}
        self._build_ui()

    def _build_ui(self):
        header = tk.Frame(self, bg="#172554", padx=22, pady=16)
        header.pack(fill="x")
        tk.Label(header, text="CPU Scheduling Visualizer", font=("Segoe UI", 22, "bold"),
                 fg="white", bg="#172554").pack(anchor="w")
        tk.Label(header, text="Compare FCFS, SJF, Priority and Round Robin scheduling",
                 font=("Segoe UI", 10), fg="#dbeafe", bg="#172554").pack(anchor="w", pady=(4, 0))

        body = tk.Frame(self, bg="#f3f6fb", padx=18, pady=14)
        body.pack(fill="both", expand=True)

        entry_box = ttk.LabelFrame(body, text="Process Details", padding=12)
        entry_box.pack(fill="x")
        labels = ["Process ID", "Arrival Time", "Burst Time", "Priority"]
        self.entries = {}
        for col, label in enumerate(labels):
            ttk.Label(entry_box, text=label).grid(row=0, column=col, padx=6, sticky="w")
            ent = ttk.Entry(entry_box, width=18)
            ent.grid(row=1, column=col, padx=6, pady=5, sticky="ew")
            self.entries[label] = ent
        self.entries["Process ID"].insert(0, "P1")
        self.entries["Arrival Time"].insert(0, "0")
        self.entries["Burst Time"].insert(0, "5")
        self.entries["Priority"].insert(0, "2")

        buttons = ttk.Frame(entry_box)
        buttons.grid(row=1, column=4, padx=8)
        ttk.Button(buttons, text="Add Process", command=self.add_process).pack(side="left", padx=3)
        ttk.Button(buttons, text="Remove Selected", command=self.remove_process).pack(side="left", padx=3)
        ttk.Button(buttons, text="Load Sample", command=self.load_sample).pack(side="left", padx=3)

        self.process_table = ttk.Treeview(entry_box, columns=labels, show="headings", height=5)
        for label in labels:
            self.process_table.heading(label, text=label)
            self.process_table.column(label, width=150, anchor="center")
        self.process_table.grid(row=2, column=0, columnspan=5, sticky="ew", padx=6, pady=(10, 2))
        entry_box.columnconfigure(0, weight=1)
        entry_box.columnconfigure(1, weight=1)
        entry_box.columnconfigure(2, weight=1)
        entry_box.columnconfigure(3, weight=1)

        controls = ttk.LabelFrame(body, text="Run Scheduler", padding=10)
        controls.pack(fill="x", pady=12)
        ttk.Label(controls, text="Algorithm:").pack(side="left", padx=(2, 6))
        self.algorithm = tk.StringVar(value="All Algorithms")
        ttk.Combobox(controls, textvariable=self.algorithm, state="readonly", width=22,
                     values=["All Algorithms", "FCFS", "SJF", "Priority", "Round Robin"]).pack(side="left")
        ttk.Label(controls, text="  Time Quantum (RR):").pack(side="left", padx=(12, 5))
        self.quantum = ttk.Entry(controls, width=8)
        self.quantum.insert(0, "2")
        self.quantum.pack(side="left")
        ttk.Button(controls, text="Run", command=self.run_schedulers).pack(side="left", padx=12)
        ttk.Button(controls, text="Show Gantt Chart", command=self.show_gantt).pack(side="left", padx=3)
        ttk.Button(controls, text="Compare Algorithms", command=self.show_comparison).pack(side="left", padx=3)
        ttk.Button(controls, text="Export Results CSV", command=self.export_csv).pack(side="left", padx=3)

        results_box = ttk.LabelFrame(body, text="Scheduling Results", padding=10)
        results_box.pack(fill="both", expand=True)
        columns = ["Algorithm", "Process", "Start", "Completion", "Waiting", "Turnaround", "Response"]
        self.result_table = ttk.Treeview(results_box, columns=columns, show="headings")
        widths = [130, 90, 90, 110, 100, 110, 100]
        for c, w in zip(columns, widths):
            self.result_table.heading(c, text=c)
            self.result_table.column(c, width=w, anchor="center")
        self.result_table.pack(fill="both", expand=True)
        self.summary = tk.StringVar(value="Add processes and click Run to see results.")
        ttk.Label(results_box, textvariable=self.summary, font=("Segoe UI", 10, "bold"),
                  foreground="#1e3a8a").pack(anchor="w", pady=(8, 0))

        self.status = tk.StringVar(value="Ready")
        ttk.Label(self, textvariable=self.status, relief="sunken", anchor="w").pack(fill="x", side="bottom")

    def add_process(self):
        try:
            pid = self.entries["Process ID"].get().strip()
            at = int(self.entries["Arrival Time"].get())
            bt = int(self.entries["Burst Time"].get())
            pr = int(self.entries["Priority"].get())
            if not pid:
                raise ValueError("Process ID cannot be empty.")
            if at < 0 or bt <= 0:
                raise ValueError("Arrival time must be >= 0 and burst time must be > 0.")
            existing = {self.process_table.item(i, "values")[0] for i in self.process_table.get_children()}
            if pid in existing:
                raise ValueError("Process IDs must be unique.")
            self.process_table.insert("", "end", values=(pid, at, bt, pr))
            self.entries["Process ID"].delete(0, "end")
            self.entries["Process ID"].insert(0, f"P{len(existing)+2}")
            self.entries["Arrival Time"].delete(0, "end")
            self.entries["Arrival Time"].insert(0, "0")
            self.entries["Burst Time"].delete(0, "end")
            self.entries["Burst Time"].insert(0, "4")
        except ValueError as exc:
            messagebox.showerror("Invalid input", str(exc))

    def remove_process(self):
        for item in self.process_table.selection():
            self.process_table.delete(item)

    def load_sample(self):
        for item in self.process_table.get_children():
            self.process_table.delete(item)
        sample = [("P1", 0, 5, 2), ("P2", 1, 3, 1), ("P3", 2, 4, 3), ("P4", 3, 2, 2)]
        for row in sample:
            self.process_table.insert("", "end", values=row)
        self.status.set("Sample processes loaded.")

    def get_processes(self):
        processes = []
        for item in self.process_table.get_children():
            pid, at, bt, pr = self.process_table.item(item, "values")
            processes.append(Process(str(pid), int(at), int(bt), int(pr)))
        if not processes:
            raise ValueError("Please add at least one process.")
        return processes

    def run_schedulers(self):
        try:
            processes = self.get_processes()
            selected = self.algorithm.get()
            quantum = int(self.quantum.get())
            if quantum <= 0:
                raise ValueError("Time quantum must be a positive integer.")
            names = ["FCFS", "SJF", "Priority", "Round Robin"] if selected == "All Algorithms" else [selected]
            self.results = {}
            for name in names:
                self.results[name] = schedule(processes, name, quantum)
            for item in self.result_table.get_children():
                self.result_table.delete(item)
            summary_parts = []
            for name, result in self.results.items():
                for row in result["metrics"]:
                    self.result_table.insert("", "end", values=(
                        name, row["pid"], row["start"], row["completion"],
                        row["waiting"], row["turnaround"], row["response"]))
                avg = calculate_averages(result["metrics"])
                summary_parts.append(f'{name}: Avg WT {avg["waiting"]:.2f} | Avg TAT {avg["turnaround"]:.2f} | Avg RT {avg["response"]:.2f}')
            self.summary.set("     ||     ".join(summary_parts))
            self.status.set("Scheduling completed successfully.")
        except (ValueError, KeyError) as exc:
            messagebox.showerror("Cannot run scheduler", str(exc))

    def show_gantt(self):
        if not self.results:
            messagebox.showinfo("No results", "Run a scheduling algorithm first.")
            return
        name = self.algorithm.get()
        if name == "All Algorithms":
            name = "FCFS"
        if name not in self.results:
            name = next(iter(self.results))
        show_gantt_chart(name, self.results[name]["timeline"])

    def show_comparison(self):
        if not self.results:
            messagebox.showinfo("No results", "Run all algorithms first (choose All Algorithms).")
            return
        if len(self.results) < 2:
            messagebox.showinfo("Comparison", "Select All Algorithms and click Run to compare.")
            return
        show_comparison_chart(self.results)

    def export_csv(self):
        if not self.results:
            messagebox.showinfo("No results", "Run an algorithm first.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".csv",
                    filetypes=[("CSV files", "*.csv")], initialfile="scheduling_results.csv")
        if not path:
            return
        import csv
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Algorithm", "Process", "Start", "Completion", "Waiting", "Turnaround", "Response"])
            for name, result in self.results.items():
                for row in result["metrics"]:
                    writer.writerow([name, row["pid"], row["start"], row["completion"],
                                     row["waiting"], row["turnaround"], row["response"]])
        self.status.set(f"Results exported to {path}")
        messagebox.showinfo("Export complete", "CSV file saved successfully.")

if __name__ == "__main__":
    app = App()
    app.load_sample()
    app.mainloop()
