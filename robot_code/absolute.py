import cv2
import numpy as np
import math
from ultralytics import YOLO

model = YOLO("best1.pt")
cap = cv2.VideoCapture(0)  # or an RTSP URL / video file

# 4 ground points in the image (pixels): click them once and hardcode
src = np.float32([[150, 200], [400, 185], [630, 400], [55,470]])
Pixels_Per_cm = 10
rectangle_width = 26   # cm
rectange_height = 28.5     # cm

# Where the ground rectangle sits relative to the robot's centre (cm)
relativeX = 3.5    # sideways shift of the rectangle's centre (+ = to the robot's right)
relativeY = 26   # distance from the robot's centre to the near edge of the rectangle

# Robot pose in world coordinates. Units: cm and degrees.
# Angle 0 = facing world +Y (up on the map); positive angles turn clockwise (right).
robotX = 0.0
robotY = 0.0
robotAngle = 0.0

MATCH_DIST = 6    # cm: a detection this close to a tracked object counts as the same object
MAX_MISSES = 15   # frames an object can be in view but unseen before it's removed
MAP_SIZE = 600    # top-down window size (px)
MAP_SCALE = 4     # px per cm on the top-down map
MOVE_STEP = 2     # cm per key press
TURN_STEP = 5     # degrees per key press


class Object:
    def __init__(self, x, y, cls):
        self.x = x          # world position (cm)
        self.y = y
        self.cls = cls
        self.detections = 1
        self.misses = 0
        self.picked_up = False

    def fixPos(self, newX, newY):
        self.x = (newX + 5 * self.x) / 6
        self.y = (newY + 5 * self.y) / 6


 # use cv2.findHomography for >4 points


def get_categories():
    return model.names;

def robot_to_world(right, fwd):
    """Point relative to the robot (cm to the right, cm forward) -> world coordinates."""
    a = math.radians(robotAngle)
    x = robotX + right * math.cos(a) + fwd * math.sin(a)
    y = robotY - right * math.sin(a) + fwd * math.cos(a)
    return x, y


def in_camera_view(x, y, margin=2):
    """True if the world point (x, y) is inside the camera's ground rectangle right now."""
    a = math.radians(robotAngle)
    dx, dy = x - robotX, y - robotY
    right = dx * math.cos(a) - dy * math.sin(a)
    fwd = dx * math.sin(a) + dy * math.cos(a)
    return (abs(right - relativeX) < rectangle_width / 2 - margin and
            relativeY + margin < fwd < relativeY + rectange_height - margin)


def to_screen(x, y):
    """World coordinates -> pixel on the map, with the robot in the centre."""
    return (int(MAP_SIZE / 2 + (x - robotX) * MAP_SCALE),
            int(MAP_SIZE / 2 - (y - robotY) * MAP_SCALE))


def manual_control(key):
    """W/S = forward/back, A/D = turn left/right, R = reset pose."""
    global robotX, robotY, robotAngle
    a = math.radians(robotAngle)
    if key == ord('w'):
        robotX += MOVE_STEP * math.sin(a)
        robotY += MOVE_STEP * math.cos(a)
    elif key == ord('s'):
        robotX -= MOVE_STEP * math.sin(a)
        robotY -= MOVE_STEP * math.cos(a)
    elif key == ord('a'):
        robotAngle -= TURN_STEP
    elif key == ord('d'):
        robotAngle += TURN_STEP
    elif key == ord('r'):
        robotX, robotY, robotAngle = 0.0, 0.0, 0.0


