import cv2
from ultralytics import YOLO
from deep_sort_realtime.deepsort_tracker import DeepSort
import tkinter as tk
from tkinter import filedialog
from PIL import Image, ImageTk

# Load YOLOv8 model
model = YOLO("yolov8n.pt")
tracker = DeepSort(max_age=30)  # DeepSORT tracker

class PeopleTrackerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("People Tracker with IDs")
        self.root.geometry("900x650")

        # Upload button
        self.upload_btn = tk.Button(root, text="Upload Video", command=self.upload_video, font=("Arial", 14))
        self.upload_btn.pack(pady=10)

        # Video label
        self.video_label = tk.Label(root)
        self.video_label.pack()

        # Label to show count
        self.count_label = tk.Label(root, text="People Count: 0", font=("Arial", 16))
        self.count_label.pack(pady=10)

        self.cap = None
        self.max_count = 0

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

        # Prepare detections for DeepSORT
        detections = []

        if results[0].boxes is not None and len(results[0].boxes) > 0:
            for r in results[0].boxes:
        if int(r.cls) == 0:  # only 'person'
            # Convert tensor to python floats safely
            x1, y1, x2, y2 = r.xyxy[0].item(), r.xyxy[1].item(), r.xyxy[2].item(), r.xyxy[3].item()
            conf = float(r.conf)
            detections.append([x1, y1, x2, y2, conf])


        # Update DeepSORT tracker
        tracks = tracker.update_tracks(detections, frame=frame)
        person_count = 0

        # Draw boxes and IDs
        for track in tracks:
            if not track.is_confirmed():
                continue
            person_count += 1
            track_id = track.track_id
            x1, y1, x2, y2 = map(int, track.to_ltrb())
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv2.putText(frame, f"ID {track_id}", (x1, y1-10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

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
app = PeopleTrackerApp(root)
root.mainloop()
