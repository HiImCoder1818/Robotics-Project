from machine import Pin

class Odometry:
    def __init__(self):
        self.dir_pin_right = Pin(14, Pin.IN, Pin.PULL_UP)
        self.step_pin_right = Pin(15, Pin.IN, Pin.PULL_UP)
        self.right_previous = self.step_pin_right.value()

        self.dir_pin_left = Pin(16, Pin.IN, Pin.PULL_UP)
        self.step_pin_left = Pin(17, Pin.IN, Pin.PULL_UP)
        self.left_previous = self.step_pin_left.value()
        
        self.right_tick = 0
        self.left_tick = 0
        
    def update(self, verbose=False):
        
        value = self.step_pin_right.value()
        if value != self.right_previous:
            if value == 0:                       # falling edge = one step
                if self.dir_pin_right.value() == 0:
                    self.right_tick -= 1
                else:
                    self.right_tick += 1
                if verbose:
                    print(f"right: {self.right_tick}")
            self.right_previous = value
            
        value = self.step_pin_left.value()
        if value != self.left_previous:
            if value == 0:                       # falling edge = one step
                if self.dir_pin_left.value() == 0:
                    self.left_tick += 1
                else:
                    self.left_tick -= 1
                if verbose:
                    print(f"left: {self.left_tick}")
            self.left_previous = value
        
