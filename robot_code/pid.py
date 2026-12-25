import time

class PID:
    def __init__(self, kp, ki=0.0, kd=0.0, kf=0.0, out_min=-100, out_max=100):
        self.kp, self.ki, self.kd, self.kf = kp, ki, kd, kf
        self.out_min, self.out_max = out_min, out_max
        self.reset()

    def reset(self):
        self.integral = 0.0
        self.prev_measurement = None
        self.prev_time = None

    def update(self, setpoint, measurement):
        now = time.time()
        dt = 0.0 if self.prev_time is None else now - self.prev_time
        error = setpoint - measurement

        # integral, frozen while the output is saturated (stops wind-up)
        if dt > 0:
            self.integral += error * dt

        # derivative of the measurement, not the error: no kick when the setpoint jumps
        d = 0.0
        if self.prev_measurement is not None and dt > 0:
            d = -(measurement - self.prev_measurement) / dt

        out = self.kp * error + self.ki * self.integral + self.kd * d
        out += self.kf * (1 if error > 0 else -1 if error < 0 else 0)
        
        if out > self.out_max or out < self.out_min:
            self.integral -= error * dt        # undo this step's integral while saturated
            out = max(self.out_min, min(self.out_max, out))

        self.prev_measurement, self.prev_time = measurement, now
        return out