import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import threading
import time
import cv2

from utils import detect_people, get_crowd_level
from webcam_processor import webcam_frame_generator
from navbar import Navbar


class VisualizationPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg="#f5f6fa")
        self.controller = controller

        # ---- Navbar ----
        self.navbar = Navbar(self, controller, active="Visualization")

        # ---- Header ----
        header = tk.Frame(self, bg="#2c3e50", height=60)
        header.pack(fill="x")
        tk.Label(
            header,
            text="Live Video Visualization",
            font=("Segoe UI", 20, "bold"),
            fg="white",
            bg="#2c3e50"
        ).pack(pady=10)

        # ---- Video Frame ----
        self.video_frame = tk.Frame(self, bg="#000", height=540)
        self.video_frame.pack(fill="x", pady=20)
        self.video_frame.pack_propagate(False)

        self.video_label = tk.Label(self.video_frame, bg="#000")
        self.video_label.pack(expand=True, fill="both")

        # ---- Controls ----
        control_frame = tk.Frame(self, bg="#f5f6fa")
        control_frame.pack(side="bottom", fill="x", pady=10)

        self.upload_btn = tk.Button(
            control_frame,
            text="Upload Video",
            font=("Segoe UI", 14, "bold"),
            bg="#3498db",
            fg="white",
            padx=20,
            pady=8,
            relief="flat",
            cursor="hand2",
            command=self.upload_video
        )
        self.upload_btn.pack(side="left", padx=20)

        self.webcam_btn = tk.Button(
            control_frame,
            text="Live Webcam",
            font=("Segoe UI", 14, "bold"),
            bg="#27ae60",
            fg="white",
            padx=20,
            pady=8,
            relief="flat",
            cursor="hand2",
            command=self.start_webcam
        )
        self.webcam_btn.pack(side="left", padx=10)

        self.stop_btn = tk.Button(
            control_frame,
            text="Stop",
            font=("Segoe UI", 14, "bold"),
            bg="#e74c3c",
            fg="white",
            padx=20,
            pady=8,
            relief="flat",
            cursor="hand2",
            command=self.stop_stream
        )
        self.stop_btn.pack(side="left", padx=10)

        # ---- Runtime ----
        self.running = False
        self.thread = None
        self.cap = None

    # ================= VIDEO FILE =================
    def upload_video(self):
        if self.running:
            messagebox.showinfo("Info", "Stop current stream first")
            return

        path = filedialog.askopenfilename(
            filetypes=[("Video Files", "*.mp4 *.avi *.mov")]
        )
        if not path:
            return

        self.cap = cv2.VideoCapture(path)
        self.running = True
        self.thread = threading.Thread(target=self.process_video, daemon=True)
        self.thread.start()

    def process_video(self):
        fps = self.cap.get(cv2.CAP_PROP_FPS) or 25
        delay = 1 / fps

        while self.running:
            ret, frame = self.cap.read()
            if not ret:
                break

            count, annotated = detect_people(frame)
            self._update_analytics(count)
            self._render_frame(annotated)

            time.sleep(delay * 0.8)

        self.cap.release()
        self.running = False

    # ================= WEBCAM =================
    def start_webcam(self):
        if self.running:
            messagebox.showinfo("Info", "Stop current stream first")
            return

        self.running = True
        self.thread = threading.Thread(target=self.process_webcam, daemon=True)
        self.thread.start()

    def process_webcam(self):
        try:
            for frame, count in webcam_frame_generator():
                if not self.running:
                    break

                self._update_analytics(count)
                self._render_frame(frame)

        except Exception as e:
            messagebox.showerror("Webcam Error", str(e))

        self.running = False

    # ================= COMMON =================
    def stop_stream(self):
        self.running = False
        self.video_label.config(image="")

    def _render_frame(self, frame):
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        img = Image.fromarray(rgb)

        w = self.video_frame.winfo_width()
        h = self.video_frame.winfo_height()
        img = img.resize((w, h), Image.LANCZOS)

        imgtk = ImageTk.PhotoImage(img)
        self.video_label.after(0, self._update_image, imgtk)

    def _update_image(self, imgtk):
        self.video_label.imgtk = imgtk
        self.video_label.config(image=imgtk)

    def _update_analytics(self, count):
        score = get_crowd_level(count)
        try:
            self.controller.people_counts.append(count)
            self.controller.crowd_levels.append(score)
        except:
            pass
