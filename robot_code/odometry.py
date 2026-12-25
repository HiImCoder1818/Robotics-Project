from gpiozero import DigitalInputDevice
import math

TICK_DIST = 0.127 / 12
WHEEL_BASE = 0.166 

class Odometry:
    def __init__(self):
        self.dir_pin_right = DigitalInputDevice(3, pull_up=True)
        self.step_pin_right = DigitalInputDevice(2, pull_up=True)
        self.right_previous = self.step_pin_right.pin.state

        self.dir_pin_left = DigitalInputDevice(27, pull_up=True)
        self.step_pin_left = DigitalInputDevice(22, pull_up=True)
        self.left_previous = self.step_pin_left.pin.state
        
        self.right_tick = 0
        self.left_tick = 0

        self.x = 0.0
        self.y = 0.0
        self.theta = 0.0            # radians, 0 = facing the starting direction
        self.prev_left = 0
        self.prev_right = 0



    def compute(self):
        """Turn the new ticks since the last call into x, y (metres) and heading."""
        dl = (self.left_tick - self.prev_left) * TICK_DIST
        dr = (self.right_tick - self.prev_right) * TICK_DIST
        self.prev_left, self.prev_right = self.left_tick, self.right_tick

        d = (dl + dr) / 2                      # distance the centre moved
        dtheta = (dr - dl) / WHEEL_BASE        # change in heading

        self.x += d * math.cos(self.theta + dtheta / 2)
        self.y += d * math.sin(self.theta + dtheta / 2)
        self.theta += dtheta

    def get_x(self):
        return self.x*100
    def get_y(self):
        return self.y*100
    def get_heading(self):
        return math.degrees(self.theta)
        
    def update(self, verbose=False):
        self.compute()
        
        value = self.step_pin_right.pin.state
        if value != self.right_previous:
            if value == 0:                       # falling edge = one step
                if self.dir_pin_right.pin.state == 0:
                    self.right_tick -= 1
                else:
                    self.right_tick += 1
                if verbose:
                    print(f"x: {self.x*100}")
                    print(f"angle: {math.degrees(self.theta)}")
            self.right_previous = value
            
        value = self.step_pin_left.pin.state
        if value != self.left_previous:
            if value == 0:                       # falling edge = one step
                if self.dir_pin_left.pin.state == 0:
                    self.left_tick += 1
                else:
                    self.left_tick -= 1
                if verbose:
                   print(f"y: {self.y*100}")
                
            self.left_previous = value