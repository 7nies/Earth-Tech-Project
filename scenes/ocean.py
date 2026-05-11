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
PLAY_BOUNDS = pygame.Rect(170, 168, 570, 288)


class OceanScene(BaseScene):
    def __init__(self, game, level, on_complete=None):
        super().__init__(game)
        self.level = level
        self.on_complete = on_complete
        self.font_title = pygame.font.Font(BODY_FONT, 28)
        self.font_text = pygame.font.Font(BODY_FONT, 18)
        self.font_small = pygame.font.Font(BODY_FONT, 15)
        self.font_feedback = pygame.font.Font(BODY_FONT, 22)
        self.launch_pos = pygame.Vector2(162, 500)
        self.score = 0
        self.lives = 3
        self.waste = []
        self.fish = []
        self.net = None
        self.aim_pos = None
        self.show_results = False
        self.finished = False
        self.stars = 0
        self.total_waste = 0
        self.timer = 0.0
        self.combo_count = 0
        self.combo_window = 1.35
        self.last_capture_time = None
        self.feedback_text = ""
        self.feedback_color = WHITE
        self.feedback_timer = 0.0
        self.background = pygame.transform.scale(
            pygame.image.load("assets/images/bg_ocean.png").convert(),
            (SCREEN_W, SCREEN_H)
        )
        self.sandground = pygame.transform.scale(
            pygame.image.load("assets/images/sandground.png").convert_alpha(),
            (1000, 200)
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
        self.waste_images = self._load_waste_images()
        self.fish_images = self._load_fish_images()
        self.bubbles = [
            {
                "x": random.randint(32, SCREEN_W - 32),
                "y": random.randint(52, SCREEN_H - 42),
                "speed": random.uniform(18, 40),
                "radius": random.randint(3, 7),
                "phase": random.uniform(0.0, math.tau),
            }
            for _ in range(18)
        ]
        self._start_level()

    def _fit_sprite(self, image, max_size):
        width, height = image.get_size()
        scale = min(max_size[0] / width, max_size[1] / height)
        return pygame.transform.smoothscale(
            image,
            (max(1, int(width * scale)), max(1, int(height * scale)))
        )

    def _load_waste_images(self):
        return [
            pygame.image.load(f"assets/images/trash{index}.png").convert_alpha()
            for index in range(1, 6)
        ]

    def _load_fish_images(self):
        return [
            self._fit_sprite(pygame.image.load(f"assets/images/fish{index}.png").convert_alpha(), (92, 56))
            for index in range(1, 4)
        ]

    def _make_waste_sprite(self):
        base = self._fit_sprite(random.choice(self.waste_images), (44, 40))
        variance = random.uniform(0.92, 1.22)
        return pygame.transform.smoothscale(
            base,
            (
                max(18, int(base.get_width() * variance)),
                max(18, int(base.get_height() * variance)),
            )
        )

    def _make_fish_sprite(self):
        return random.choice(self.fish_images)

    def _start_level(self):
        self.combo_count = 0
        self.last_capture_time = None
        self.feedback_text = ""
        self.feedback_timer = 0.0
        self.total_waste = 4 + self.level * 2
        self.waste = []
        self.fish = []

        for _ in range(self.total_waste):
            sprite = self._make_waste_sprite()
            rect = sprite.get_rect(
                center=(
                    random.randint(PLAY_BOUNDS.left + 10, PLAY_BOUNDS.right - 10),
                    random.randint(PLAY_BOUNDS.top + 14, PLAY_BOUNDS.bottom - 10),
                )
            )
            self.waste.append({
                "rect": rect,
                "x": float(rect.x),
                "base_y": rect.centery,
                "speed": random.uniform(34, 66),
                "direction": random.choice([-1, 1]),
                "sprite": sprite,
                "phase": random.uniform(0.0, math.tau),
                "angle": random.uniform(-10.0, 10.0),
            })

        for index in range(self.level + 1):
            sprite = self._make_fish_sprite()
            rect = sprite.get_rect(
                center=(
                    280 + index * 120,
                    random.randint(PLAY_BOUNDS.top + 44, PLAY_BOUNDS.bottom - 26),
                )
            )
            self.fish.append({
                "rect": rect,
                "x": float(rect.x),
                "base_y": rect.y,
                "dx": random.choice([-1, 1]) * (85 + self.level * 28),
                "phase": random.uniform(0.0, math.tau),
                "sprite": sprite,
            })

    def _launch_net(self, target_pos):
        if self.net is not None or self.show_results:
            return
        direction = pygame.Vector2(target_pos) - self.launch_pos
        if direction.length_squared() < 100:
            return
        speed = min(980, direction.length() * 2.35)
        direction.scale_to_length(speed)
        self.net = PhysicsObject(
            self.launch_pos.x,
            self.launch_pos.y,
            direction.x,
            direction.y,
            drag=0.08,
        )

    def _capture_waste(self, waste):
        self.waste.remove(waste)
        if self.last_capture_time is not None and self.timer - self.last_capture_time <= self.combo_window:
            self.combo_count += 1
        else:
            self.combo_count = 1
        self.last_capture_time = self.timer
        bonus = min(20, max(0, (self.combo_count - 1) * 5))
        self.score += 10 + bonus
        self.net = None
        if bonus > 0:
            self.feedback_text = f"Clean streak x{self.combo_count}  +{10 + bonus}"
            self.feedback_color = (255, 244, 168)
        else:
            self.feedback_text = "+10"
            self.feedback_color = WHITE
        self.feedback_timer = 0.85

    def _hit_fish(self):
        self.lives -= 1
        self.net = None
        self.combo_count = 0
        self.last_capture_time = None
        self.feedback_text = "Careful, spare the fish!"
        self.feedback_color = (255, 197, 132)
        self.feedback_timer = 1.0

    def _complete_level(self):
        self.show_results = True
        captured = self.total_waste - len(self.waste)
        ratio = captured / max(1, self.total_waste)
        if ratio >= 0.9:
            self.stars = 3
        elif ratio >= 0.6:
            self.stars = 2
        else:
            self.stars = 1
        GameState.get().record_level_result("ocean", self.level, self.stars, self.score)

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.aim_pos = event.pos

        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.show_results:
                if self.on_complete:
                    self.on_complete("ocean", self.level, self.stars, self.score)
                return
            self._launch_net(event.pos)

    def update(self, dt):
        self.timer += dt
        self.feedback_timer = max(0.0, self.feedback_timer - dt)
        if self.last_capture_time is not None and self.timer - self.last_capture_time > self.combo_window:
            self.combo_count = 0
            self.last_capture_time = None
        if self.show_results:
            return

        for bubble in self.bubbles:
            bubble["y"] -= bubble["speed"] * dt
            bubble["x"] += math.sin(self.timer * 1.1 + bubble["phase"]) * 12 * dt
            if bubble["y"] < 32:
                bubble["y"] = SCREEN_H - random.randint(20, 90)
                bubble["x"] = random.randint(32, SCREEN_W - 32)

        for waste in self.waste:
            waste["x"] += waste["speed"] * waste["direction"] * dt
            waste["rect"].x = int(waste["x"])
            waste["rect"].centery = int(waste["base_y"] + math.sin(self.timer * 1.9 + waste["phase"]) * 8)
            waste["angle"] += waste["direction"] * 16 * dt
            if waste["rect"].left < PLAY_BOUNDS.left or waste["rect"].right > PLAY_BOUNDS.right:
                waste["direction"] *= -1

        for fish in self.fish:
            fish["x"] += fish["dx"] * dt
            fish["rect"].x = int(fish["x"])
            fish["rect"].y = int(fish["base_y"] + math.sin(self.timer * 2.1 + fish["phase"]) * 10)
            if fish["rect"].left < PLAY_BOUNDS.left or fish["rect"].right > PLAY_BOUNDS.right:
                fish["dx"] *= -1

        if self.net:
            self.net.update(dt)
            net_rect = pygame.Rect(int(self.net.x) - 12, int(self.net.y) - 12, 24, 24)
            if self.net.y > SCREEN_H - 24 or self.net.x < -30 or self.net.x > SCREEN_W + 30:
                self.net = None

            for waste in self.waste[:]:
                if net_rect.colliderect(waste["rect"]):
                    self._capture_waste(waste)
                    break

            if self.net:
                for fish in self.fish:
                    if net_rect.colliderect(fish["rect"]):
                        self._hit_fish()
                        break

        if self.lives <= 0 or len(self.waste) == 0:
            self.finished = True
            self._complete_level()

    def draw(self, screen):
        screen.blit(self.background, (0, 0))
        self._draw_sand(screen)
        self._draw_bubbles(screen)
        self._draw_dock(screen)

        if self.aim_pos and self.net is None and not self.show_results:
            self._draw_aim_line(screen)

        for waste in self.waste:
            self._draw_waste(screen, waste)

        for fish in self.fish:
            self._draw_fish(screen, fish)

        if self.net:
            self._draw_net(screen)

        self._draw_feedback(screen)
        self._draw_hud(screen)

        if self.show_results:
            self._draw_results(screen)

    def _draw_sand(self, screen):
        sand_x = -120
        sand_y = SCREEN_H - self.sandground.get_height() + 4
        screen.blit(self.sandground, (sand_x, sand_y))

    def _draw_bubbles(self, screen):
        for bubble in self.bubbles:
            x = int(bubble["x"])
            y = int(bubble["y"] + math.sin(self.timer * 1.8 + bubble["phase"]) * 4)
            radius = bubble["radius"]
            pygame.draw.circle(screen, (214, 248, 255), (x, y), radius, 1)
            pygame.draw.circle(screen, (255, 255, 255), (x - radius // 2, y - radius // 2), max(1, radius // 3))

    def _draw_dock(self, screen):
        x = int(self.launch_pos.x)
        y = int(self.launch_pos.y)

        bubble_surface = pygame.Surface((120,120), pygame.SRCALPHA)

        for i in range(4):
            radius = 8 + i * 5
            alpha = 30 - i * 5
            pygame.draw.circle(
                bubble_surface,
                (180,230,255,alpha),
                (60,60),
                radius,
                2
            )

        screen.blit(bubble_surface, (x - 60, y - 60))

        pygame.draw.circle(screen, (62,130,210), (x,y), 34)
        pygame.draw.circle(screen, (170,225,255), (x-8,y-8), 12)

        pygame.draw.rect(
            screen,
            (72,145,230),
            (x-10, y-58, 20, 42),
            border_radius=10
        )

        pygame.draw.circle(screen, (255,220,120), (x,y), 12)

        pygame.draw.circle(screen, (255,255,255), (x-40,y-18), 10, 3)

    def _draw_aim_line(self, screen):
        direction = pygame.Vector2(self.aim_pos) - self.launch_pos
        if direction.length_squared() == 0:
            return
        direction = direction.normalize()
        # Dotted markers read better than a full line against the ocean photo background.
        for step in range(1, 9):
            point = self.launch_pos + direction * step * 22
            radius = max(2, 6 - step // 2)
            pygame.draw.circle(screen, (255, 255, 255), (int(point.x), int(point.y)), radius)
        pygame.draw.circle(screen, (255, 255, 255), self.aim_pos, 7, 1)

    def _draw_waste(self, screen, waste):
        angle = waste["angle"] + math.sin(self.timer * 2.0 + waste["phase"]) * 8
        rotated = pygame.transform.rotate(waste["sprite"], angle)
        shadow = pygame.Surface((rotated.get_width() + 12, rotated.get_height() + 12), pygame.SRCALPHA)
        pygame.draw.ellipse(
            shadow,
            (0, 24, 42, 70),
            (4, shadow.get_height() - 14, shadow.get_width() - 8, 10),
        )
        shadow_rect = shadow.get_rect(center=(waste["rect"].centerx + 2, waste["rect"].centery + 16))
        sprite_rect = rotated.get_rect(center=waste["rect"].center)
        screen.blit(shadow, shadow_rect.topleft)
        screen.blit(rotated, sprite_rect.topleft)

    def _draw_fish(self, screen, fish):
        sprite = fish["sprite"]
        if fish["dx"] < 0:
            sprite = pygame.transform.flip(sprite, True, False)
        screen.blit(sprite, fish["rect"].topleft)

    def _draw_net(self, screen):
        center = (int(self.net.x), int(self.net.y))
        pygame.draw.circle(screen, (26, 47, 70), center, 13, 3)
        for angle in range(0, 180, 45):
            dx = int(math.cos(math.radians(angle)) * 9)
            dy = int(math.sin(math.radians(angle)) * 9)
            pygame.draw.line(screen, (212, 231, 248), (center[0] - dx, center[1] - dy), (center[0] + dx, center[1] + dy), 1)
        pygame.draw.circle(screen, (233, 244, 255), center, 8)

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
        combo_active = (
            self.last_capture_time is not None
            and self.timer - self.last_capture_time <= self.combo_window
        )

        hint = (
            f"Combo x{self.combo_count}!"
            if combo_active and self.combo_count > 1
            else "Click to launch the net"
        )

        collected = self.total_waste - len(self.waste)

        self.hud.draw(
            screen=screen,
            timer=self.timer,
            title=f"Ocean Level {self.level}",
            score=self.score,
            objective=f"Trash: {collected}/{self.total_waste}",
            hint=hint,
            lives=self.lives,
            accent_color=(100,220,255),
            progress=collected / max(1, self.total_waste)
        )

    def _draw_results(self, screen):
        overlay = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        overlay.fill((5, 20, 34, 175))
        screen.blit(overlay, (0, 0))

        card = pygame.Surface((520, 252), pygame.SRCALPHA)
        pygame.draw.rect(card, (18, 38, 62, 235), card.get_rect(), border_radius=28)
        pygame.draw.rect(card, (120, 220, 255), card.get_rect(), 3, border_radius=28)
        screen.blit(card, (140, 154))

        result_title = self.font_title.render("Cleaning Complete!", True, WHITE)
        result_text = self.font_text.render(f"Score: {self.score}   Stars: {self.stars}", True, WHITE)
        cont_text = self.font_small.render("Click to return to the world map.", True, WHITE)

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
