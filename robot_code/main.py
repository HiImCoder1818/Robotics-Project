from driver import Driver

from machine import Pin
import utime
import sys
import gc
import time

d = Driver()

speed = 60

def drive(data):
    global speed
    
    if data == "forward":
        d.drive(speed)
    if data == "backward":
        d.drive(speed, dir_=-1)
    if data == "left":
        d.drive(speed, motor="A") 
        d.drive(speed, motor="B", dir_=-1)
    if data == "right":
        d.drive(speed, motor="A", dir_=-1)
        d.drive(speed, motor="B")
    if data == "stop":
        d.stop()

drive("right")
time.sleep(1)
drive("stop")