from gpiozero import PWMOutputDevice, DigitalOutputDevice
from pid import PID
import math

def get_sign(x):
    return (x > 0) - (x < 0)

class Driver:
    def __init__(self):
        self.ENA = PWMOutputDevice(26, frequency=1000)

        self.ENB = PWMOutputDevice(11, frequency=1000)

        self.IN1 = DigitalOutputDevice(19)
        self.IN2 = DigitalOutputDevice(13)
        self.IN3 = DigitalOutputDevice(6)
        self.IN4 = DigitalOutputDevice(5)

        self.drive_pid = PID(kp=2, kd=1, kf=8, out_min=-50, out_max=50)
        self.turn_pid = PID(kp=2.7, kd=1, kf=8, out_min=0, out_max=60)
        
    def set_speed(self, speed, motor=None):
        signal = int(65025 * speed/100) / 65535
        if motor == "A":
            self.ENA.value = signal
        
        if motor == "B":
            self.ENB.value = signal
            
        if motor == None:
            self.ENA.value = signal
            self.ENB.value = signal
    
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
    
    def drive(self, speed, motor=None):
        self.set_speed(abs(speed), motor)
        dir_ = get_sign(speed)
        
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

    def drive_forward(self, current_x, target_x, thresh=2):
        error = target_x - current_x
        if abs(error) < thresh:
            self.stop()
            return True
        u = self.drive_pid.update(target_x, current_x)
        self.drive(u)
        return False

    def turn(self, current_heading, target_heading, thresh=5):
        error = (math.degrees(target_heading) - current_heading + 180) % 360 - 180
        if abs(error) < thresh:
            self.stop()
            return True
        u = self.turn_pid.update(0, -error)
        self.drive(u, motor="A")
        self.drive(-u, motor="B")
        return False
            
    def deinit(self):
        self.ENA.close()
        self.ENB.close()