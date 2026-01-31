import cv2
from ultralytics import YOLO
import tkinter as tk
from tkinter import filedialog
from PIL import Image, ImageTk

# Load YOLOv8 model
model = YOLO("yolov8n.pt")

class PeopleCounterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("People Counter")
        self.root.geometry("800x600")

        # Upload button
        self.upload_btn = tk.Button(root, text="Upload Video", command=self.upload_video, font=("Arial", 14))
        self.upload_btn.pack(pady=10)

        # Label to show video
        self.video_label = tk.Label(root)
        self.video_label.pack()

        # Label to show count
        self.count_label = tk.Label(root, text="People Count: 0", font=("Arial", 16))
        self.count_label.pack(pady=10)

        self.cap = None

    def upload_video(self):
        video_path = filedialog.askopenfilename(title="Select Video",
                                                filetypes=[("MP4 files", "*.mp4"),
                                                           ("All files", "*.*")])
        if video_path:
            self.cap = cv2.VideoCapture(video_path)
            self.max_count = 0
            self.update_frame()

    def update_frame(self):
        if self.cap is None:
            return

        ret, frame = self.cap.read()
        if not ret:
            self.cap.release()
            self.cap = None
            return

        # Run YOLO detection
        results = model(frame, conf=0.5, verbose=False)
        person_count = 0

        for r in results[0].boxes:
            if int(r.cls) == 0:
                person_count += 1
                x1, y1, x2, y2 = r.xyxy[0]
                cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 0), 2)

        self.max_count = max(self.max_count, person_count)
        self.count_label.config(text=f"People Count: {self.max_count}")

        # Convert frame to ImageTk
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        img = Image.fromarray(frame_rgb)
        imgtk = ImageTk.PhotoImage(image=img)
        self.video_label.imgtk = imgtk
        self.video_label.config(image=imgtk)

        # Repeat after 30 ms
        self.root.after(30, self.update_frame)

# Run the app
root = tk.Tk()
app = PeopleCounterApp(root)
root.mainloop()
