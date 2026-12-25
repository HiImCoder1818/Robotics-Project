from rpi_hardware_pwm import HardwarePWM
import time

class Arm:
    def __init__(self):
        self.base    = HardwarePWM(pwm_channel=0, hz=50, chip=3)   # GPIO21
        self.arm     = HardwarePWM(pwm_channel=0, hz=50, chip=2)   # GPIO20
        self.wrist   = HardwarePWM(pwm_channel=0, hz=50, chip=1)   # GPIO16
        self.grabber = HardwarePWM(pwm_channel=0, hz=50, chip=0)   # GPIO12

    def _set(self, servo, pos):
        """pos from 0 to 1 (0.5 = middle)"""
        pos = max(0.0, min(1.0, pos))
        servo.start((0.5 + 2.0 * pos) / 20 * 100)     # 0.5-2.5 ms pulse as duty % of 20 ms

    def set_base(self, pos):
        self._set(self.base, pos)

    def set_arm(self, pos):
        self._set(self.arm, pos)

    def set_wrist(self, pos):
        self._set(self.wrist, pos)

    def set_grabber(self, pos):
        self._set(self.grabber, pos)

    def relax(self):
        """stop all pulses: every servo goes limp"""
        for servo in (self.base, self.arm, self.wrist, self.grabber):
            servo.stop()
        
    def pickup(self):
        a = self

        #default
        a.set_base(0.65)
        a.set_arm(0.7)
        a.set_wrist(0.7)
        a.set_grabber(0.2)

        time.sleep(3)

        #down and grab
        a.set_base(0.6)
        a.set_arm(0.43)
        a.set_wrist(0.35)

        time.sleep(3)

        #grab
        a.set_grabber(0.9)

        time.sleep(3)

        a.set_base(0.65)
        a.set_arm(0.7)
        a.set_wrist(0.7)
        
        time.sleep(3)

    def drop(self):
        a = self
        a.set_base(0.65)
        a.set_arm(0.4)
        a.set_wrist(0.7)

        a.set_grabber(0.2)
        
        time.sleep(3)

if __name__ == '__main__':
    a = Arm()
    a.pickup()
    a.drop()
    # #default
    # a.set_base(0.65)
    # a.set_arm(0.7)
    # a.set_wrist(0.7)
    # a.set_grabber(0.2)

    # time.sleep(3)

    # #down and grab
    # a.set_base(0.6)
    # a.set_arm(0.5)
    # a.set_wrist(0.3)

    # time.sleep(3)

    # #grab
    # a.set_grabber(0.9)

    # time.sleep(3)

    # a.set_base(0.65)
    # a.set_arm(0.7)
    # a.set_wrist(0.7)

    # time.sleep(3)

    # a.set_grabber(0.2)
