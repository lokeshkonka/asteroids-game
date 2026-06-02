import pygame
import random

from circleshape import CircleShape
from constants import (
    PLAYER_RADIUS,
    LINE_WIDTH,
    PLAYER_TURN_SPEED,
    PLAYER_SPEED,
    PLAYER_ACCELERATION,
    PLAYER_FRICTION,
    PLAYER_SHOOT_SPEED,
    PLAYER_SHOOT_COOLDOWN_SECONDS
)
from shot import Shot


class Player(CircleShape):
    def __init__(self, x, y):
        super().__init__(x, y, PLAYER_RADIUS)
        self.rotation = 0
        self.shoot_timer = 0
        self.weapon_type = "NORMAL"
        self.shield_timer = 0
        self.speed_timer = 0
        self.bombs = 3

    def triangle(self):
        forward = pygame.Vector2(0, 1).rotate(self.rotation)

        right = (
            pygame.Vector2(0, 1)
            .rotate(self.rotation + 90)
            * self.radius
            / 1.5
        )

        a = self.position + forward * self.radius
        b = self.position - forward * self.radius - right
        c = self.position - forward * self.radius + right

        return [a, b, c]

    def draw(self, screen):
        pygame.draw.polygon(
            screen,
            "white",
            self.triangle(),
            LINE_WIDTH,
        )
        if self.shield_timer > 0:
            pygame.draw.circle(
                screen,
                "blue",
                self.position,
                self.radius + 5,
                LINE_WIDTH,
            )

    def rotate(self, dt):
        self.rotation += PLAYER_TURN_SPEED * dt

    def move(self, dt):
        direction = pygame.Vector2(0, 1)
        direction = direction.rotate(self.rotation)
        accel = PLAYER_ACCELERATION
        if self.speed_timer > 0:
            accel *= 2
        self.velocity += direction * accel * dt

    def shoot(self):
        if self.shoot_timer > 0:
            return

        cooldown = PLAYER_SHOOT_COOLDOWN_SECONDS
        if self.weapon_type == "RAPID":
            cooldown /= 2

        self.shoot_timer = cooldown

        if self.weapon_type == "SPREAD":
            angles = [-15, 0, 15]
            for angle in angles:
                shot = Shot(self.position.x, self.position.y)
                shot.velocity = (
                    pygame.Vector2(0, 1)
                    .rotate(self.rotation + angle)
                    * PLAYER_SHOOT_SPEED
                )
        else:
            shot = Shot(
                self.position.x,
                self.position.y,
            )

            shot.velocity = (
                pygame.Vector2(0, 1)
                .rotate(self.rotation)
                * PLAYER_SHOOT_SPEED
            )

    def update(self, dt):
        self.shoot_timer -= dt
        self.shield_timer -= dt
        self.speed_timer -= dt
        keys = pygame.key.get_pressed()

        if keys[pygame.K_a]:
            self.rotate(-dt)

        if keys[pygame.K_d]:
            self.rotate(dt)

        if keys[pygame.K_w]:
            self.move(dt)

        if keys[pygame.K_s]:
            self.move(-dt)

        if keys[pygame.K_SPACE]:
            self.shoot()

        super().update(dt)
        self.velocity *= (1 - PLAYER_FRICTION * dt)

    def collides_with(self, other):
        collision = False
        for p in self.triangle():
            if p.distance_to(other.position) <= other.radius:
                collision = True
                break

        if collision and self.shield_timer > 0:
            from asteroid import Asteroid
            if isinstance(other, Asteroid):
                other.split()
                self.shield_timer = 0
                return False

        return collision

    def drop_bomb(self, asteroids):
        if self.bombs <= 0:
            return
        self.bombs -= 1

        from particle import Particle
        for _ in range(100):
            v = pygame.Vector2(0, 1).rotate(random.uniform(0, 360)) * random.uniform(200, 500)
            Particle(self.position.x, self.position.y, 4, v, "white", random.uniform(0.5, 1.0))

        for a in list(asteroids):
            if a.position.distance_to(self.position) < 400:
                a.split()
