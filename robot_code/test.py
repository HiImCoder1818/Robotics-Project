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

'''
turn = PID(kp=1.75, kd=1, kf=8, out_min=0, out_max=50)     # output = motor speed (%), capped at 50
target = 25

while True:
    arm.set_base(0.6)
    arm.set_arm(0.7)
    arm.set_wrist(0.7)

    o.update()
    x = o.get_x()
    u = turn.update(target, x)
    print(f'force: {u}')
    print(f'x: {x}')
    #if abs(target - x) < 1:
     #   d.stop(); break
    d.drive(u)


'''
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
        if select.select([sys.stdin], [], [], 0)[0]:     # a key is waiting?
            k = sys.stdin.read(1).lower()
            if k == "q":
                break
            if k in controls:
                drive(controls[k], 45)
finally:
    drive("stop")
    termios.tcsetattr(fd, termios.TCSADRAIN, old)