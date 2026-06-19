import tkinter as tk
from tkinter import ttk, messagebox
from collections import deque
import colorsys

class Process:
    def __init__(self, pid, at, bt):
        self.pid = pid
        self.arrival = int(at)
        self.burst = int(bt)
        self.remaining = int(bt)
        self.start = -1
        self.completion = 0
        self.wait = 0
        self.turn = 0

class ModernRRApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Round Robin Scheduler")
        self.root.geometry("1400x850")

        # Color scheme
        self.colors = {
            "primary": "#4f46e5",
            "secondary": "#10b981",
            "accent": "#3b82f6",
            "warning": "#f59e0b",
            "danger": "#ef4444",
            "success": "#10b981",
            "light_bg": "#f8fafc",
            "dark_bg": "#1e293b",
            "card_bg": "#ffffff",
            "card_dark": "#334155",
            "text_light": "#1e293b",
            "text_dark": "#f1f5f9",
            "border": "#e2e8f0",
            "hover": "#f1f5f9"
        }

        # Gantt chart color palette
        self.gantt_colors = [
            "#4f46e5", "#3b82f6", "#2563eb", "#1d4ed8", "#6366f1", "#8b5cf6", "#a855f7", "#d946ef",
            "#10b981", "#059669", "#047857", "#065f46", "#84cc16", "#65a30d", "#4d7c0f", "#16a34a",
            "#f59e0b", "#d97706", "#b45309", "#f97316", "#ea580c", "#dc2626", "#ef4444", "#b91c1c",
            "#06b6d4", "#0891b2", "#0e7490", "#155e75", "#14b8a6", "#0d9488", "#0f766e", "#115e59"
        ]

        # Fonts
        self.fonts = {
            "title": ("Segoe UI", 24, "bold"),
            "heading": ("Segoe UI", 16, "bold"),
            "subheading": ("Segoe UI", 14, "bold"),
            "body": ("Segoe UI", 12),
            "small": ("Segoe UI", 11),
            "table_header": ("Segoe UI", 12, "bold"),
            "table_content": ("Segoe UI", 11)
        }

        # Zoom properties
        self.zoom_level = 1.0
        self.min_zoom = 0.5
        self.max_zoom = 3.0
        self.zoom_step = 0.2
        self.base_scale = 20

        # Setup styles
        self.setup_styles()

        self.time_quantum = tk.IntVar(value=3)
        self.num_processes = tk.IntVar(value=5)
        self.process_entries = []
        self.processes = []
        self.gantt = []
        self.step_index = 0

        self.build_ui()

    def setup_styles(self):
        """Configure ttk styles for modern look"""
        style = ttk.Style()

        # Configure Treeview style
        style.configure("Treeview",
                        background="ffffff",
                        foreground="#1e293b",
                        rowheight=28,
                        fieldbackground="ffffff",
                        font=self.fonts["table_content"])
        style.map("Treeview", background=[("selected", "#e2e8f0")])

        # Configure Treeview heading style
        style.configure("Treeview.Heading",
                        background="#f1f5f9",
                        foreground="#475569",
                        font=self.fonts["table_header"],
                        relief="flat",
                        padding=8)
        style.map("Treeview.Heading", background=[("active", "#e2e8f0")])

    def create_button(self, parent, text, command, color="primary", icon=None):
        """Create a modern styled button"""
        btn = tk.Button(parent,
                        text=text,
                        command=command,
                        bg=self.colors[color],
                        fg="white",
                        font=self.fonts["body"],
                        relief="flat",
                        padx=20,
                        pady=8,
                        cursor="hand2",
                        bd=0)
        # Add hover effect
        btn.bind("<Enter>", lambda e: btn.config(bg=self.adjust_color(self.colors[color], -20)))
        btn.bind("<Leave>", lambda e: btn.config(bg=self.colors[color]))
        return btn

    def adjust_color(self, color, amount):
        """Lighten or darken a color"""
        rgb = tuple(int(color[i:i+2], 16) for i in (1, 3, 5))
        hls = colorsys.rgb_to_hls(rgb[0]/255, rgb[1]/255, rgb[2]/255)
        new_lightness = max(0, min(1, hls[1] + amount/255))
        rgb = colorsys.hls_to_rgb(hls[0], new_lightness, hls[2])
        return f"#{int(rgb[0]*255):02x}{int(rgb[1]*255):02x}{int(rgb[2]*255):02x}"

    def get_process_color(self, pid, index):
        """Get a consistent color for a process based on PID and index"""
        pid_num = int(pid[1:]) if pid[1:].isdigit() else 0
        color_index = (pid_num + index) % len(self.gantt_colors)
        return self.gantt_colors[color_index]

    def create_card(self, parent, title=""):
        """Create a card container with shadow effect"""
        card = tk.Frame(parent,
                        bg="white",
                        relief="flat",
                        bd=0,
                        highlightbackground="#e2e8f0",
                        highlightthickness=1)
        if title:
            title_frame = tk.Frame(card, bg="white")
            title_frame.pack(fill="x", padx=20, pady=(12, 8))
            tk.Label(title_frame,
                     text=title,
                     bg="white",
                     fg="#1e293b",
                     font=self.fonts["heading"]).pack(side="left")
        return card

    def build_ui(self):
        # Create main container
        main_container = tk.Frame(self.root, bg=self.colors["light_bg"])
        main_container.pack(fill="both", expand=True, padx=20, pady=15)

        # Header
        header_frame = tk.Frame(main_container, bg=self.colors["light_bg"])
        header_frame.pack(fill="x", pady=(0, 15))
        tk.Label(header_frame,
                 text=" Round Robin CPU Scheduler",
                 bg=self.colors["light_bg"],
                 fg=self.colors["primary"],
                 font=self.fonts["title"]).pack(side="left")
        tk.Label(header_frame,
                 text="Visualize CPU scheduling with Round Robin algorithm",
                 bg=self.colors["light_bg"],
                 fg="#64748b",
                 font=self.fonts["small"]).pack(side="left", padx=(15, 0), pady=8)

        # Main content area
        content_frame = tk.Frame(main_container, bg=self.colors["light_bg"])
        content_frame.pack(fill="both", expand=True)
        content_frame.grid_columnconfigure(0, weight=1, minsize=450)
        content_frame.grid_columnconfigure(1, weight=2, minsize=850)

        # LEFT PANEL - Controls & Process Table
        left_panel = self.create_card(content_frame, " Controls & Process Table")
        left_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 15))

        # Control inputs frame
        controls_frame = tk.Frame(left_panel, bg="white")
        controls_frame.pack(fill="x", padx=20, pady=12)

        # Number of processes control
        tk.Label(controls_frame,
                 text="Number of Processes:",
                 bg="white",
                 fg="#475569",
                 font=self.fonts["body"]).grid(row=0, column=0, sticky="w", pady=6)
        num_frame = tk.Frame(controls_frame, bg="white")
        num_frame.grid(row=0, column=1, sticky="w", pady=6, padx=(10, 0))
        tk.Entry(num_frame,
                 textvariable=self.num_processes,
                 width=10,
                 font=self.fonts["body"],
                 relief="solid",
                 bd=1,
                 highlightbackground=self.colors["border"],
                 highlightthickness=1).pack(side="left")
        self.create_button(num_frame, "Set", self.set_num_processes, "accent").pack(side="left", padx=(5, 0))

        # Time Quantum control
        tk.Label(controls_frame,
                 text="Time Quantum:",
                 bg="white",
                 fg="#475569",
                 font=self.fonts["body"]).grid(row=1, column=0, sticky="w", pady=6)
        tq_frame = tk.Frame(controls_frame, bg="white")
        tq_frame.grid(row=1, column=1, sticky="w", pady=6, padx=(10, 0))
        tk.Entry(tq_frame,
                 textvariable=self.time_quantum,
                 width=10,
                 font=self.fonts["body"],
                 relief="solid",
                 bd=1,
                 highlightbackground=self.colors["border"],
                 highlightthickness=1).pack(side="left")

        # Action buttons
        button_frame = tk.Frame(left_panel, bg="white")
        button_frame.pack(fill="x", padx=20, pady=12)
        self.create_button(button_frame, "Run Simulation", self.run_sim, "success").pack(fill="x", pady=4)
        self.create_button(button_frame, "Clear All", self.clear_all, "danger").pack(fill="x", pady=4)

        # Process Table Frame
        table_frame = tk.Frame(left_panel, bg="white")
        table_frame.pack(fill="both", expand=True, padx=20, pady=(0, 15))
        tk.Label(table_frame,
                 text="Process Input Table",
                 bg="white",
                 fg="#475569",
                 font=self.fonts["subheading"]).pack(anchor="w", pady=(0, 8))

        # Scrollable process table
        canvas = tk.Canvas(table_frame, bg="white", highlightthickness=0, height=180)
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg="white")
        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.configure(yscrollcommand=scrollbar.set)

        # Table header
        header_style = {"bg": "#f8fafc", "fg": "#475569", "font": self.fonts["table_header"],
                        "relief": "flat", "bd": 0, "padx": 12, "pady": 10}
        headers = ["PID", "Arrival Time", "Burst Time", "Action"]
        for col, header in enumerate(headers):
            tk.Label(scrollable_frame, text=header, **header_style).grid(
                row=0, column=col, sticky="ew", padx=2, pady=2)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.table_frame = scrollable_frame

        # Initialize with default processes
        for i in range(self.num_processes.get()):
            self.add_process()

        # RIGHT PANEL - Visualization & Results
        right_panel = tk.Frame(content_frame, bg=self.colors["light_bg"])
        right_panel.grid(row=0, column=1, sticky="new")
        right_container = tk.Frame(right_panel, bg=self.colors["light_bg"])
        right_container.pack(fill="both", expand=True)

        # GANTT CHART SECTION
        gantt_card = self.create_card(right_container, "Gantt Chart")
        gantt_card.pack(fill="both", expand=True, pady=(0, 10))
        gantt_inner = tk.Frame(gantt_card, bg="white")
        gantt_inner.pack(fill="both", expand=True, padx=20, pady=12)

        # Zoom controls
        zoom_frame = tk.Frame(gantt_inner, bg="white")
        zoom_frame.pack(fill="x", pady=(0, 8))
        tk.Label(zoom_frame,
                 text="Gantt Chart Controls:",
                 bg="white",
                 fg="#475569",
                 font=self.fonts["body"]).pack(side="left", padx=(0, 10))
        tk.Button(zoom_frame,
                  text=" Zoom Out",
                  command=self.zoom_out,
                  bg="#e2e8f0",
                  fg="#475569",
                  font=self.fonts["small"],
                  relief="flat",
                  padx=12,
                  pady=5,
                  cursor="hand2").pack(side="left", padx=(0, 5))
        tk.Button(zoom_frame,
                  text=" Reset Zoom",
                  command=self.reset_zoom,
                  bg="#3b82f6",
                  fg="white",
                  font=self.fonts["small"],
                  relief="flat",
                  padx=12,
                  pady=5,
                  cursor="hand2").pack(side="left", padx=5)
        tk.Button(zoom_frame,
                  text=" Zoom In",
                  command=self.zoom_in,
                  bg="#e2e8f0",
                  fg="#475569",
                  font=self.fonts["small"],
                  relief="flat",
                  padx=12,
                  pady=5,
                  cursor="hand2").pack(side="left", padx=(5, 0))
        self.zoom_label = tk.Label(zoom_frame,
                                   text=f"Zoom: {self.zoom_level*100:.0f}%",
                                   bg="white",
                                   fg="#64748b",
                                   font=self.fonts["body"])
        self.zoom_label.pack(side="left", padx=(20, 0))

        # Gantt chart container
        gantt_chart_frame = tk.Frame(gantt_inner, bg="white")
        gantt_chart_frame.pack(fill="both", expand=True)
        gantt_drawing_frame = tk.Frame(gantt_chart_frame, bg="white", height=90)
        gantt_drawing_frame.pack(fill="x", pady=(0, 5))
        gantt_drawing_frame.pack_propagate(False)

        gantt_canvas_container = tk.Frame(gantt_drawing_frame, bg="white")
        gantt_canvas_container.pack(fill="both", expand=True)
        self.gantt_canvas = tk.Canvas(gantt_canvas_container, bg="white",
                                      highlightthickness=0, height=80)
        self.gantt_canvas.pack(side="top", fill="both", expand=True)

        gantt_h_scroll = tk.Scrollbar(gantt_drawing_frame, orient="horizontal",
                                      command=self.gantt_canvas.xview)
        self.gantt_canvas.configure(xscrollcommand=gantt_h_scroll.set)
        gantt_h_scroll.pack(side="bottom", fill="x")

        # Timeline frame
        timeline_frame = tk.Frame(gantt_chart_frame, bg="white", height=35)
        timeline_frame.pack(fill="x", pady=(0, 5))
        timeline_frame.pack_propagate(False)
        timeline_canvas_container = tk.Frame(timeline_frame, bg="white")
        timeline_canvas_container.pack(fill="both", expand=True)
        self.timeline_canvas = tk.Canvas(timeline_canvas_container, bg="white",
                                         highlightthickness=0, height=30)
        self.timeline_canvas.pack(side="top", fill="both", expand=True)

        timeline_h_scroll = tk.Scrollbar(timeline_frame, orient="horizontal",
                                         command=self.timeline_canvas.xview)
        self.timeline_canvas.configure(xscrollcommand=timeline_h_scroll.set)
        timeline_h_scroll.pack(side="bottom", fill="x")

        # Link scrollbars
        def sync_scrollbar(*args):
            gantt_h_scroll.set(*args)
            timeline_h_scroll.set(*args)
            self.gantt_canvas.xview_moveto(args[0])
            self.timeline_canvas.xview_moveto(args[0])

        self.gantt_canvas.configure(xscrollcommand=lambda *args: sync_scrollbar(*args))
        self.timeline_canvas.configure(xscrollcommand=lambda *args: sync_scrollbar(*args))

        # COMPUTATION SUMMARY
        computation_card = self.create_card(right_container, " Computation Summary")
        computation_card.pack(fill="x", pady=(0, 10))
        computation_inner = tk.Frame(computation_card, bg="white")
        computation_inner.pack(fill="x", padx=20, pady=12)
        comp_columns = tk.Frame(computation_inner, bg="white")
        comp_columns.pack(fill="x")

        left_comp = tk.Frame(comp_columns, bg="white")
        left_comp.pack(side="left", fill="both", expand=True)
        self.avg_wait_label_comp = tk.Label(left_comp, text="Avg Wait Time: 0.00",
                                            bg="white", fg="#10b981", font=self.fonts["body"])
        self.avg_wait_label_comp.pack(anchor="w", pady=4)
        self.avg_turnaround_label_comp = tk.Label(left_comp, text="Avg Turnaround: 0.00",
                                                  bg="white", fg="#f59e0b", font=self.fonts["body"])
        self.avg_turnaround_label_comp.pack(anchor="w", pady=4)

        right_comp = tk.Frame(comp_columns, bg="white")
        right_comp.pack(side="right", fill="both", expand=True)
        self.total_wait_label_comp = tk.Label(right_comp, text="Total Wait: 0",
                                              bg="white", fg="#4f46e5", font=self.fonts["body"])
        self.total_wait_label_comp.pack(anchor="w", pady=4)
        self.total_turnaround_label_comp = tk.Label(right_comp, text="Total Turnaround: 0",
                                                    bg="white", fg="#ef4444", font=self.fonts["body"])
        self.total_turnaround_label_comp.pack(anchor="w", pady=4)

        # DETAILED RESULTS
        results_card = self.create_card(right_container, " Detailed Results")
        results_card.pack(fill="both", expand=True, pady=(0, 0))
        results_inner = tk.Frame(results_card, bg="white")
        results_inner.pack(fill="both", expand=True, padx=20, pady=12)

        columns = ("PID", "Arrival", "Burst", "Completion", "Waiting", "Turnaround")
        self.tree = ttk.Treeview(results_inner, columns=columns, show="headings", height=8)
        column_configs = [
            ("PID", 70, "center"),
            ("Arrival", 90, "center"),
            ("Burst", 90, "center"),
            ("Completion", 110, "center"),
            ("Waiting", 110, "center"),
            ("Turnaround", 110, "center")
        ]
        for col, width, anchor in column_configs:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=width, anchor=anchor, minwidth=70)

        tree_vscroll = ttk.Scrollbar(results_inner, orient="vertical", command=self.tree.yview)
        tree_hscroll = ttk.Scrollbar(results_inner, orient="horizontal", command=self.tree.xview)
        self.tree.configure(vscrollcommand=tree_vscroll.set, xscrollcommand=tree_hscroll.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        tree_vscroll.grid(row=0, column=1, sticky="ns")
        tree_hscroll.grid(row=1, column=0, sticky="ew")
        results_inner.grid_rowconfigure(0, weight=1)
        results_inner.grid_columnconfigure(0, weight=1)

    def update_scrollregion(self, event=None):
        """Update the scroll region of both canvases"""
        if hasattr(self, 'gantt_canvas'):
            self.gantt_canvas.configure(scrollregion=self.gantt_canvas.bbox("all"))
        if hasattr(self, 'timeline_canvas'):
            self.timeline_canvas.configure(scrollregion=self.timeline_canvas.bbox("all"))

    def set_num_processes(self):
        """Set the number of processes based on user input"""
        try:
            num = self.num_processes.get()
            if num <= 0:
                messagebox.showerror("Error", "Number of processes must be > 0")
                return
            if num > 1000:
                messagebox.showerror("Error", "Maximum 1000 processes allowed")
                self.num_processes.set(1000)
                return
            current_count = len(self.process_entries)
            if num > current_count:
                for i in range(num - current_count):
                    self.add_process()
            elif num < current_count:
                for i in range(current_count - num):
                    self.delete_last_row()
            self.show_notification(f"Process count set to {num}")
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid number")

    def show_notification(self, message):
        """Show a temporary notification"""
        notification = tk.Toplevel(self.root)
        notification.wm_overrideredirect(True)
        notification.configure(bg="#10b981")
        x = self.root.winfo_x() + 1000
        y = self.root.winfo_y() + 50
        notification.geometry(f"+{x}+{y}")
        label = tk.Label(notification, text=message, bg="#10b981", fg="white",
                         font=self.fonts["body"], padx=20, pady=10)
        label.pack()
        notification.after(2000, notification.destroy)

    def delete_last_row(self):
        """Delete the last process row"""
        if self.process_entries:
            last_row = self.process_entries[-1]["row"]
            last_row.destroy()
            del self.process_entries[-1]
            # Renumber PIDs
            for i, p in enumerate(self.process_entries):
                new_pid = f"P{i+1}"
                p["pid"] = new_pid
                for widget in p["row"].grid_slaves(row=0, column=0):
                    widget.config(text=new_pid)

    def add_process(self):
        row_num = len(self.process_entries) + 1
        pid = f"P{row_num}"
        row = tk.Frame(self.table_frame, bg="white")
        row.grid(row=row_num, column=0, columnspan=4, sticky="ew", pady=2)
        for i in range(4):
            row.grid_columnconfigure(i, weight=1)

        at = tk.StringVar(value="0")
        bt = tk.StringVar(value=str((row_num % 5) + 3))

        # PID label
        tk.Label(row, text=pid, bg="white", fg="#475569",
                 font=self.fonts["table_content"], width=8).grid(row=0, column=0, padx=4, pady=4)

        entry_style = {
            "font": self.fonts["table_content"],
            "relief": "solid",
            "bd": 1,
            "highlightbackground": self.colors["border"],
            "highlightthickness": 1,
            "width": 10
        }
        arrival_entry = tk.Entry(row, textvariable=at, **entry_style)
        burst_entry = tk.Entry(row, textvariable=bt, **entry_style)
        arrival_entry.grid(row=0, column=1, padx=4, pady=4)
        burst_entry.grid(row=0, column=2, padx=4, pady=4)

        delete_btn = tk.Button(row, text="✕", command=lambda r=row: self.delete_row(r),
                               bg="#fee2e2", fg="#dc2626", font=("Segoe UI", 10),
                               relief="flat", cursor="hand2", bd=0, width=3)
        delete_btn.grid(row=0, column=3, padx=4, pady=4)
        delete_btn.bind("<Enter>", lambda e, b=delete_btn: b.config(bg="#fecaca"))
        delete_btn.bind("<Leave>", lambda e, b=delete_btn: b.config(bg="#fee2e2"))

        self.process_entries.append({
            "pid": pid,
            "arrival": at,
            "burst": bt,
            "row": row
        })

    def delete_row(self, r):
        idx = None
        for i, p in enumerate(self.process_entries):
            if p["row"] == r:
                idx = i
                break
        if idx is None:
            return
        self.process_entries[idx]["row"].destroy()
        del self.process_entries[idx]
        # Renumber
        for i, p in enumerate(self.process_entries):
            new_pid = f"P{i+1}"
            p["pid"] = new_pid
            for widget in p["row"].grid_slaves(row=0, column=0):
                widget.config(text=new_pid)
        self.num_processes.set(len(self.process_entries))

    def load_processes(self):
        """Load processes from entries into self.processes"""
        self.processes = []
        for entry in self.process_entries:
            pid = entry["pid"]
            try:
                at = int(entry["arrival"].get())
                bt = int(entry["burst"].get())
            except ValueError:
                self.show_notification(f"Invalid arrival/burst for {pid}")
                return False
            if bt <= 0:
                self.show_notification(f"Burst time must be > 0 for {pid}")
                return False
            self.processes.append(Process(pid, at, bt))
        # Sort by arrival time (for simulation)
        self.processes.sort(key=lambda p: p.arrival)
        return True

    def simulate_rr(self, tq):
        """Run Round Robin simulation and return Gantt chart list of (pid, start, end)"""
        # Copy processes to preserve original burst for later calculation
        processes = []
        for p in self.processes:
            proc = Process(p.pid, p.arrival, p.burst)
            proc.remaining = p.burst
            processes.append(proc)

        # Ready queue (deque of process indices)
        ready = deque()
        time = 0
        gantt = []
        completed = 0
        n = len(processes)
        # Sort processes by arrival (already sorted, but keep)
        processes.sort(key=lambda p: p.arrival)
        idx = 0
        last_pid = None
        start_time = time

        while completed < n:
            # Add newly arrived processes to ready queue
            while idx < n and processes[idx].arrival <= time:
                ready.append(idx)
                idx += 1

            if not ready:
                # Idle time: jump to next arrival
                if idx < n:
                    idle_start = time
                    time = processes[idx].arrival
                    # Record idle as None? We'll skip idle in gantt
                    # but we need to add an idle gap? We'll just not add anything.
                    # However, we need to update start time for next process.
                    # To keep continuity, we could record an idle block but we'll skip.
                    # We'll just start a new block when process runs.
                    # But if we skip, the timeline may have gaps; we can add an idle entry with pid None.
                    # Let's add a placeholder with pid="Idle" to show gaps.
                    if time > idle_start:
                        # Optionally add idle block
                        gantt.append(("Idle", idle_start, time))
                    continue
                else:
                    break

            # Pop next process from ready queue
            pi = ready.popleft()
            proc = processes[pi]
            # If this is a new process or resuming, record start
            if proc.remaining == proc.burst:  # first time
                proc.start = time

            # Determine execution time
            exec_time = min(tq, proc.remaining)
            proc.remaining -= exec_time
            # Record in gantt (merge with previous if same process)
            if gantt and gantt[-1][0] == proc.pid:
                # Extend previous block
                prev_pid, prev_start, prev_end = gantt[-1]
                gantt[-1] = (prev_pid, prev_start, time + exec_time)
            else:
                gantt.append((proc.pid, time, time + exec_time))
            time += exec_time

            # If process not finished, re-add to ready queue if there are others or if it still has remaining
            if proc.remaining > 0:
                # Add back to ready queue, but only if there are other processes or we are at end?
                # In RR, we add back to the end.
                ready.append(pi)
            else:
                # Process completed
                proc.completion = time
                proc.turn = proc.completion - proc.arrival
                proc.wait = proc.turn - proc.burst
                completed += 1

            # After executing, add newly arrived processes that arrived during this time
            while idx < n and processes[idx].arrival <= time:
                ready.append(idx)
                idx += 1

        # Now compute wait/turnaround for all processes (already done)
        # Store back into self.processes for display
        for i, p in enumerate(self.processes):
            # Find corresponding process in simulated list
            for sim_p in processes:
                if sim_p.pid == p.pid:
                    p.start = sim_p.start
                    p.completion = sim_p.completion
                    p.wait = sim_p.wait
                    p.turn = sim_p.turn
                    break

        return gantt

    def run_sim(self):
        if not self.process_entries:
            self.show_notification("▲ No processes to simulate")
            return
        tq = self.time_quantum.get()
        if tq <= 0:
            self.show_notification("▲ Time Quantum must be > 0")
            return
        if self.load_processes():
            self.gantt = self.simulate_rr(tq)
            self.display_results()
            self.update_computation_summary()

    def display_results(self):
        self.tree.delete(*self.tree.get_children())
        colors = ["#ffffff", "#f8fafc"]
        for i, p in enumerate(self.processes):
            tag = "even" if i % 2 == 0 else "odd"
            self.tree.insert("", "end",
                             values=(p.pid, p.arrival, p.burst,
                                     p.completion, p.wait, p.turn),
                             tags=(tag,))
        self.tree.tag_configure("even", background=colors[0])
        self.tree.tag_configure("odd", background=colors[1])
        self.draw_gantt()

    def update_computation_summary(self):
        if not self.processes:
            return
        total_wait = sum(p.wait for p in self.processes)
        total_turn = sum(p.turn for p in self.processes)
        n = len(self.processes)
        avg_wait = total_wait / n
        avg_turn = total_turn / n
        self.total_wait_label_comp.config(text=f"Total Wait: {total_wait}")
        self.total_turnaround_label_comp.config(text=f"Total Turnaround: {total_turn}")
        self.avg_wait_label_comp.config(text=f"Avg Wait Time: {avg_wait:.2f}")
        self.avg_turnaround_label_comp.config(text=f"Avg Turnaround: {avg_turn:.2f}")

    def zoom_in(self):
        if self.zoom_level < self.max_zoom:
            self.zoom_level = min(self.zoom_level + self.zoom_step, self.max_zoom)
            self.update_zoom_display()
            if self.gantt:
                self.redraw_gantt()

    def zoom_out(self):
        if self.zoom_level > self.min_zoom:
            self.zoom_level = max(self.zoom_level - self.zoom_step, self.min_zoom)
            self.update_zoom_display()
            if self.gantt:
                self.redraw_gantt()

    def reset_zoom(self):
        self.zoom_level = 1.0
        self.update_zoom_display()
        if self.gantt:
            self.redraw_gantt()

    def update_zoom_display(self):
        self.zoom_label.config(text=f"Zoom: {self.zoom_level*100:.0f}%")

    def redraw_gantt(self):
        if not self.gantt:
            return
        self.gantt_canvas.delete("all")
        self.timeline_canvas.delete("all")
        total_time = self.gantt[-1][2]
        scale = self.base_scale * self.zoom_level
        padding = 40
        total_width = max(800, total_time * scale + padding * 2)
        self.gantt_canvas.config(width=total_width, scrollregion=(0, 0, total_width, 80))
        self.timeline_canvas.config(width=total_width, scrollregion=(0, 0, total_width, 25))
        self.draw_gantt_content(total_width, scale, total_time, padding)

    def draw_gantt(self):
        self.gantt_canvas.delete("all")
        self.timeline_canvas.delete("all")
        if not self.gantt:
            return
        total_time = self.gantt[-1][2]
        scale = self.base_scale * self.zoom_level
        padding = 40
        total_width = max(800, total_time * scale + padding * 2)
        self.gantt_canvas.config(width=total_width, scrollregion=(0, 0, total_width, 80))
        self.timeline_canvas.config(width=total_width, scrollregion=(0, 0, total_width, 25))
        self.draw_gantt_content(total_width, scale, total_time, padding)

    def draw_gantt_content(self, canvas_width, scale, total_time, padding=40):
        y = 30
        bar_height = 30

        # Draw timeline base
        self.gantt_canvas.create_line(padding, y + bar_height + 5, canvas_width - padding, y + bar_height + 5,
                                      fill="#64748b", width=2)

        process_colors = {}
        timeline_positions = set()
        for i, (pid, start, end) in enumerate(self.gantt):
            if pid == "Idle":
                color = "#e2e8f0"  # light gray for idle
            else:
                if pid not in process_colors:
                    process_colors[pid] = self.get_process_color(pid, i)
                color = process_colors[pid]

            x1 = padding + start * scale
            x2 = padding + end * scale
            min_bar_width = 15
            if x2 - x1 < min_bar_width:
                x2 = x1 + min_bar_width

            # Draw rectangle
            self.gantt_canvas.create_rectangle(x1, y, x2, y + bar_height,
                                               fill=color, outline="#1e293b", width=1)

            # Draw process ID if not idle
            if pid != "Idle":
                text_x = (x1 + x2) / 2
                text_y = y + bar_height / 2
                text_color = "white" if self.is_dark_color(color) else "black"
                if (x2 - x1) >= min_bar_width:
                    font_size = 9 if (x2 - x1) < 25 else 10
                    self.gantt_canvas.create_text(text_x, text_y, text=pid,
                                                  fill=text_color, font=("Segoe UI", font_size, "bold"))
            else:
                # Draw "Idle" text
                text_x = (x1 + x2) / 2
                text_y = y + bar_height / 2
                self.gantt_canvas.create_text(text_x, text_y, text="Idle",
                                              fill="#64748b", font=("Segoe UI", 8))

            timeline_positions.add(start)
            timeline_positions.add(end)

        timeline_positions.add(0)
        timeline_positions.add(total_time)
        self.draw_timeline_numbers(sorted(timeline_positions), scale, canvas_width, padding)

        # Title
        self.gantt_canvas.create_text(canvas_width/2, 10, text="Round Robin Gantt Chart",
                                      fill="#475569", font=("Segoe UI", 12, "bold"))

    def draw_timeline_numbers(self, timeline_positions, scale, canvas_width, padding):
        self.timeline_canvas.delete("all")
        self.timeline_canvas.config(width=canvas_width)
        # Draw timeline base line
        self.timeline_canvas.create_line(padding, 3, canvas_width - padding, 3,
                                         fill="#64748b", width=1)
        for time_val in timeline_positions:
            x_pos = padding + time_val * scale
            self.timeline_canvas.create_line(x_pos, 0, x_pos, 8,
                                             fill="#64748b", width=1)
            self.timeline_canvas.create_text(x_pos, 15, text=str(time_val),
                                             fill="#64748b", font=("Segoe UI", 9),
                                             anchor="n")

    def is_dark_color(self, color):
        color = color.lstrip('#')
        rgb = tuple(int(color[i:i+2], 16) for i in (0, 2, 4))
        luminance = (0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2]) / 255
        return luminance < 0.5

    def clear_all(self):
        self.gantt_canvas.delete("all")
        self.timeline_canvas.delete("all")
        self.gantt = []
        self.step_index = 0
        self.gantt_canvas.config(width=800)
        self.timeline_canvas.config(width=800)
        self.total_wait_label_comp.config(text="Total Wait: 0")
        self.total_turnaround_label_comp.config(text="Total Turnaround: 0")
        self.avg_wait_label_comp.config(text="Avg Wait Time: 0.00")
        self.avg_turnaround_label_comp.config(text="Avg Turnaround: 0.00")
        for entry in self.process_entries:
            entry["row"].destroy()
        self.process_entries = []
        self.num_processes.set(5)
        for i in range(5):
            self.add_process()
        self.update_scrollregion()
        self.show_notification(" All data cleared")


def main():
    root = tk.Tk()
    app = ModernRRApp(root)
    # Center window
    root.update_idletasks()
    width = 1400
    height = 850
    x = (root.winfo_screenwidth() // 2) - (width // 2)
    y = (root.winfo_screenheight() // 2) - (height // 2)
    root.geometry(f"{width}x{height}+{x}+{y}")
    root.mainloop()

if __name__ == "__main__":
    main()