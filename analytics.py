import tkinter as tk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from navbar import Navbar


class AnalyticsPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg="#f4f6f9")
        self.controller = controller

        # ---------------- STATE ----------------
        self.graph_update_id = None
        self.last_alert = None
        self.graph_data = []

        self.active_video_id = controller.video_id  # 🔥 TRACK CURRENT VIDEO SESSION

        # ---------------- Navbar ----------------
        self.navbar = Navbar(self, controller, active="Analytics")

        # ---------------- Header ----------------
        tk.Label(
            self,
            text="People Analytics Dashboard",
            font=("Segoe UI", 24, "bold"),
            bg="#f4f6f9"
        ).pack(pady=15)

        # ---------------- Stats Card ----------------
        stats_card = tk.Frame(self, bg="white", padx=30, pady=20)
        stats_card.pack(pady=10)

        tk.Label(stats_card, text="People Count",
                 font=("Segoe UI", 14), bg="white").grid(row=0, column=0, padx=20)

        self.people_count_label = tk.Label(
            stats_card, text="0",
            font=("Segoe UI", 20, "bold"),
            fg="#007bff", bg="white"
        )
        self.people_count_label.grid(row=1, column=0, padx=20)

        tk.Label(stats_card, text="Crowd Level",
                 font=("Segoe UI", 14), bg="white").grid(row=0, column=1, padx=20)

        self.crowd_level_label = tk.Label(
            stats_card, text="N/A",
            font=("Segoe UI", 20, "bold"),
            bg="white"
        )
        self.crowd_level_label.grid(row=1, column=1, padx=20)

        # ---------------- Graph ----------------
        graph_frame = tk.Frame(self, bg="#f4f6f9")
        graph_frame.pack(expand=True, fill="both", padx=30, pady=20)

        self.fig = Figure(figsize=(10, 4), dpi=100)
        self.ax = self.fig.add_subplot(111)

        self.canvas = FigureCanvasTkAgg(self.fig, master=graph_frame)
        self.canvas.get_tk_widget().pack(expand=True, fill="both")

    # ---------------- PAGE LIFE CYCLE ----------------
    def start_live_updates(self):
        if not self.graph_update_id:
            self.update_graph()

    def stop_live_updates(self):
        if self.graph_update_id:
            self.after_cancel(self.graph_update_id)
            self.graph_update_id = None

    # ---------------- ALERT POPUP ----------------
    def show_alert_popup(self, title, message, bg, fg):
        popup = tk.Toplevel(self)
        popup.overrideredirect(True)
        popup.configure(bg=bg)
        popup.attributes("-topmost", True)

        width, height = 380, 140
        x = popup.winfo_screenwidth() - width - 20
        y = 90
        popup.geometry(f"{width}x{height}+{x}+{y}")

        tk.Label(popup, text=title,
                 font=("Segoe UI", 14, "bold"),
                 bg=bg, fg=fg).pack(pady=(15, 5))

        tk.Label(popup, text=message,
                 font=("Segoe UI", 11),
                 bg=bg, fg=fg,
                 wraplength=330,
                 justify="center").pack()

        popup.after(3000, popup.destroy)

    # ---------------- GRAPH + UI + ALERT ----------------
    def update_graph(self):

        # 🔥 DETECT NEW VIDEO SESSION
        if self.controller.video_id != self.active_video_id:
            self.active_video_id = self.controller.video_id
            self.graph_data.clear()
            self.last_alert = None
            self.navbar.reset_alerts()

            self.ax.clear()
            self.canvas.draw()

            self.people_count_label.config(text="0")
            self.crowd_level_label.config(text="N/A")

        people = self.controller.people_counts

        # 🔴 VIDEO STOPPED
        if not people:
            self.graph_update_id = self.after(1000, self.update_graph)
            return

        latest = people[-1]
        self.graph_data.append(latest)

        # -------- Update UI --------
        self.people_count_label.config(text=str(latest))

        if latest <= 30:
            level, color = "Low", "green"
            popup = ("SAFE",
                     "🟢 Crowd level is LOW.\nEnvironment is safe.",
                     "#d4edda", "#155724")
        elif latest <= 60:
            level, color = "Medium", "#f39c12"
            popup = ("CAUTION",
                     "🟡 Crowd level is MODERATE.\nStay alert.",
                     "#fff3cd", "#856404")
        else:
            level, color = "High", "red"
            popup = ("DANGER",
                     "🔴 Crowd level is HIGH!\nImmediate attention required.",
                     "#f8d7da", "#721c24")

        self.crowd_level_label.config(text=level, fg=color)

        # -------- Popup + Alert Count --------
        if self.last_alert != level:
            self.show_alert_popup(*popup)
            self.last_alert = level
            self.navbar.increment_alert()

        # -------- Draw Graph --------
        self.ax.clear()
        x = list(range(1, len(self.graph_data) + 1))
        self.ax.plot(x, self.graph_data, marker="o", linewidth=2)
        self.ax.set_title("People Count (10-Second Interval)")
        self.ax.set_xlabel("Time Slot")
        self.ax.set_ylabel("People Count")
        self.ax.grid(True, linestyle="--", alpha=0.4)

        self.canvas.draw()

        self.graph_update_id = self.after(10000, self.update_graph)
