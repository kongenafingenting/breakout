from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass
class Brick:
    x: float
    y: float
    width: float
    height: float
    row: int
    points: int = 10
    alive: bool = True


class BreakoutGame:
    WIDTH = 800
    HEIGHT = 600
    PADDLE_WIDTH = 120
    PADDLE_HEIGHT = 16
    PADDLE_Y = 550
    PADDLE_SPEED = 520
    BALL_RADIUS = 8
    BRICK_COLS = 10
    BRICK_ROWS = 5
    BRICK_WIDTH = 66
    BRICK_HEIGHT = 24
    BRICK_GAP = 6
    BRICK_LEFT = 43
    BRICK_TOP = 70

    def __init__(self, lives: int = 3) -> None:
        if lives < 1:
            raise ValueError("Lives must be at least one.")
        self.starting_lives = lives
        self.score = 0
        self.lives = lives
        self.level = 1
        self.state = "ready"
        self.paddle_x = self.WIDTH / 2
        self.ball_x = self.paddle_x
        self.ball_y = self.PADDLE_Y - self.BALL_RADIUS - 2
        self.ball_vx = 0.0
        self.ball_vy = 0.0
        self.bricks: list[Brick] = []
        self.create_bricks()

    @property
    def paddle_left(self) -> float:
        return self.paddle_x - self.PADDLE_WIDTH / 2

    @property
    def paddle_right(self) -> float:
        return self.paddle_x + self.PADDLE_WIDTH / 2

    @property
    def bricks_remaining(self) -> int:
        return sum(1 for brick in self.bricks if brick.alive)

    def create_bricks(self) -> None:
        self.bricks = [
            Brick(
                x=self.BRICK_LEFT + column * (self.BRICK_WIDTH + self.BRICK_GAP),
                y=self.BRICK_TOP + row * (self.BRICK_HEIGHT + self.BRICK_GAP),
                width=self.BRICK_WIDTH,
                height=self.BRICK_HEIGHT,
                row=row,
            )
            for row in range(self.BRICK_ROWS)
            for column in range(self.BRICK_COLS)
        ]

    def reset_ball(self) -> None:
        self.ball_x = self.paddle_x
        self.ball_y = self.PADDLE_Y - self.BALL_RADIUS - 2
        self.ball_vx = 0.0
        self.ball_vy = 0.0

    def restart(self) -> None:
        self.score = 0
        self.lives = self.starting_lives
        self.level = 1
        self.state = "ready"
        self.paddle_x = self.WIDTH / 2
        self.create_bricks()
        self.reset_ball()

    def launch(self) -> bool:
        if self.state == "level_complete":
            self.level += 1
            self.create_bricks()
            self.state = "ready"
            self.reset_ball()
        if self.state != "ready":
            return False
        speed = min(360 + (self.level - 1) * 30, 600)
        angle = math.radians(25)
        self.ball_vx = speed * math.sin(angle)
        self.ball_vy = -speed * math.cos(angle)
        self.state = "playing"
        return True

    def toggle_pause(self) -> bool:
        if self.state == "playing":
            self.state = "paused"
            return True
        if self.state == "paused":
            self.state = "playing"
            return True
        return False

    def update(self, dt: float, paddle_direction: int = 0) -> None:
        if dt <= 0:
            return
        if self.state in ("ready", "playing"):
            direction = max(-1, min(1, paddle_direction))
            self.paddle_x += direction * self.PADDLE_SPEED * dt
            half_width = self.PADDLE_WIDTH / 2
            self.paddle_x = max(half_width, min(self.WIDTH - half_width, self.paddle_x))
        if self.state == "ready":
            self.reset_ball()
            return
        if self.state != "playing":
            return
        distance = max(abs(self.ball_vx), abs(self.ball_vy)) * dt
        steps = max(1, math.ceil(distance / (self.BALL_RADIUS / 2)))
        step_dt = dt / steps
        for _ in range(steps):
            if self.state != "playing":
                break
            self.move_ball(step_dt)

    def move_ball(self, dt: float) -> None:
        previous_x = self.ball_x
        previous_y = self.ball_y
        self.ball_x += self.ball_vx * dt
        self.ball_y += self.ball_vy * dt
        self.collide_walls()
        self.collide_paddle(previous_y)
        self.collide_bricks(previous_x, previous_y)
        if self.bricks_remaining == 0:
            self.state = "level_complete"
            self.ball_vx = 0.0
            self.ball_vy = 0.0
            return
        if self.ball_y - self.BALL_RADIUS > self.HEIGHT:
            self.lose_life()

    def collide_walls(self) -> None:
        radius = self.BALL_RADIUS
        if self.ball_x - radius < 0:
            self.ball_x = radius
            self.ball_vx = abs(self.ball_vx)
        elif self.ball_x + radius > self.WIDTH:
            self.ball_x = self.WIDTH - radius
            self.ball_vx = -abs(self.ball_vx)
        if self.ball_y - radius < 0:
            self.ball_y = radius
            self.ball_vy = abs(self.ball_vy)

    def collide_paddle(self, previous_y: float) -> bool:
        if self.ball_vy <= 0 or previous_y + self.BALL_RADIUS > self.PADDLE_Y:
            return False
        if (
            self.ball_x + self.BALL_RADIUS >= self.paddle_left
            and self.ball_x - self.BALL_RADIUS <= self.paddle_right
            and self.ball_y + self.BALL_RADIUS >= self.PADDLE_Y
            and self.ball_y - self.BALL_RADIUS
            <= self.PADDLE_Y + self.PADDLE_HEIGHT
        ):
            self.ball_y = self.PADDLE_Y - self.BALL_RADIUS
            relative_hit = (self.ball_x - self.paddle_x) / (self.PADDLE_WIDTH / 2)
            relative_hit = max(-1.0, min(1.0, relative_hit))
            speed = max(math.hypot(self.ball_vx, self.ball_vy), 300)
            angle = relative_hit * math.radians(60)
            self.ball_vx = speed * math.sin(angle)
            self.ball_vy = -speed * math.cos(angle)
            return True
        return False

    def collide_bricks(self, previous_x: float, previous_y: float) -> bool:
        for brick in self.bricks:
            if not brick.alive or not self.circle_intersects(brick):
                continue
            brick.alive = False
            self.score += brick.points
            self.reflect_from_brick(brick, previous_x, previous_y)
            return True
        return False

    def circle_intersects(self, brick: Brick) -> bool:
        nearest_x = max(brick.x, min(self.ball_x, brick.x + brick.width))
        nearest_y = max(brick.y, min(self.ball_y, brick.y + brick.height))
        dx = self.ball_x - nearest_x
        dy = self.ball_y - nearest_y
        return dx * dx + dy * dy <= self.BALL_RADIUS * self.BALL_RADIUS

    def reflect_from_brick(
        self, brick: Brick, previous_x: float, previous_y: float
    ) -> None:
        nearest_x = max(brick.x, min(self.ball_x, brick.x + brick.width))
        nearest_y = max(brick.y, min(self.ball_y, brick.y + brick.height))
        dx = self.ball_x - nearest_x
        dy = self.ball_y - nearest_y
        distance = math.hypot(dx, dy)
        if distance > 0:
            normal_x = dx / distance
            normal_y = dy / distance
            dot = self.ball_vx * normal_x + self.ball_vy * normal_y
            if dot < 0:
                self.ball_vx -= 2 * dot * normal_x
                self.ball_vy -= 2 * dot * normal_y
            self.ball_x = nearest_x + normal_x * (self.BALL_RADIUS + 0.01)
            self.ball_y = nearest_y + normal_y * (self.BALL_RADIUS + 0.01)
            return
        if previous_y + self.BALL_RADIUS <= brick.y:
            self.ball_y = brick.y - self.BALL_RADIUS - 0.01
            self.ball_vy = -abs(self.ball_vy)
        elif previous_y - self.BALL_RADIUS >= brick.y + brick.height:
            self.ball_y = brick.y + brick.height + self.BALL_RADIUS + 0.01
            self.ball_vy = abs(self.ball_vy)
        elif previous_x + self.BALL_RADIUS <= brick.x:
            self.ball_x = brick.x - self.BALL_RADIUS - 0.01
            self.ball_vx = -abs(self.ball_vx)
        elif previous_x - self.BALL_RADIUS >= brick.x + brick.width:
            self.ball_x = brick.x + brick.width + self.BALL_RADIUS + 0.01
            self.ball_vx = abs(self.ball_vx)
        else:
            self.ball_vx = -self.ball_vx
            self.ball_vy = -self.ball_vy

    def lose_life(self) -> None:
        self.lives -= 1
        self.ball_vx = 0.0
        self.ball_vy = 0.0
        if self.lives <= 0:
            self.lives = 0
            self.state = "game_over"
        else:
            self.state = "ready"
            self.reset_ball()
