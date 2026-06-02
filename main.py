import pygame
import sys
import random

from constants import SCREEN_HEIGHT, SCREEN_WIDTH, PLAYER_LIVES
from logger import log_state, log_event
from player import Player
from asteroid import Asteroid
from asteroidfield import AsteroidField
from shot import Shot
from particle import Particle
from powerup import PowerUp


def main():
    pygame.init()

    dt = 0.0
    clock = pygame.time.Clock()

    screen = pygame.display.set_mode(
        (SCREEN_WIDTH, SCREEN_HEIGHT)
    )

    # Groups
    updatable = pygame.sprite.Group()
    drawable = pygame.sprite.Group()
    asteroids = pygame.sprite.Group()
    shots = pygame.sprite.Group()
    particles = pygame.sprite.Group()

    # Register classes with groups
    Player.containers = (
        updatable,
        drawable,
    )

    Asteroid.containers = (
        asteroids,
        updatable,
        drawable,
    )

    Shot.containers = (
        shots,
        updatable,
        drawable,
    )

    Particle.containers = (
        particles,
        updatable,
        drawable,
    )

    PowerUp.containers = (
        updatable,
        drawable,
    )

    AsteroidField.containers = (
        updatable,
    )

    # Create game objects
    player = Player(
        SCREEN_WIDTH / 2,
        SCREEN_HEIGHT / 2,
    )

    asteroid_field = AsteroidField()

    score = 0
    lives = PLAYER_LIVES
    font = pygame.font.SysFont("monospace", 35)

    stars = []
    for _ in range(200):
        stars.append((random.randint(0, SCREEN_WIDTH), random.randint(0, SCREEN_HEIGHT), random.uniform(0.5, 2)))

    print(
        f"Starting Asteroids with pygame version: "
        f"{pygame.version.ver}"
    )
    print("Screen height:", SCREEN_HEIGHT)
    print("Screen width:", SCREEN_WIDTH)

    while True:
        log_state()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_b:
                    player.drop_bomb(asteroids)

        # Update all game objects
        updatable.update(dt)

        # Player ↔ PowerUp collision
        for obj in list(updatable):
            if isinstance(obj, PowerUp):
                if obj.collides_with(player):
                    if obj.kind == "SHIELD":
                        player.shield_timer = 10
                    elif obj.kind == "SPEED":
                        player.speed_timer = 10
                    elif obj.kind == "RAPID":
                        player.weapon_type = "RAPID"
                    elif obj.kind == "SPREAD":
                        player.weapon_type = "SPREAD"
                    obj.kill()

        # Player ↔ Asteroid collision
        for asteroid in asteroids:
            if asteroid.collides_with(player):
                log_event("player_hit")
                
                # Player explosion
                for _ in range(30):
                    v = pygame.Vector2(0, 1).rotate(random.uniform(0, 360)) * random.uniform(100, 300)
                    Particle(player.position.x, player.position.y, 3, v, "red", random.uniform(0.5, 1.5))

                lives -= 1
                if lives <= 0:
                    print("Game over!")
                    sys.exit()
                else:
                    player.position = pygame.Vector2(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2)
                    player.velocity = pygame.Vector2(0, 0)
                    # Clear asteroids near center to avoid instant death?
                    for a in asteroids:
                        if a.position.distance_to(player.position) < 200:
                            a.kill()

        for asteroid in asteroids:
            for shot in shots:
                if asteroid.collides_with(shot):
                    log_event("asteroid_shot")
                    score += 10
                    asteroid.split()
                    shot.kill()

        # Render
        screen.fill("black")

        for x, y, size in stars:
            pygame.draw.circle(screen, "white", (x, y), size)

        for obj in drawable:
            obj.draw(screen)

        # Draw UI
        score_text = font.render(f"Score: {score}", True, "white")
        lives_text = font.render(f"Lives: {lives}", True, "white")
        bombs_text = font.render(f"Bombs: {player.bombs}", True, "white")
        screen.blit(score_text, (10, 10))
        screen.blit(lives_text, (10, 50))
        screen.blit(bombs_text, (10, 90))

        pygame.display.flip()

        # Delta time
        dt = clock.tick(60) / 1000.0


if __name__ == "__main__":
    main()