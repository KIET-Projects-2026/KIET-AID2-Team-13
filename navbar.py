import tkinter as tk
from PIL import Image, ImageTk
import os

class Navbar(tk.Frame):
    def __init__(self, parent, controller, active="Home"):
        super().__init__(parent, bg="#1b1f3b", height=60)
        self.controller = controller
        self.active_link = active

        # ---------------- COLORS ----------------
        self.bg_color = "#1b1f3b"
        self.text_color = "white"
        self.active_color = "#6c63ff"

        self.pack(fill="x")
        self.pack_propagate(False)

        self.nav_links = {}

        # Alert count
        self.alert_count = 0

        # ================= LEFT LOGO =================
        logo_frame = tk.Frame(self, bg=self.bg_color)
        logo_frame.pack(side="left", padx=(15, 30))

        base_dir = os.path.dirname(__file__)
        icon_path = os.path.join(base_dir, "assets", "V.jpeg")

        img = Image.open(icon_path).resize((80, 40), Image.LANCZOS)
        self.logo_img = ImageTk.PhotoImage(img)

        logo = tk.Label(
            logo_frame,
            image=self.logo_img,
            bg=self.bg_color,
            cursor="hand2"
        )
        logo.pack(side="left")

        text = tk.Label(
            logo_frame,
            text="Crowd Vision",
            font=("Segoe UI", 20, "bold"),
            fg="white",
            bg=self.bg_color,
            cursor="hand2"
        )
        text.pack(side="left", padx=(10, 0))

        logo.bind("<Button-1>", lambda e: controller.show_page("HomePage"))
        text.bind("<Button-1>", lambda e: controller.show_page("HomePage"))

        # ================= RIGHT LINKS =================
        links_frame = tk.Frame(self, bg=self.bg_color)
        links_frame.pack(side="right", padx=40)

        self.page_map = {
            "Home": "HomePage",
            "Visualization": "VisualizationPage",
            "Analytics": "AnalyticsPage",
            "Feedback": "FeedbackPage"
        }

        for text in self.page_map:
            self._create_link(links_frame, text)

        # ---------- ALERT ICON WITH BADGE ----------
        alert_container = tk.Frame(links_frame, bg=self.bg_color)
        alert_container.pack(side="left", padx=(20, 0))

        self.alert_icon = tk.Label(
            alert_container,
            text="⚠️",
            font=("Segoe UI", 18),
            bg=self.bg_color,
            fg="#facc15",
            cursor="hand2"
        )
        self.alert_icon.pack()

        # Alert count badge (red number only, no background fill)
        self.alert_badge = tk.Label(
            alert_container,
            text="0",
            font=("Segoe UI", 9, "bold"),
            fg="red",
            bg=self.bg_color,  # match navbar background
            width=2
        )

        # Position badge (top-right of icon)
        self.alert_badge.place(relx=0.65, rely=0.05)
        self.alert_badge.place_forget()  # hidden initially

        self.update_active()

    # ================= CREATE NAV LINK =================
    def _create_link(self, parent, text):
        container = tk.Frame(parent, bg=self.bg_color)
        container.pack(side="left", padx=18)

        lbl = tk.Label(
            container,
            text=text,
            font=("Segoe UI", 13, "bold"),
            fg=self.text_color,
            bg=self.bg_color,
            cursor="hand2"
        )
        lbl.pack()

        underline = tk.Frame(container, bg=self.active_color, height=2, width=0)
        underline.pack(pady=(4, 0))

        lbl.bind("<Button-1>", lambda e, t=text: self.navigate(t))
        lbl.bind("<Enter>", lambda e: underline.config(width=lbl.winfo_width()))
        lbl.bind("<Leave>", lambda e: self.update_active())

        self.nav_links[text] = (lbl, underline)

    # ================= NAVIGATION =================
    def navigate(self, text):
        page = self.page_map[text]
        self.controller.show_page(page)

    # ================= ACTIVE STATE =================
    def update_active(self):
        for lbl, underline in self.nav_links.values():
            lbl.config(fg=self.text_color)
            underline.config(width=0)

        if self.active_link in self.nav_links:
            lbl, underline = self.nav_links[self.active_link]
            lbl.config(fg=self.active_color)
            underline.config(width=lbl.winfo_width())

    # ================= ALERT COUNT METHODS =================
    def increment_alert(self):
        self.alert_count += 1
        self._update_badge()

    def reset_alerts(self):
        self.alert_count = 0
        self._update_badge()

    def _update_badge(self):
        if self.alert_count > 0:
            self.alert_badge.config(text=str(self.alert_count))
            self.alert_badge.place(relx=0.65, rely=0.05)
        else:
            self.alert_badge.place_forget()
