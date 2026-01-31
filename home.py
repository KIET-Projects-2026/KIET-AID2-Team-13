import tkinter as tk
from PIL import Image, ImageTk
import requests
from io import BytesIO
import os
from navbar import Navbar  # Reusable navbar


class HomePage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg="white")
        self.controller = controller

        # ================= SCROLLABLE FRAME SETUP =================
        canvas = tk.Canvas(self, bg="white", highlightthickness=0)
        scrollbar = tk.Scrollbar(self, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        self.scrollable_frame = tk.Frame(canvas, bg="white")
        window = canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        def resize_frame(event):
            canvas.itemconfig(window, width=event.width)

        canvas.bind("<Configure>", resize_frame)

        # ================= MOUSE WHEEL SCROLL =================
        def _on_mousewheel(event):
            if event.delta < 0 or event.num == 5:
                canvas.yview_scroll(1, "unit")
            else:
                canvas.yview_scroll(-1, "unit")

        canvas.bind_all("<MouseWheel>", _on_mousewheel)
        canvas.bind_all("<Button-4>", _on_mousewheel)
        canvas.bind_all("<Button-5>", _on_mousewheel)

        # ================= NAVBAR =================
        self.navbar = Navbar(self.scrollable_frame, controller, active="Home")
        self.navbar.pack(fill="x")

        # ================= MAIN CONTENT =================
        main = tk.Frame(self.scrollable_frame, bg="white")
        main.pack(fill="x", pady=40, padx=20)

        main.grid_columnconfigure(0, weight=1)
        main.grid_columnconfigure(1, weight=1)

        # ---------- LEFT IMAGE ----------
        left = tk.Frame(main, bg="white")
        left.grid(row=0, column=0, sticky="nsew", padx=20, pady=10)

        img_url = (
            "https://media.licdn.com/dms/image/v2/D5612AQFyeQ8Rb3Fp-A/"
            "article-cover_image-shrink_720_1280/"
            "article-cover_image-shrink_720_1280/0/1718751289813"
            "?e=2147483647&v=beta&t=t8KYpczv2viZBunFQCyk45rFteXmnYLMCQb2mxrMA0w"
        )

        try:
            resp = requests.get(img_url, timeout=10)
            img = Image.open(BytesIO(resp.content)).resize((450, 350), Image.LANCZOS)
            self.photo = ImageTk.PhotoImage(img)
            tk.Label(left, image=self.photo, bg="white").pack(expand=True)
        except:
            tk.Label(left, text="(Image load failed)", fg="red", bg="white").pack()

        # ---------- RIGHT CONTENT ----------
        right = tk.Frame(main, bg="white")
        right.grid(row=0, column=1, sticky="nsew", padx=40, pady=10)

        tk.Label(right, text="Understand Your Crowd.",
                 font=("Segoe UI", 22), bg="white", fg="#666").pack(anchor="w")

        tk.Label(right, text="Visual Crowd Analysis.",
                 font=("Segoe UI", 32, "bold"), bg="white", fg="#222").pack(anchor="w")

        tk.Label(
            right,
            text=("Our AI-powered crowd analytics system gives you real-time insights into "
                  "people count, density, and movement flow. Stay in control of public safety, "
                  "event management, and smart surveillance with intelligent automated detection."),
            font=("Segoe UI", 13),
            bg="white",
            fg="#444",
            wraplength=480,
            justify="left"
        ).pack(anchor="w", pady=20)

        start_btn = tk.Button(
            right,
            text="GET STARTED",
            bg="#6c63ff",
            fg="white",
            font=("Segoe UI", 14, "bold"),
            padx=25,
            pady=12,
            relief="flat",
            cursor="hand2",
            command=lambda: controller.show_page("VisualizationPage")
        )
        start_btn.pack(anchor="w")

        # ================= FEATURES =================
        features = tk.Frame(self.scrollable_frame, bg="white")
        features.pack(fill="x", pady=30, padx=20)

        titles = ["Real-time Monitoring", "AI-Powered Analytics", "Custom Dashboards", "Secure & Reliable"]
        descs = [
            "Monitor crowds live with accurate people counting and density mapping.",
            "Advanced AI algorithms provide instant insights.",
            "Personalized dashboards for trends and reports.",
            "Secure data processing with high reliability."
        ]

        for i, (t, d) in enumerate(zip(titles, descs)):
            box = tk.Frame(features, bg="#f0f0f0", padx=20, pady=20)
            box.grid(row=0, column=i, padx=10, sticky="nsew")
            features.grid_columnconfigure(i, weight=1)
            tk.Label(box, text=t, font=("Segoe UI", 12, "bold"), bg="#f0f0f0").pack(pady=(0, 10))
            tk.Label(box, text=d, font=("Segoe UI", 10), bg="#f0f0f0",
                     wraplength=200, justify="center").pack()

        # ================= FOOTER =================
        footer = tk.Frame(self.scrollable_frame, bg="#111827")
        footer.pack(fill="x", pady=(20, 0))

        container = tk.Frame(footer, bg="#111827")
        container.pack(padx=60, pady=20, fill="x")

        container.grid_columnconfigure(0, weight=2)
        container.grid_columnconfigure(1, weight=1)
        container.grid_columnconfigure(2, weight=1)

        # ---------- BRAND + LOGO ----------
        brand = tk.Frame(container, bg="#111827")
        brand.grid(row=0, column=0, sticky="w")

        logo_path = os.path.join(os.path.dirname(__file__), "assets", "V.jpeg")
        logo_img = Image.open(logo_path).resize((60, 30), Image.LANCZOS)
        self.footer_logo = ImageTk.PhotoImage(logo_img)

        tk.Label(brand, image=self.footer_logo, bg="#111827").pack(anchor="w", pady=(0, 6))
        tk.Label(brand, text="Crowd Vision", font=("Segoe UI", 14, "bold"),
                 fg="white", bg="#111827").pack(anchor="w")

        tk.Label(
            brand,
            text="AI-powered crowd monitoring\nfor smarter, safer environments.",
            font=("Segoe UI", 9),
            fg="#e5e7eb",
            bg="#111827",
            justify="left"
        ).pack(anchor="w", pady=6)

        # ---------- QUICK LINKS ----------
        links = tk.Frame(container, bg="#111827")
        links.grid(row=0, column=1, sticky="n")
        tk.Label(links, text="Quick Links", font=("Segoe UI", 11, "bold"),
                 fg="white", bg="#111827").pack(anchor="w", pady=(0, 8))

        for txt in ["About", "Privacy Policy", "Support", "Contact"]:
            tk.Label(links, text=f"› {txt}", font=("Segoe UI", 9),
                     fg="white", bg="#111827").pack(anchor="w", pady=2)

        # ---------- SOCIAL ----------
        social = tk.Frame(container, bg="#111827")
        social.grid(row=0, column=2, sticky="n")
        tk.Label(social, text="Connect", font=("Segoe UI", 11, "bold"),
                 fg="white", bg="#111827").pack(anchor="w", pady=(0, 8))

        for icon in ["🐦 Twitter", "💼 LinkedIn", "📸 Instagram", "📘 Facebook"]:
            tk.Label(social, text=icon, font=("Segoe UI", 9),
                     fg="white", bg="#111827").pack(anchor="w", pady=2)

        tk.Label(
            footer,
            text="© 2025 Crowd Vision. All rights reserved.",
            font=("Segoe UI", 8),
            fg="#d1d5db",
            bg="#111827"
        ).pack(pady=(10, 10))
