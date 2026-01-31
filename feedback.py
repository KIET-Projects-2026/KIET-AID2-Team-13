import tkinter as tk
from tkinter import ttk, messagebox
from navbar import Navbar
from pymongo import MongoClient
from datetime import datetime


# ---------------- MongoDB Connection ----------------
try:
    client = MongoClient("mongodb://localhost:27017/")
    db = client["crowd_vision"]
    feedback_collection = db["feedbacks"]
    print("[MongoDB] Connected successfully")
except Exception as e:
    print("[MongoDB] Connection failed:", e)


# ---------------- Gradient Background ----------------
class GradientFrame(tk.Canvas):
    def __init__(self, parent, color1, color2, **kwargs):
        super().__init__(parent, **kwargs)
        self.color1 = color1
        self.color2 = color2
        self.bind("<Configure>", self._draw_gradient)

    def _draw_gradient(self, event=None):
        self.delete("gradient")
        width = self.winfo_width()
        height = self.winfo_height()
        (r1, g1, b1) = self.winfo_rgb(self.color1)
        (r2, g2, b2) = self.winfo_rgb(self.color2)

        for i in range(height):
            nr = int(r1 + (r2 - r1) * i / height)
            ng = int(g1 + (g2 - g1) * i / height)
            nb = int(b1 + (b2 - b1) * i / height)
            color = f"#{nr>>8:02x}{ng>>8:02x}{nb>>8:02x}"
            self.create_line(0, i, width, i, fill=color, tags=("gradient",))
        self.lower("gradient")


# ---------------- Feedback Page ----------------
class FeedbackPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        # Navbar
        self.navbar = Navbar(self, controller, active="Feedback")

        # Gradient background
        self.gradient = GradientFrame(self, "#4c6ef5", "#845ef7")
        self.gradient.pack(fill="both", expand=True)

        # Card
        card = tk.Frame(self.gradient, bg="white")
        card.place(relx=0.5, rely=0.5, anchor="center", width=700, height=650)

        # Title
        tk.Label(card, text="Customer Feedback",
                 font=("Segoe UI", 24, "bold"),
                 bg="white").pack(pady=30)

        # Rating
        tk.Label(card, text="How was your overall experience?",
                 font=("Segoe UI", 14),
                 bg="white").pack()

        self.rating = 0
        self.star_buttons = []

        star_frame = tk.Frame(card, bg="white")
        star_frame.pack(pady=10)

        for i in range(5):
            star = tk.Label(star_frame, text="☆", font=("Segoe UI", 36),
                            fg="#888", bg="white", cursor="hand2")
            star.pack(side="left", padx=8)
            star.bind("<Button-1>", lambda e, i=i: self.set_rating(i + 1))
            self.star_buttons.append(star)

        # Feedback Text
        tk.Label(card, text="Write your feedback:",
                 font=("Segoe UI", 14),
                 bg="white").pack(pady=(20, 5))

        self.feedback_entry = tk.Text(card, width=70, height=6,
                                      font=("Segoe UI", 12))
        self.feedback_entry.pack()

        # Date
        tk.Label(card, text="When did the experience occur?",
                 font=("Segoe UI", 14),
                 bg="white").pack(pady=(20, 5))

        date_frame = tk.Frame(card, bg="white")
        date_frame.pack()

        self.month_var = tk.StringVar(value="Jan")
        self.year_var = tk.StringVar(value="2025")

        ttk.Combobox(
            date_frame, textvariable=self.month_var,
            values=["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
            width=12, state="readonly"
        ).pack(side="left", padx=10)

        ttk.Combobox(
            date_frame, textvariable=self.year_var,
            values=[str(y) for y in range(2015, 2035)],
            width=12, state="readonly"
        ).pack(side="left", padx=10)

        # Submit Button
        submit_btn = tk.Button(
            card, text="Submit Feedback",
            font=("Segoe UI", 14, "bold"),
            bg="#4c6ef5", fg="white",
            relief="flat", width=20,
            command=self.submit_feedback
        )
        submit_btn.pack(pady=30)

    # ---------------- Rating Logic ----------------
    def set_rating(self, r):
        self.rating = r
        for i in range(5):
            if i < r:
                self.star_buttons[i].config(text="★", fg="#ffd700")
            else:
                self.star_buttons[i].config(text="☆", fg="#888")

    # ---------------- Submit & Save to MongoDB ----------------
    def submit_feedback(self):
        feedback_text = self.feedback_entry.get("1.0", tk.END).strip()

        if self.rating == 0:
            messagebox.showwarning("Missing Rating", "Please select a rating.")
            return

        if not feedback_text:
            messagebox.showwarning("Missing Feedback", "Please enter feedback.")
            return

        data = {
            "rating": self.rating,
            "feedback": feedback_text,
            "month": self.month_var.get(),
            "year": self.year_var.get(),
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

        try:
            feedback_collection.insert_one(data)
            messagebox.showinfo("Success", "Thank you! Feedback saved successfully.")
            self.feedback_entry.delete("1.0", tk.END)
            self.set_rating(0)
        except Exception as e:
            messagebox.showerror("Error", "Failed to save feedback.")
            print("MongoDB Error:", e)
