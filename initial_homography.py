import cv2
import numpy as np
import math
from ultralytics import YOLO
# import shortened_absolute
import absolute

objects = absolute.read150Frames()
model = YOLO("best_ours.pt")

if objects:
    for o in objects:
        print(model.names[o.cls])
else:
    print(objects)



# model = YOLO("yolo11n.pt")
# cap = cv2.VideoCapture(0)  # or an RTSP URL / video file

# 4 ground points in the image (pixels): click them once and hardcode
# src = np.float32([[550, 600], [1370, 600], [1820, 1080], [100, 1080]])
# # Where those points go in the top-down view (pixels, or metres * scale)
# Pixels_Per_cm = 10
# rectangle_width = 26.5
# rectange_height = 27
# robotX = 0
# robotY = 0
# robotAngle = 0
# relativeX = 3
# relativeY = 15



# class Object:
#     def __init__(self, relX, relY, cameraAngle, cls):
#         self.x = relX
#         self.y = relY
#         self.cls = cls
#         self.detections = 1.
#         self.without = 0
#     def fixPos(self, newX, newY):
#         self.x = (newX+5*self.x)/6
#         self.y = (newY+5*self.y)/6

# objects = []

# W, Hh = int(rectangle_width * Pixels_Per_cm), int(rectange_height * Pixels_Per_cm)
# dst = np.float32([[0, 0], [W, 0], [W, Hh], [0, Hh]])
# H = cv2.getPerspectiveTransform(src, dst)   # use cv2.findHomography for >4 points

# while True:
#     ok, frame = cap.read()
#     if not ok:
#         break

#     res = model(frame, verbose=False)[0]
#     top = np.zeros((Hh+100, W, 3), np.uint8)    # bird's-eye canvas

#     for box, cls in zip(res.boxes.xyxy.cpu().numpy(), res.boxes.cls.cpu().numpy()):
#         x1, y1, x2, y2 = box
#         foot = np.float32([[[(x1 + x2) / 2, y2]]])          # bottom-center
#         gx, gy = cv2.perspectiveTransform(foot, H)[0, 0]     # ground-plane coords
#         relX = gx - relativeX
#         relY = gy + relativeY
#         actX = relX
#         actY = relY
#         # actX = robotX + relX*math.cos(robotAngle) + relY*math.sin(robotAngle)
#         # actY = robotY -relX*math.sin(robotAngle) + relY*math.cos(robotAngle)
#         best, best_d = None, 60
#         print("new check iteration")
#         for o in objects:
#             #if o.cls == cls:
#             d = np.sqrt((o.x - actX)**2 + (o.y - actY) ** 2)
#             print(d, o.x, o.y, actX, actY)
#             if d < best_d:
#                 best, best_d = o, d
#                 # best.tempx, best.tempy = actX, actY

#         if best:
#             print("best found!")
#             best.detections += 1.
#             best.fixPos(actX,actY)
#             best.without = 0
#         else:
#             objects.append(Object(actX,actY,robotAngle,cls))

#         cv2.circle(top, (int(gx), int(gy)), 6, (0, 255, 0), -1)
#         cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 0), 2)
#     coun = 0
#     o = objects.copy()
#     for i in o:
        
#         i.without +=1
#         if i.without > 20 and i.detections < 3:
#             objects.remove(i)
#             print("cleaning", )
#             continue
#         cv2.putText(top, f"{i.x}, {i.y}, {i.cls}", (20, 20+15*coun), cv2.FONT_HERSHEY_SIMPLEX, 0.2, (0, 255, 0), 2, cv2.LINE_AA)
#         if i.detections > 3.:
#             cv2.circle(top,(int(i.x),int(i.y)),5, (255,0,0),-1)
#         coun +=1
                
#     cv2.polylines(frame, [src.astype(int)], True, (0, 0, 255), 2)
#     cv2.imshow("camera", frame)
#     cv2.imshow("top-down", top)
#     if cv2.waitKey(1) == 27:
#         break