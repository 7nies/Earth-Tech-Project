import math
import random

import pygame

from core.base_scene import BaseScene
from core.game_state import GameState
from physics.physics_object import PhysicsObject
from ui.game_hud import GameHUD
from utils.constants import WHITE, BLACK, YELLOW


SCREEN_W = 800
SCREEN_H = 600
BODY_FONT = "assets/fonts/PixelifySans-Regular.ttf"


class ForestScene(BaseScene):
    def __init__(self, game, level, on_complete=None):
        super().__init__(game)
        self.level = level
        self.on_complete = on_complete
        self.font_title = pygame.font.Font(BODY_FONT, 28)
        self.font_text = pygame.font.Font(BODY_FONT, 18)
        self.font_small = pygame.font.Font(BODY_FONT, 15)
        self.font_feedback = pygame.font.Font(BODY_FONT, 22)
        self.score = 0
        self.lives = 4
        self.bike_pos = pygame.Vector2(128, 492)
        self.ground_y = 518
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
        self.finished = False
        self.scroll_speed = 108 + self.level * 22
        self.timer = 0.0
        self.feedback_text = ""
        self.feedback_color = WHITE
        self.feedback_timer = 0.0
        self.background = pygame.transform.scale(
            pygame.image.load("assets/images/bg_sky.png").convert(),
            (SCREEN_W, SCREEN_H)
        )
        self.ground_tile = pygame.transform.scale(
            pygame.image.load("assets/images/ground.png").convert_alpha(),
            (240, 88)
        )
        self.seedling_image = self._fit_sprite(
            pygame.image.load("assets/images/plant_seed.png").convert_alpha(),
            (90, 68)
        )
        self.tree_image = self._fit_sprite(
            pygame.image.load("assets/images/plant_grown.png").convert_alpha(),
            (156, 184)
        )
        self.heart_image = self._fit_sprite(
            pygame.image.load("assets/images/heart.png").convert_alpha(),
            (42, 30)
        )
        self.hud = GameHUD(
            self.font_title,
            self.font_text,
            self.font_small,
            self.heart_image
        )
        self.parallax_layers = self._load_parallax_layers()
        self.pollen = [
            {
                "x": random.randint(0, SCREEN_W),
                "y": random.randint(160, 440),
                "speed": random.uniform(10, 24),
                "phase": random.uniform(0.0, math.tau),
                "size": random.randint(2, 4),
            }
            for _ in range(16)
        ]

    def _fit_sprite(self, image, max_size):
        width, height = image.get_size()
        scale = min(max_size[0] / width, max_size[1] / height)
        return pygame.transform.smoothscale(
            image,
            (max(1, int(width * scale)), max(1, int(height * scale)))
        )

    def _load_parallax_layers(self):
        specs = [
            ("assets/images/plx-1.png", 0.025, 56, 1.20, 120),
            ("assets/images/plx-2.png", 0.045, 72, 1.20, 150),
            ("assets/images/plx-3.png", 0.070, 90, 1.20, 180),
            ("assets/images/plx-4.png", 0.110, 116, 1.18, 220),
            ("assets/images/plx-5.png", 0.160, 140, 1.16, 255),
        ]
        layers = []
        for path, speed, y, scale, alpha in specs:
            image = pygame.image.load(path).convert_alpha()
            scaled = pygame.transform.scale(
                image,
                (int(image.get_width() * scale), int(image.get_height() * scale))
            )
            scaled.set_alpha(alpha)
            layers.append({
                "surface": scaled,
                "speed": speed,
                "y": y,
            })
        return layers

    def _spawn_target(self):
        if self.spawned >= self.total_targets:
            return
        self.spawned += 1
        rect = self.seedling_image.get_rect(midbottom=(860, self.ground_y + 14))
        self.targets.append({
            "rect": rect,
            "x": float(rect.x),
        })

    def _launch_seed(self):
        if self.seed is not None or self.show_results:
            return
        launch_x = self.bike_pos.x + 78
        launch_y = self.bike_pos.y - 34
        self.seed = PhysicsObject(launch_x, launch_y, vx=280, vy=-320, drag=0.02)

    def _register_growth(self, target, bonus):
        tree_rect = self.tree_image.get_rect(midbottom=(target["rect"].centerx, self.ground_y + 12))
        self.grown_plants.append({
            "rect": tree_rect,
            "x": float(tree_rect.x),
            "life": 1.9,
        })
        self.hit += 1
        self.score += 15 + bonus
        if bonus >= 10:
            self.feedback_text = "Perfect plant! +25"
            self.feedback_color = (255, 239, 151)
        elif bonus > 0:
            self.feedback_text = "Great aim! +20"
            self.feedback_color = (211, 244, 175)
        else:
            self.feedback_text = "Tree planted! +15"
            self.feedback_color = WHITE
        self.feedback_timer = 0.9

    def _complete_level(self):
        self.show_results = True
        ratio = self.hit / max(1, self.total_targets)
        if ratio >= 0.9:
            self.stars = 3
        elif ratio >= 0.6:
            self.stars = 2
        else:
            self.stars = 1
        GameState.get().record_level_result("forest", self.level, self.stars, self.score)

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
            if not self.show_results:
                self._launch_seed()
            elif self.on_complete:
                self.on_complete("forest", self.level, self.stars, self.score)

        if event.type == pygame.MOUSEBUTTONDOWN and self.show_results and self.on_complete:
            self.on_complete("forest", self.level, self.stars, self.score)

    def update(self, dt):
        self.timer += dt
        self.feedback_timer = max(0.0, self.feedback_timer - dt)
        if self.show_results:
            return

        self.spawn_timer += dt
        if self.spawn_timer >= self.spawn_interval:
            self.spawn_timer = 0.0
            self._spawn_target()

        for particle in self.pollen:
            particle["x"] -= particle["speed"] * dt
            particle["y"] += math.sin(self.timer * 0.9 + particle["phase"]) * 8 * dt
            if particle["x"] < -10:
                particle["x"] = SCREEN_W + random.randint(10, 120)
                particle["y"] = random.randint(160, 440)

        for plant in self.grown_plants[:]:
            plant["x"] -= self.scroll_speed * dt
            plant["rect"].x = int(plant["x"])
            plant["life"] -= dt
            if plant["rect"].right < -20 or plant["life"] <= 0:
                self.grown_plants.remove(plant)

        for target in self.targets[:]:
            target["x"] -= self.scroll_speed * dt
            target["rect"].x = int(target["x"])
            if target["rect"].right < 0:
                self.targets.remove(target)
                self.lives -= 1

        if self.seed:
            self.seed.update(dt)
            seed_rect = pygame.Rect(int(self.seed.x) - 12, int(self.seed.y) - 12, 24, 24)
            if seed_rect.y > self.ground_y + 26 or self.seed.x > SCREEN_W + 40:
                self.seed = None
            else:
                for target in self.targets[:]:
                    if seed_rect.colliderect(target["rect"].inflate(16, 10)):
                        distance = pygame.Vector2(seed_rect.center).distance_to(target["rect"].center)
                        bonus = 10 if distance < 18 else 5 if distance < 30 else 0
                        self.targets.remove(target)
                        self._register_growth(target, bonus)
                        self.seed = None
                        break

        if self.lives <= 0 or (self.spawned >= self.total_targets and len(self.targets) == 0):
            self._complete_level()

    def draw(self, screen):
        screen.blit(self.background, (0, 0))
        self._draw_glow(screen)
        self._draw_layers(screen)
        self._draw_meadow(screen)
        self._draw_pollen(screen)

        for plant in self.grown_plants:
            self._draw_grown_plant(screen, plant)

        for target in self.targets:
            self._draw_target(screen, target)

        self._draw_bike(screen)

        if self.seed:
            self._draw_seed(screen)

        self._draw_feedback(screen)
        self._draw_hud(screen)

        if self.show_results:
            self._draw_results(screen)

    def _draw_glow(self, screen):
        glow = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        pygame.draw.circle(glow, (255, 242, 170, 80), (645, 96), 84)
        pygame.draw.circle(glow, (255, 247, 210, 140), (645, 96), 42)
        screen.blit(glow, (0, 0))

    def _draw_layers(self, screen):
        for layer in self.parallax_layers:
            surface = layer["surface"]
            offset = -int(self.timer * self.scroll_speed * layer["speed"]) % surface.get_width()
            start_x = offset - surface.get_width()
            for x in range(start_x, SCREEN_W + surface.get_width(), surface.get_width()):
                screen.blit(surface, (x, layer["y"]))

    def _draw_meadow(self, screen):
        pygame.draw.ellipse(screen, (118, 182, 99), (-60, 448, 340, 160))
        pygame.draw.ellipse(screen, (103, 166, 90), (180, 438, 380, 170))
        pygame.draw.ellipse(screen, (87, 148, 74), (470, 456, 360, 150))
        ground_scroll = int(self.timer * self.scroll_speed * 0.12) % self.ground_tile.get_width()
        for x in range(-ground_scroll, SCREEN_W + self.ground_tile.get_width(), self.ground_tile.get_width()):
            screen.blit(self.ground_tile, (x, self.ground_y - 6))
        pygame.draw.rect(screen, (86, 58, 34), (0, self.ground_y + 56, SCREEN_W, 40))

        for x in range(20, SCREEN_W, 90):
            height = 10 + (x // 90 % 3) * 4
            pygame.draw.line(screen, (55, 112, 50), (x, self.ground_y + 46), (x - 4, self.ground_y + 46 - height), 2)
            pygame.draw.line(screen, (73, 132, 58), (x + 10, self.ground_y + 46), (x + 15, self.ground_y + 46 - height - 4), 2)

        for x in range(50, SCREEN_W, 160):
            pygame.draw.circle(screen, (255,190,210), (x, self.ground_y + 26), 5)
            pygame.draw.circle(screen, (255,220,120), (x + 14, self.ground_y + 18), 4)

        pygame.draw.circle(screen, (255,240,160), (720, self.ground_y + 34), 8)
        pygame.draw.circle(screen, (255,170,170), (690, self.ground_y + 30), 5)

    def _draw_pollen(self, screen):
        for particle in self.pollen:
            x = int(particle["x"])
            y = int(particle["y"] + math.sin(self.timer * 1.3 + particle["phase"]) * 8)
            alpha = 110 + int(40 * math.sin(self.timer * 2.0 + particle["phase"]))
            glow = pygame.Surface((particle["size"] * 6, particle["size"] * 6), pygame.SRCALPHA)
            center = glow.get_width() // 2
            pygame.draw.circle(glow, (255, 244, 190, max(20, alpha // 2)), (center, center), particle["size"] * 2)
            pygame.draw.circle(glow, (255, 252, 220, max(40, alpha)), (center, center), particle["size"])
            screen.blit(glow, (x - center, y - center))

    def _draw_bike(self, screen):
        body_color = (83, 78, 132)
        accent_color = (230, 191, 73)
        x = int(self.bike_pos.x)
        y = int(self.bike_pos.y)

        pygame.draw.circle(screen, BLACK, (x + 18, y + 18), 18, 4)
        pygame.draw.circle(screen, BLACK, (x + 86, y + 18), 18, 4)
        pygame.draw.line(screen, body_color, (x + 18, y + 18), (x + 48, y - 6), 6)
        pygame.draw.line(screen, body_color, (x + 48, y - 6), (x + 86, y + 18), 6)
        pygame.draw.line(screen, body_color, (x + 28, y - 2), (x + 62, y - 2), 6)
        pygame.draw.line(screen, body_color, (x + 62, y - 2), (x + 76, y - 20), 6)
        pygame.draw.line(screen, body_color, (x + 48, y - 6), (x + 42, y - 22), 6)
        pygame.draw.line(screen, accent_color, (x + 72, y - 24), (x + 90, y - 34), 5)
        pygame.draw.circle(screen, accent_color, (x + 91, y - 35), 5)
        pygame.draw.rect(screen, (181, 113, 60), (x + 54, y - 24, 18, 10), border_radius=4)
        pygame.draw.circle(screen, body_color, (x + 48, y - 6), 7)

    def _draw_target(self, screen, target):
        screen.blit(self.seedling_image, target["rect"].topleft)

    def _draw_grown_plant(self, screen, plant):
        alpha = 255 if plant["life"] > 0.6 else int(255 * (plant["life"] / 0.6))
        sprite = self.tree_image.copy()
        sprite.set_alpha(max(0, min(255, alpha)))
        screen.blit(sprite, plant["rect"].topleft)

    def _draw_seed(self, screen):
        vel = pygame.Vector2(self.seed.vx, self.seed.vy)
        if vel.length_squared() > 0:
            vel = vel.normalize()
            # A short trail keeps the throw readable without cluttering the scene.
            for idx, alpha in enumerate((100, 70, 40), start=1):
                px = int(self.seed.x - vel.x * idx * 12)
                py = int(self.seed.y - vel.y * idx * 12)
                trail = pygame.Surface((16, 16), pygame.SRCALPHA)
                pygame.draw.circle(trail, (245, 222, 134, alpha), (8, 8), max(2, 6 - idx))
                screen.blit(trail, (px - 8, py - 8))

        glow = pygame.Surface((34, 34), pygame.SRCALPHA)
        pygame.draw.circle(glow, (255, 230, 155, 70), (17, 17), 14)
        screen.blit(glow, (int(self.seed.x) - 17, int(self.seed.y) - 17))
        pygame.draw.circle(screen, (150, 96, 38), (int(self.seed.x), int(self.seed.y)), 9)
        pygame.draw.circle(screen, (232, 198, 105), (int(self.seed.x) - 2, int(self.seed.y) - 2), 4)

    def _draw_feedback(self, screen):
        if self.feedback_timer <= 0:
            return

        float_offset = math.sin(self.timer * 10) * 4

        text = self.font_feedback.render(self.feedback_text, True, self.feedback_color)
        shadow = self.font_feedback.render(self.feedback_text, True, BLACK)

        x = 400 - text.get_width() // 2
        y = 150 - float_offset

        screen.blit(shadow, (x + 3, y + 3))
        screen.blit(text, (x, y))

    def _draw_hud(self, screen):
        self.hud.draw(
            screen=screen,
            timer=self.timer,
            title=f"Forest Level {self.level}",
            score=self.score,
            objective=f"Trees: {self.hit}/{self.total_targets}",
            hint="SPACE to throw a seed",
            lives=self.lives,
            accent_color=(140,255,140),
            progress=self.hit / max(1, self.total_targets)
        )

    def _draw_results(self, screen):
        overlay = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        overlay.fill((7, 20, 11, 170))
        screen.blit(overlay, (0, 0))

        card = pygame.Surface((520, 252), pygame.SRCALPHA)
        pygame.draw.rect(card, (28, 56, 32, 235), card.get_rect(), border_radius=28)
        pygame.draw.rect(card, (160,255,160), card.get_rect(), 3, border_radius=28)
        screen.blit(card, (140, 154))

        result_title = self.font_title.render("Forest Planting Complete!", True, WHITE)
        result_text = self.font_text.render(f"Score: {self.score}   Stars: {self.stars}", True, WHITE)
        cont_text = self.font_small.render("Press any key or click to return to the world map.", True, WHITE)

        screen.blit(result_title, (400 - result_title.get_width() // 2, 192))
        screen.blit(result_text, (400 - result_text.get_width() // 2, 244))
        for star_index in range(3):
            color = YELLOW if star_index < self.stars else (96, 96, 96)
            cx = 330 + star_index * 60
            pygame.draw.polygon(screen, color, self._star_points(cx, 298, 18))
        screen.blit(cont_text, (400 - cont_text.get_width() // 2, 338))

    def _star_points(self, cx, cy, r):
        points = []
        for i in range(10):
            angle = math.radians(i * 36 - 90)
            dist = r if i % 2 == 0 else r * 0.45
            points.append((cx + dist * math.cos(angle), cy + dist * math.sin(angle)))
        return points
