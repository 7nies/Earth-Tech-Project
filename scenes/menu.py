import pygame
from core.base_scene import BaseScene
from utils.constants import SCREEN_W, SCREEN_H, GREEN, WHITE

class MenuScene(BaseScene):
    def draw(self, screen):
        screen.fill(GREEN)
        font = pygame.font.SysFont("Arial", 48, bold=True)
        text = font.render("ECO-QUEST", True, WHITE)
        screen.blit(text, (SCREEN_W//2 - text.get_width()//2, SCREEN_H//2 - 50))