import sys
import pygame
from core.scene_manager import SceneManager
from scenes.menu import MenuScene
from utils.constants import SCREEN_W, SCREEN_H, FPS

class GameManager:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
        pygame.display.set_caption("Eco-Quest")
        self.clock = pygame.time.Clock()
        self.scene_manager = SceneManager(self)
        self.scene_manager.register("menu", MenuScene)
        self.scene_manager.switch("menu")

    def run(self):
        while True:
            dt = self.clock.tick(FPS) / 1000.0
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                self.scene_manager.handle_event(event)
            self.scene_manager.update(dt)
            self.scene_manager.draw(self.screen)
            pygame.display.flip()