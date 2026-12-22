from machine import Pin, PWM

class Driver:
    def __init__(self):
        self.ENA = PWM(Pin(0, Pin.OUT))
        self.ENA.freq(1000)

        self.ENB = PWM(Pin(1, Pin.OUT))
        self.ENB.freq(1000)

        self.IN1 = Pin(2, Pin.OUT)
        self.IN2 = Pin(3, Pin.OUT)
        self.IN3 = Pin(4, Pin.OUT)
        self.IN4 = Pin(5, Pin.OUT)
        
    def set_speed(self, speed, motor=None):
        if motor == "A":
            self.ENA.duty_u16(int(65025 * speed/100))
        
        if motor == "B":
            self.ENB.duty_u16(int(65025 * speed/100))
            
        if motor == None:
            self.ENA.duty_u16(int(65025 * speed/100))
            self.ENB.duty_u16(int(65025 * speed/100))
    
    def _turn_on_A(self, dir_):
        if dir_ == 1:
            self.IN1.off()
            self.IN2.on()
        elif dir_ == -1:
            self.IN1.on()
            self.IN2.off()
            
    def _turn_on_B(self, dir_):
        if dir_ == 1:
            self.IN3.on()
            self.IN4.off()
        elif dir_ == -1:
            self.IN3.off()
            self.IN4.on()
    
    def drive(self, speed, motor=None, dir_=1):
        self.set_speed(speed, motor)
        
        if motor == "A":
            self._turn_on_A(dir_)
        if motor == "B":
            self._turn_on_B(dir_)
        if motor == None:
            self._turn_on_A(dir_)
            self._turn_on_B(dir_)
            
    def stop(self, motor=None):
        if motor == "A":
            self.set_speed(0, motor)
            self.IN1.off()
            self.IN2.off()
        if motor == "B":
            self.set_speed(0, motor)
            self.IN3.off()
            self.IN4.off()
        if motor == None:
            self.set_speed(0, motor)
            self.IN1.off()
            self.IN2.off()
            self.IN3.off()
            self.IN4.off()
            
    def deinit(self):
        self.ENA.deinit()
        self.ENB.deinit()
