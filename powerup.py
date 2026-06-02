import pygame
from circleshape import CircleShape

class PowerUp(CircleShape):
    def __init__(self, x, y, kind):
        super().__init__(x, y, 15)
        self.kind = kind # "SHIELD", "SPEED", "RAPID", "SPREAD"

    def draw(self, screen):
        color = "blue" if self.kind == "SHIELD" else "green"
        if self.kind == "RAPID": color = "yellow"
        if self.kind == "SPREAD": color = "purple"
        
        pygame.draw.circle(screen, color, self.position, self.radius, 2)
        
        font = pygame.font.SysFont("monospace", 15)
        text = font.render(self.kind[0], True, color)
        screen.blit(text, (self.position.x - 5, self.position.y - 7))
