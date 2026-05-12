import math
import random
import pygame
from core.base_scene import BaseScene
from core.game_state import GameState
from physics.physics_object import PhysicsObject
from ui.game_hud import GameHUD
from utils.constants import WHITE, BLACK, YELLOW

SCREEN_W, SCREEN_H = 800, 600

class ForestScene(BaseScene):
    def __init__(self, game, level, on_complete=None):
        super().__init__(game)
        self.level = level
        self.on_complete = on_complete
        self.score = 0
        self.lives = 4
        self.bike_pos = pygame.Vector2(128, 462)
        self.ground_y = 518
        self.ground_draw_y = self.ground_y - 28
        self.targets = []
        self.grown_plants = []
        self.spawn_timer = 0.0
        self.spawn_interval = max(1.2, 2.15 - level * 0.14)
        self.total_targets = 4 + level
        self.spawned = 0
        self.hit = 0
        self.seed = None
        self.show_results = False
        self.stars = 0
        self.scroll_speed = 108 + self.level * 22
        self.timer = 0.0

        self.background = pygame.Surface((SCREEN_W, SCREEN_H))
        self.background.fill((8, 36, 18))
        self.ground_tile = pygame.transform.scale(
            pygame.image.load("assets/images/ground.png").convert_alpha(), 
            (450, 150)
        )
        self.seedling_image = self._fit_sprite(
            pygame.image.load("assets/images/plant_seed.png").convert_alpha(), 
            (120, 90)
        )
        self.tree_image = self._fit_sprite(
            pygame.image.load("assets/images/plant_grown.png").convert_alpha(),
            (260, int(SCREEN_H * 0.35))
        )
        self.heart_image = self._fit_sprite(
            pygame.image.load("assets/images/heart.png").convert_alpha(), 
            (42, 30)
        )
        self.hud = GameHUD(
            self.font_title, self.font_text, self.font_small, 
            self.heart_image
        )
        self.bicycle_image = self._fit_sprite(
            pygame.image.load("assets/images/bicycle.png").convert_alpha(),
            (275, 275)
        )
        
        self.parallax_layers = self._load_parallax_layers()

    def _load_parallax_layers(self):
        specs = [
            ("assets/images/plx-1.png", 0.025, 1.20, 120), 
            ("assets/images/plx-2.png", 0.045, 1.20, 150), 
            ("assets/images/plx-3.png", 0.070, 1.20, 180), 
            ("assets/images/plx-4.png", 0.110, 1.18, 220), 
            ("assets/images/plx-5.png", 0.160, 1.16, 255)
        ]
        layers = []
        for path, speed, scale, alpha in specs:
            img = pygame.image.load(path).convert_alpha()
            scaled = pygame.transform.scale(img, (int(img.get_width() * scale), int(img.get_height() * scale)))
            scaled.set_alpha(alpha)
            layers.append({"surface": scaled, "speed": speed, "y": 0})
        return layers

    def _spawn_target(self):
        if self.spawned >= self.total_targets: return
        self.spawned += 1
        rect = self.seedling_image.get_rect(midbottom=(860, self.ground_y + 14))
        self.targets.append({"rect": rect, "x": float(rect.x)})

    def _launch_seed(self):
        if self.seed is not None or self.show_results: return
        self.seed = PhysicsObject(self.bike_pos.x + 78, self.bike_pos.y - 34, vx=280, vy=-320, drag=0.02)

    def _register_growth(self, target, bonus):
        tree_rect = self.tree_image.get_rect(midbottom=(target["rect"].centerx, self.ground_y + 20))
        self.grown_plants.append({"rect": tree_rect, "x": float(tree_rect.x), "life": 1.9})
        self.hit += 1
        self.score += 15 + bonus
        
        if bonus >= 10:
            self.feedback_text, self.feedback_color = "Perfect plant! +25", (255, 239, 151)
        elif bonus > 0:
            self.feedback_text, self.feedback_color = "Great aim! +20", (211, 244, 175)
        else:
            self.feedback_text, self.feedback_color = "Tree planted! +15", WHITE
        self.feedback_timer = 0.9

    def _complete_level(self):
        self.show_results = True
        ratio = self.hit / max(1, self.total_targets)
        if ratio >= 0.9: self.stars = 3
        elif ratio >= 0.6: self.stars = 2
        else: self.stars = 1
        GameState.get().record_level_result("forest", self.level, self.stars, self.score)

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
            if not self.show_results: self._launch_seed()
            elif self.on_complete: self.on_complete("forest", self.level, self.stars, self.score)
        if event.type == pygame.MOUSEBUTTONDOWN and self.show_results and self.on_complete:
            self.on_complete("forest", self.level, self.stars, self.score)

    def update(self, dt):
        self.timer += dt
        self.feedback_timer = max(0.0, self.feedback_timer - dt)
        if self.show_results: return

        self.spawn_timer += dt
        if self.spawn_timer >= self.spawn_interval:
            self.spawn_timer = 0.0
            self._spawn_target()

        for plant in self.grown_plants[:]:
            plant["x"] -= self.scroll_speed * dt
            plant["rect"].x = int(plant["x"])
            plant["life"] -= dt
            if plant["rect"].right < -20 or plant["life"] <= 0: self.grown_plants.remove(plant)

        for target in self.targets[:]:
            target["x"] -= self.scroll_speed * dt
            target["rect"].x = int(target["x"])
            if target["rect"].right < 0:
                self.targets.remove(target)
                self.lives -= 1

        if self.seed:
            self.seed.update(dt)
            seed_rect = pygame.Rect(int(self.seed.x) - 12, int(self.seed.y) - 12, 24, 24)
            if seed_rect.y > self.ground_y + 26 or self.seed.x > SCREEN_W + 40: self.seed = None
            else:
                for target in self.targets[:]:
                    if seed_rect.colliderect(target["rect"].inflate(16, 10)):
                        dist = pygame.Vector2(seed_rect.center).distance_to(target["rect"].center)
                        bonus = 10 if dist < 18 else 5 if dist < 30 else 0
                        self.targets.remove(target)
                        self._register_growth(target, bonus)
                        self.seed = None
                        break

        if self.lives <= 0 or (self.spawned >= self.total_targets and len(self.targets) == 0):
            self._complete_level()

    def draw(self, screen):
        screen.blit(self.background, (0, 0))
        for layer in self.parallax_layers:
            offset = -int(self.timer * self.scroll_speed * layer["speed"]) % layer["surface"].get_width()
            for x in range(offset - layer["surface"].get_width(), SCREEN_W + layer["surface"].get_width(), layer["surface"].get_width()):
                screen.blit(layer["surface"], (x, layer["y"]))

        ground_scroll = int(self.timer * self.scroll_speed * 0.12) % self.ground_tile.get_width()
        for x in range(-ground_scroll, SCREEN_W + self.ground_tile.get_width(), self.ground_tile.get_width()):
            screen.blit(self.ground_tile, (x, self.ground_draw_y))

        for plant in self.grown_plants:
            alpha = 255 if plant["life"] > 0.6 else int(255 * (plant["life"] / 0.6))
            sprite = self.tree_image.copy()
            sprite.set_alpha(max(0, min(255, alpha)))
            screen.blit(sprite, plant["rect"].topleft)

        for target in self.targets: screen.blit(self.seedling_image, target["rect"].topleft)

        bike_rect = self.bicycle_image.get_rect(center=(int(self.bike_pos.x) + 18, int(self.bike_pos.y) + 30))
        screen.blit(self.bicycle_image, bike_rect)

        if self.seed:
            pygame.draw.circle(screen, (150, 96, 38), (int(self.seed.x), int(self.seed.y)), 9)

        self._draw_feedback(screen, self.timer)
        self.hud.draw(screen=screen, timer=self.timer, title=f"Forest Level {self.level}", score=self.score, objective=f"Trees: {self.hit}/{self.total_targets}", hint="SPACE to throw a seed", lives=self.lives, accent_color=(140,255,140), progress=self.hit / max(1, self.total_targets))

        if self.show_results:
            self._draw_results(screen, "Forest Planting Complete!", self.score, self.stars, (7, 20, 11, 170), (28, 56, 32, 235), (160, 255, 160))
