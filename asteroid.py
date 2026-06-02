import random
import pygame

from circleshape import CircleShape
from constants import (
    LINE_WIDTH,
    ASTEROID_MIN_RADIUS,
)
from logger import log_event
from particle import Particle
from powerup import PowerUp


class Asteroid(CircleShape):
    def __init__(
        self,
        x: float,
        y: float,
        radius: float,
    ) -> None:
        super().__init__(x, y, radius)
        self.points = []
        res = 8
        for i in range(res):
            angle = i * (360 / res)
            dist = radius * random.uniform(0.8, 1.2)
            self.points.append(pygame.Vector2(0, 1).rotate(angle) * dist)

    def draw(self, screen):
        points = [self.position + p for p in self.points]
        pygame.draw.polygon(
            screen,
            "white",
            points,
            LINE_WIDTH,
        )

    def split(self):
        # Create explosion particles
        for _ in range(10):
            v = pygame.Vector2(0, 1).rotate(random.uniform(0, 360)) * random.uniform(50, 150)
            Particle(self.position.x, self.position.y, 2, v, "orange", random.uniform(0.2, 0.8))

        if random.random() < 0.15:
            kind = random.choice(["SHIELD", "SPEED", "RAPID", "SPREAD"])
            PowerUp(self.position.x, self.position.y, kind)

        self.kill()

        if self.radius <= ASTEROID_MIN_RADIUS:
            return

        log_event("asteroid_split")

        random_angle = random.uniform(20, 50)

        velocity_a = self.velocity.rotate(
            random_angle
        )

        velocity_b = self.velocity.rotate(
            -random_angle
        )

        new_radius = (
            self.radius
            - ASTEROID_MIN_RADIUS
        )

        asteroid_a = Asteroid(
            self.position.x,
            self.position.y,
            new_radius,
        )

        asteroid_b = Asteroid(
            self.position.x,
            self.position.y,
            new_radius,
        )

        asteroid_a.velocity = (
            velocity_a * 1.2
        )

        asteroid_b.velocity = (
            velocity_b * 1.2
        )