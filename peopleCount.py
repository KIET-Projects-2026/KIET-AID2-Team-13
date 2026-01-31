import cv2
from ultralytics import YOLO

# Load a pre-trained YOLOv8 model
model = YOLO("yolov8n.pt")   # small & fast; use yolov8s.pt for higher accuracy

video_path = r"C:\Users\prasa\Downloads\1338598-hd_1920_1080_30fps.mp4"  # full path to your video
cap = cv2.VideoCapture(video_path)

while True:
    ret, frame = cap.read()
    if not ret:
        break

    # Run detection on the current frame
    results = model(frame, conf=0.5, verbose=False)

    # Count only detections with class 0 (person in COCO dataset)
    person_count = 0
    for r in results[0].boxes:
        if int(r.cls) == 0:
            person_count += 1
            x1, y1, x2, y2 = r.xyxy[0]
            cv2.rectangle(frame, (int(x1), int(y1)),
                          (int(x2), int(y2)), (0, 255, 0), 2)

    # Draw the total count on the frame
    cv2.putText(frame, f"People: {person_count}",
                (20, 40), cv2.FONT_HERSHEY_SIMPLEX,
                1, (0, 0, 255), 2)

    # Show frame on Windows
    cv2.imshow("People Count", frame)

    # Press 'q' to quit
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
