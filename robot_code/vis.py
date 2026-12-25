import math, threading, time
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from odometry import Odometry

from driver import Driver
from odometry import Odometry
from pid import PID
from arm import Arm

import time
import sys, termios, tty

d = Driver()
o = Odometry()
arm = Arm()

def drive(data, speed=60):
    if data == "forward":
        d.drive(speed)
    if data == "backward":
        d.drive(-speed)
    if data == "left":
        d.drive(speed, motor="A") 
        d.drive(-speed, motor="B")
    if data == "right":
        d.drive(-speed, motor="A")
        d.drive(speed, motor="B")
    if data == "stop":
        d.stop()

xs, ys = [0.0], [0.0]

def odometry_loop():
    controls = {"w": "forward", "s": "backward", "a": "left", "d": "right", "e": "stop"}

    import select

    fd = sys.stdin.fileno()
    old = termios.tcgetattr(fd)
    tty.setcbreak(fd)                    # single keys, no Enter; Ctrl+C still works
    try:
        while True:
            o.update(True)
            arm.set_base(0.6)
            arm.set_arm(0.7)
            arm.set_wrist(0.7)
            x, y, th = o.get_x(), o.get_y(), o.get_heading()
            xs.append(x); ys.append(y)

            if select.select([sys.stdin], [], [], 0)[0]:     # a key is waiting?
                k = sys.stdin.read(1).lower()
                if k == "q":
                    break
                if k in controls:
                    drive(controls[k], 45)
    finally:
        drive("stop")
        termios.tcsetattr(fd, termios.TCSADRAIN, old)

threading.Thread(target=odometry_loop, daemon=True).start()

fig, ax = plt.subplots(figsize=(6, 6))
path, = ax.plot([], [], "b-", lw=1.5)
robot, = ax.plot([], [], "ro", ms=8)
heading, = ax.plot([], [], "r-", lw=2)
ax.set_aspect("equal"); ax.grid(alpha=0.3)
ax.set_xlabel("x forward (cm)"); ax.set_ylabel("y left (cm)")

def draw(_):
    x, y = xs[-1], ys[-1]
    path.set_data(xs, ys)
    robot.set_data([x], [y])
    th = o.theta
    heading.set_data([x, x + 8 * math.cos(th)], [y, y + 8 * math.sin(th)])   # 8 cm arrow
    r = max(30, max(map(abs, xs + ys)) + 10)                                 # auto-zoom
    ax.set_xlim(-r, r); ax.set_ylim(-r, r)
    ax.set_title(f"x={x:.1f} cm  y={y:.1f} cm  heading={math.degrees(th):.0f} deg")
    return path, robot, heading

anim = FuncAnimation(fig, draw, interval=50, cache_frame_data=False)
plt.show()