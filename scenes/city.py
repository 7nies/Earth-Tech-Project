import pygame
import random
import math
from core.base_scene import BaseScene
from core.game_state import GameState
from physics.physics_object import PhysicsObject
from ui.game_hud import GameHUD
from utils.constants import WHITE, BLACK, YELLOW

BODY_FONT = "assets/fonts/PixelifySans-Regular.ttf"


TYPE_CONFIG = {
    "paper": {
        "color": (220, 220, 180),
        "size": (24, 24),
        "drag": 0.8,
        "score": 12,
    },
    "tissue": {
        "color": (240, 240, 255),
        "size": (28, 18),
        "drag": 0.25,
        "score": 8,
    },
    "core": {
        "color": (255, 190, 120),
        "size": (22, 22),
        "drag": 0.15,
        "score": 10,
    },
    "bottle": {
        "color": (110, 180, 240),
        "size": (18, 40),
        "drag": 0.05,
        "score": 15,
    },
}


class CityScene(BaseScene):
    def __init__(self, game, level, on_complete=None):
        super().__init__(game)
        self.level = level
        self.on_complete = on_complete
        self.font_title = pygame.font.Font(BODY_FONT, 28)
        self.font_text = pygame.font.Font(BODY_FONT, 18)
        self.font_small = pygame.font.Font(BODY_FONT, 15)
        self.font_feedback = pygame.font.Font(BODY_FONT, 22)
        self.score = 0
        self.lives = 3
        self.basket = pygame.Rect(340, 520, 120, 36)
        # Load the city background image and scale it to the game screen size.
        self.background = pygame.transform.scale(
            pygame.image.load("assets/images/bg_city.png").convert(),
            (800, 600)
        )
        self.bin_image = self._scale_to_width(
            pygame.image.load("assets/images/trashbin.png").convert_alpha(),
            self.basket.width
        )
        self.bin_bounds = self.bin_image.get_bounding_rect()
        self.trash_images = [
            pygame.image.load(f"assets/images/trash{index}.png").convert_alpha()
            for index in range(1, 6)
        ]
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
        self.items = []
        self.spawn_timer = 0.0
        self.timer = 0.0
        self.spawn_interval = max(0.8, 1.4 - level * 0.18)
        self.total_items = 10 + level * 5
        self.spawned = 0
        self.caught_count = 0
        self.show_results = False
        self.stars = 0
        self.finished = False
        self.feedback_text = ""
        self.feedback_color = WHITE
        self.feedback_timer = 0.0

    def _scale_to_width(self, image, target_width):
        width, height = image.get_size()
        scale = target_width / width
        return pygame.transform.smoothscale(
            image,
            (max(1, int(width * scale)), max(1, int(height * scale)))
        )

    def _fit_sprite(self, image, max_size):
        width, height = image.get_size()
        scale = min(max_size[0] / width, max_size[1] / height)
        return pygame.transform.smoothscale(
            image,
            (max(1, int(width * scale)), max(1, int(height * scale)))
        )

    def _get_bin_draw_pos(self):
        bin_x = self.basket.centerx - self.bin_image.get_width() // 2
        bin_y = self.basket.bottom - self.bin_image.get_height()
        return bin_x, bin_y

    def _get_bin_rect(self):
        bin_x, bin_y = self._get_bin_draw_pos()
        return self.bin_bounds.move(bin_x, bin_y)

    def _spawn_item(self):
        if self.spawned >= self.total_items:
            return
        self.spawned += 1
        kind = random.choice(list(TYPE_CONFIG.keys()))
        config = TYPE_CONFIG[kind]
        trash_source = self.trash_images[(self.spawned - 1) % len(self.trash_images)]
        base_sprite = self._fit_sprite(trash_source, config["size"])
        scale_multiplier = random.uniform(2.5, 3.5)
        sprite = pygame.transform.smoothscale(
            trash_source,
            (
                max(1, int(base_sprite.get_width() * scale_multiplier)),
                max(1, int(base_sprite.get_height() * scale_multiplier)),
            )
        )
        x = random.randint(40, max(40, 760 - sprite.get_width()))
        obj = PhysicsObject(x, -sprite.get_height(), vx=random.uniform(-20, 20), vy=0, drag=config["drag"])
        self.items.append({
            "obj": obj,
            "kind": kind,
            "config": config,
            "sprite": sprite,
            "size": sprite.get_size(),
        })

    def _complete_level(self):
        self.show_results = True
        ratio = self.caught_count / max(1, self.total_items)
        if ratio >= 0.9:
            self.stars = 3
        elif ratio >= 0.6:
            self.stars = 2
        else:
            self.stars = 1
        GameState.get().record_level_result("city", self.level, self.stars, self.score)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and self.show_results:
            if self.on_complete:
                self.on_complete("city", self.level, self.stars, self.score)

    def update(self, dt):
        self.timer += dt
        self.feedback_timer = max(0.0, self.feedback_timer - dt)
        if self.show_results:
            return

        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]:
            self.basket.x -= 320 * dt
        if keys[pygame.K_RIGHT]:
            self.basket.x += 320 * dt
        self.basket.x = max(0, min(800 - self.basket.width, self.basket.x))

        self.spawn_timer += dt
        if self.spawn_timer >= self.spawn_interval:
            self.spawn_timer = 0.0
            self._spawn_item()

        bin_rect = self._get_bin_rect()
        for item in self.items[:]:
            obj = item["obj"]
            kind = item["kind"]
            config = item["config"]
            size = item["size"]
            if kind == "paper":
                obj.vx += random.uniform(-40, 40) * dt
            if kind == "tissue":
                obj.vx += math.sin(self.spawned + obj.y) * 20 * dt if hasattr(math, 'sin') else 0
            obj.update(dt)

            rect = pygame.Rect(int(obj.x), int(obj.y), size[0], size[1])
            if rect.colliderect(bin_rect):
                self.score += config["score"]
                self.caught_count += 1
                self.feedback_text = f"+{config['score']}"
                self.feedback_color = WHITE
                self.feedback_timer = 0.7
                self.items.remove(item)
                continue
            if obj.y > 580:
                self.items.remove(item)
                self.lives -= 1
                self.feedback_text = "Missed one!"
                self.feedback_color = (255, 210, 168)
                self.feedback_timer = 0.8

        if self.lives <= 0 or (self.spawned >= self.total_items and len(self.items) == 0):
            self._complete_level()

    def draw(self, screen):
        screen.blit(self.background, (0, 0))
        bin_x, bin_y = self._get_bin_draw_pos()
        screen.blit(self.bin_image, (bin_x, bin_y))

        for item in self.items:
            obj = item["obj"]
            rect = pygame.Rect(int(obj.x), int(obj.y), item["size"][0], item["size"][1])
            screen.blit(item["sprite"], rect.topleft)

        self._draw_feedback(screen)
        self._draw_hud(screen)

        if self.show_results:
            overlay = pygame.Surface((760, 340), pygame.SRCALPHA)
            overlay.fill((20, 16, 10, 190))
            screen.blit(overlay, (20, 120))
            result_title = self.font_title.render("City Restored!", True, WHITE)
            screen.blit(result_title, (400 - result_title.get_width() // 2, 160))
            result_text = self.font_text.render(f"Score: {self.score}   Stars: {self.stars}", True, WHITE)
            screen.blit(result_text, (400 - result_text.get_width() // 2, 220))
            for star_index in range(3):
                color = YELLOW if star_index < self.stars else (120, 120, 120)
                cx = 330 + star_index * 60
                pygame.draw.polygon(screen, color, self._star_points(cx, 280, 18))
            cont_text = self.font_text.render("Click to return to the world map.", True, WHITE)
            screen.blit(cont_text, (400 - cont_text.get_width() // 2, 320))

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
            timer=self.spawn_timer,
            title=f"City Level {self.level}",
            score=self.score,
            objective=f"Caught: {self.caught_count}/{self.total_items}",
            hint="Move with LEFT / RIGHT",
            lives=self.lives,
            accent_color=(255,210,120),
            progress=self.caught_count / max(1, self.total_items)
        )

    def _star_points(self, cx, cy, r):
        points = []
        for i in range(10):
            angle = math.radians(i * 36 - 90)
            dist = r if i % 2 == 0 else r * 0.45
            points.append((cx + dist * math.cos(angle), cy + dist * math.sin(angle)))
        return points
