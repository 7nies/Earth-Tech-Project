from utils.constants import GRAVITY


class PhysicsObject:
    def __init__(self, x, y, vx=0.0, vy=0.0, drag=0.0, restitution=0.0):
        self.x = float(x)
        self.y = float(y)
        self.vx = float(vx)
        self.vy = float(vy)
        self.drag = float(drag)
        self.restitution = float(restitution)

    def update(self, dt):
        self.vy += GRAVITY * dt
        if self.drag > 0:
            factor = max(0.0, 1.0 - self.drag * dt)
            self.vx *= factor
            self.vy *= factor

        self.x += self.vx * dt
        self.y += self.vy * dt

    def get_position(self):
        return self.x, self.y
