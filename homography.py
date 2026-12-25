import cv2
import numpy as np
from ultralytics import YOLO

model = YOLO("yolo11n.pt")
cap = cv2.VideoCapture(0)  # or an RTSP URL / video file
print(cap.get(cv2.CAP_PROP_FRAME_WIDTH), cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

# 4 ground points in the image (pixels): click them once and hardcode
src = np.float32([[180, 237], [450, 237], [623, 352], [40, 373]])
# Where those points go in the top-down view (pixels, or metres * scale)
Pixels_Per_cm = 10
W, Hh = int(18.415 * Pixels_Per_cm), int(30.48 * Pixels_Per_cm)
dst = np.float32([[0, 0], [W, 0], [W, Hh], [0, Hh]])
H = cv2.getPerspectiveTransform(src, dst)   # use cv2.findHomography for >4 points

while True:
    ok, frame = cap.read()
    if not ok:
        break

    res = model(frame, verbose=False)[0]
    top = np.zeros((Hh, W, 3), np.uint8)    # bird's-eye canvas

    for box, cls in zip(res.boxes.xyxy.cpu().numpy(), res.boxes.cls.cpu().numpy()):
        x1, y1, x2, y2 = box
        foot = np.float32([[[(x1 + x2) / 2, y2]]])          # bottom-center
        gx, gy = cv2.perspectiveTransform(foot, H)[0, 0]     # ground-plane coords
        cv2.circle(top, (int(gx), int(gy)), 6, (0, 255, 0), -1)
        cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 0), 2)

    cv2.polylines(frame, [src.astype(int)], True, (0, 0, 255), 2)
    cv2.imshow("camera", frame)
    cv2.imshow("top-down", top)
    if cv2.waitKey(1) == 27:
        break