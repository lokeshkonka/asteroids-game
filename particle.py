import pygame
import random
from circleshape import CircleShape

class Particle(CircleShape):
    def __init__(self, x, y, radius, velocity, color, lifetime):
        super().__init__(x, y, radius)
        self.velocity = velocity
        self.color = color
        self.lifetime = lifetime

    def update(self, dt):
        self.lifetime -= dt
        if self.lifetime <= 0:
            self.kill()
        super().update(dt)

    def draw(self, screen):
        pygame.draw.circle(screen, self.color, self.position, self.radius)
