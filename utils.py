# utils.py
import cv2
import numpy as np

# Try to load ultralytics YOLO model
MODEL = None
try:
    from ultralytics import YOLO
    MODEL = YOLO("yolov8n.pt")  # Use yolov8n, adjust path if needed
    print("[utils] YOLO model loaded.")
except Exception as e:
    MODEL = None
    print("[utils] YOLO model not loaded (fallback mode).", str(e))


def detect_people(frame, conf_thresh=0.25):
    """
    Detect all people in a frame.
    Returns: person_count (int), annotated_frame (numpy array)
    """
    annotated = frame.copy()
    person_count = 0

    if MODEL is None:
        return 0, annotated

    try:
        # YOLO inference: higher resolution + more detections
        results = MODEL(frame, imgsz=1024, conf=conf_thresh, iou=0.45, max_det=300, verbose=False)[0]

        if hasattr(results, "boxes") and results.boxes is not None:
            boxes = results.boxes
            for i in range(len(boxes)):
                cls = int(boxes.cls[i])
                conf = float(boxes.conf[i])
                if cls == 0 and conf >= conf_thresh:  # cls==0 → person
                    x1, y1, x2, y2 = map(int, boxes.xyxy[i])
                    cv2.rectangle(annotated, (x1, y1), (x2, y2), (255, 0, 0), 2)
                    cv2.putText(annotated, f"P:{conf:.2f}", (x1, y1 - 10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
                    person_count += 1

    except Exception as e:
        print("[utils] Detection error:", e)
        return 0, annotated

    return person_count, annotated


def get_crowd_level(person_count):
    """
    Convert person_count to numeric crowd score (0-100).
    """
    score = min(100, int(person_count * 10))
    return score