def read150Frames():
    objects = []

    W, Hh = int(rectangle_width * Pixels_Per_cm), int(rectange_height * Pixels_Per_cm)
    dst = np.float32([[0, 0], [W, 0], [W, Hh], [0, Hh]])
    H = cv2.getPerspectiveTransform(src, dst) 

    for i in range(150):
        ok, frame = cap.read()
        if not ok:
            return None

        res = model(frame, verbose=False)[0]
        top = np.zeros((MAP_SIZE, MAP_SIZE, 3), np.uint8)    # bird's-eye map
        seen = set()                                          # objects matched this frame

        for box, cls in zip(res.boxes.xyxy.cpu().numpy(), res.boxes.cls.cpu().numpy()):
            x1, y1, x2, y2 = box
            foot = np.float32([[[(x1 + x2) / 2, y2]]])          # bottom-center
            gx, gy = cv2.perspectiveTransform(foot, H)[0, 0]     # ground-plane pixels

            # ground-plane pixels -> cm relative to the robot -> world cm
            right = gx / Pixels_Per_cm - rectangle_width / 2 + relativeX
            fwd = relativeY + rectange_height - gy / Pixels_Per_cm
            actX, actY = robot_to_world(right, fwd)

            best, best_d = None, MATCH_DIST
            for o in objects:
                # if o.cls == cls:
                d = math.hypot(o.x - actX, o.y - actY)
                if d < best_d:
                    best, best_d = o, d

            if best:
                best.detections += 1
                best.fixPos(actX, actY)
                seen.add(best)
            else:
                new = Object(actX, actY, int(cls))
                objects.append(new)
                seen.add(new)

            cv2.circle(top, to_screen(actX, actY), 3, (0, 255, 0), -1)   # raw detection
            cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 0), 2)

        # Remove objects the camera should be seeing but isn't (and unconfirmed noise)
        for o in objects.copy():
            if o in seen:
                o.misses = 0
            elif in_camera_view(o.x, o.y) or o.detections < 100:
                o.misses += 1
                if o.misses > MAX_MISSES:
                    objects.remove(o)

        # Draw tracked objects + list
        for i, o in enumerate(objects):
            cv2.putText(top, f"{model.names[o.cls]}: ({o.x:.1f}, {o.y:.1f}) cm", (10, 20 + 15 * i),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1, cv2.LINE_AA)
            if o.detections >= 100:
                cv2.circle(top, to_screen(o.x, o.y), 6, (255, 0, 0), -1)
                cv2.putText(top, f"{model.names[o.cls]}", to_screen(o.x, o.y),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1, cv2.LINE_AA)
            elif o.detections >= 10:
                cv2.circle(top, to_screen(o.x, o.y), 6, (155, 100, 0), -1)


        # Draw the camera's ground rectangle on the map
        hw = rectangle_width / 2
        corners = [(relativeX - hw, relativeY + rectange_height), (relativeX + hw, relativeY + rectange_height),
                (relativeX + hw, relativeY), (relativeX - hw, relativeY)]
        pts = np.array([to_screen(*robot_to_world(r, f)) for r, f in corners], np.int32)
        cv2.polylines(top, [pts], True, (0, 255, 255), 1)

        # Draw the robot in the centre of the map, with a line showing its heading
        c = (MAP_SIZE // 2, MAP_SIZE // 2)
        a = math.radians(robotAngle)
        tip = (int(c[0] + 25 * math.sin(a)), int(c[1] - 25 * math.cos(a)))
        cv2.circle(top, c, 8, (0, 0, 255), -1)
        cv2.line(top, c, tip, (0, 0, 255), 2)
        cv2.putText(top, f"robot: ({robotX:.1f}, {robotY:.1f}) {robotAngle:.0f} deg", (10, MAP_SIZE - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 1, cv2.LINE_AA)

        cv2.polylines(frame, [src.astype(int)], True, (0, 0, 255), 2)
        cv2.imshow("camera", frame)
        cv2.imshow("top-down", top)

        key = cv2.waitKey(1) & 0xFF
        if key == 27:
            break
        manual_control(key)

    cap.release()
    cv2.destroyAllWindows()
    returned_objects = []
    for o in objects:
        if o.detections >= 70:
            returned_objects.append(o)
    return returned_objects
