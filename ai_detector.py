from ultralytics import YOLO
import cv2

# Load YOLO model
model = YOLO("yolov8n.pt")

def detect_product():

    cap = cv2.VideoCapture(0)

    product_id = None
    detected_count = 0

    while True:

        ret, frame = cap.read()
        if not ret:
            break

        results = model(frame)

        for r in results:
            boxes = r.boxes

            for box in boxes:

                cls = int(box.cls[0])
                label = model.names[cls]
                confidence = float(box.conf[0])

                if confidence < 0.5:
                    continue

                x1, y1, x2, y2 = map(int, box.xyxy[0])

                # Draw bounding box
                cv2.rectangle(frame, (x1, y1), (x2, y2), (0,255,0), 2)

                text = f"{label} {confidence:.2f}"
                cv2.putText(frame, text, (x1, y1-10),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.6, (0,255,0), 2)

                # Product mapping
                if label == "tie":
                    product_id = 1

                elif label == "handbag":
                    product_id = 2

                elif label == "shoe":
                    product_id = 3

                elif label == "cell phone":
                    product_id = 4

                if product_id is not None:
                    detected_count += 1

        # Display instruction
        cv2.putText(frame,
                    "AI SmartMall Scanner - Press Q to Exit",
                    (20,40),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (255,255,255),
                    2)

        cv2.imshow("AI SmartMall Scanner", frame)

        # Stable detection check
        if detected_count >= 10:
            break

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()

    return product_id