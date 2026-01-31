import cv2
from ultralytics import YOLO
from deep_sort_realtime.deepsort_tracker import DeepSort

# ------------------ MODEL & TRACKER ------------------
model = YOLO("yolov8n.pt")
tracker = DeepSort(max_age=30)


def webcam_frame_generator():
    """
    Generator that yields:
    (annotated_frame, people_count)
    """
    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        raise RuntimeError("Webcam not detected")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        results = model(frame, stream=False)[0]
        detections = []

        for box in results.boxes:
            x1, y1, x2, y2 = box.xyxy[0]
            conf = float(box.conf[0])
            cls = int(box.cls[0])

            if cls == 0:  # PERSON
                detections.append(([x1, y1, x2 - x1, y2 - y1], conf, cls))

        tracks = tracker.update_tracks(detections, frame=frame)
        people_count = 0

        for track in tracks:
            if not track.is_confirmed():
                continue

            people_count += 1
            x1, y1, x2, y2 = map(int, track.to_ltrb())
            track_id = track.track_id

            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv2.putText(
                frame, f"ID {track_id}",
                (x1, y1 - 8),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6,
                (0, 255, 255), 2
            )

        yield frame, people_count

    cap.release()
