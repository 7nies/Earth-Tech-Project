import math
import random
import pygame
from core.base_scene import BaseScene
from core.game_state import GameState
from physics.physics_object import PhysicsObject
from ui.game_hud import GameHUD
from utils.constants import WHITE, BLACK, YELLOW

SCREEN_W, SCREEN_H = 800, 600
PLAY_BOUNDS = pygame.Rect(170, 168, 570, 288)

class OceanScene(BaseScene):
    def __init__(self, game, level, on_complete=None):
        super().__init__(game)
        self.level = level
        self.on_complete = on_complete
        self.launch_pos = pygame.Vector2(162, 500)
        self.score = 0
        self.lives = 3
        self.waste = []
        self.fish = []
        self.net = None
        self.aim_pos = None
        self.show_results = False
        self.stars = 0
        self.total_waste = 0
        self.timer = 0.0
        self.combo_count = 0
        self.combo_window = 1.35
        self.last_capture_time = None

        self.background = pygame.transform.scale(
            pygame.image.load("assets/images/bg_ocean.png").convert(), 
            (SCREEN_W, SCREEN_H)
        )
        self.sandground = pygame.transform.scale(
            pygame.image.load("assets/images/sandground.png").convert_alpha(), 
            (1000, 100)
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
        
        self.waste_images = [pygame.image.load(f"assets/images/trash{i}.png").convert_alpha() for i in range(1, 6)]
        self.fish_images = [self._fit_sprite(pygame.image.load(f"assets/images/fish{i}.png").convert_alpha(), (92, 56)) for i in range(1, 4)]
        self.net_image = self._fit_sprite(
            pygame.image.load("assets/images/net.png").convert_alpha(),
            (74, 74)
        )
        self.bubbles = [{"x": random.randint(32, SCREEN_W - 32), "y": random.randint(52, SCREEN_H - 42), "speed": random.uniform(18, 40), "radius": random.randint(3, 7), "phase": random.uniform(0.0, math.tau)} for _ in range(18)]
        
        self._start_level()

    def _make_waste_sprite(self):
        base = self._fit_sprite(random.choice(self.waste_images), (44, 40))
        variance = random.uniform(0.92, 1.22)
        return pygame.transform.smoothscale(base, (max(18, int(base.get_width() * variance)), max(18, int(base.get_height() * variance))))

    def _start_level(self):
        self.total_waste = 4 + self.level * 2
        for _ in range(self.total_waste):
            sprite = self._make_waste_sprite()
            rect = sprite.get_rect(center=(random.randint(PLAY_BOUNDS.left + 10, PLAY_BOUNDS.right - 10), random.randint(PLAY_BOUNDS.top + 14, PLAY_BOUNDS.bottom - 10)))
            self.waste.append({"rect": rect, "x": float(rect.x), "base_y": rect.centery, "speed": random.uniform(34, 66), "direction": random.choice([-1, 1]), "sprite": sprite, "phase": random.uniform(0.0, math.tau), "angle": random.uniform(-10.0, 10.0)})

        for index in range(self.level + 1):
            sprite = random.choice(self.fish_images)
            rect = sprite.get_rect(center=(280 + index * 120, random.randint(PLAY_BOUNDS.top + 44, PLAY_BOUNDS.bottom - 26)))
            self.fish.append({"rect": rect, "x": float(rect.x), "base_y": rect.y, "dx": random.choice([-1, 1]) * (85 + self.level * 28), "phase": random.uniform(0.0, math.tau), "sprite": sprite})

    def _launch_net(self, target_pos):
        if self.net is not None or self.show_results: return
        direction = pygame.Vector2(target_pos) - self.launch_pos
        if direction.length_squared() < 100: return
        speed = min(980, direction.length() * 2.35)
        direction.scale_to_length(speed)
        self.net = PhysicsObject(self.launch_pos.x, self.launch_pos.y, direction.x, direction.y, drag=0.08)

    def _capture_waste(self, waste):
        self.waste.remove(waste)
        if self.last_capture_time is not None and self.timer - self.last_capture_time <= self.combo_window: self.combo_count += 1
        else: self.combo_count = 1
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
        self.feedback_text = "Careful, spare the fish!"
        self.feedback_color = (255, 197, 132)
        self.feedback_timer = 1.0

    def _complete_level(self):
        self.show_results = True
        captured = self.total_waste - len(self.waste)
        ratio = captured / max(1, self.total_waste)
        if ratio >= 0.9: self.stars = 3
        elif ratio >= 0.6: self.stars = 2
        else: self.stars = 1
        GameState.get().record_level_result("ocean", self.level, self.stars, self.score)

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION: self.aim_pos = event.pos
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.show_results:
                if self.on_complete: self.on_complete("ocean", self.level, self.stars, self.score)
                return
            self._launch_net(event.pos)

    def update(self, dt):
        self.timer += dt
        self.feedback_timer = max(0.0, self.feedback_timer - dt)
        if self.last_capture_time is not None and self.timer - self.last_capture_time > self.combo_window:
            self.combo_count = 0
            self.last_capture_time = None
        if self.show_results: return

        for bubble in self.bubbles:
            bubble["y"] -= bubble["speed"] * dt
            bubble["x"] += math.sin(self.timer * 1.1 + bubble["phase"]) * 12 * dt
            if bubble["y"] < 32:
                bubble["y"] = SCREEN_H - random.randint(20, 90)
                bubble["x"] = random.randint(32, SCREEN_W - 32)

        for w in self.waste:
            w["x"] += w["speed"] * w["direction"] * dt
            w["rect"].x = int(w["x"])
            w["rect"].centery = int(w["base_y"] + math.sin(self.timer * 1.9 + w["phase"]) * 8)
            w["angle"] += w["direction"] * 16 * dt
            if w["rect"].left < PLAY_BOUNDS.left or w["rect"].right > PLAY_BOUNDS.right: w["direction"] *= -1

        for f in self.fish:
            f["x"] += f["dx"] * dt
            f["rect"].x = int(f["x"])
            f["rect"].y = int(f["base_y"] + math.sin(self.timer * 2.1 + f["phase"]) * 10)
            if f["rect"].left < PLAY_BOUNDS.left or f["rect"].right > PLAY_BOUNDS.right: f["dx"] *= -1

        if self.net:
            self.net.update(dt)
            net_rect = pygame.Rect(int(self.net.x) - 12, int(self.net.y) - 12, 24, 24)
            if self.net.y > SCREEN_H - 24 or self.net.x < -30 or self.net.x > SCREEN_W + 30: self.net = None

            for w in self.waste[:]:
                if net_rect.colliderect(w["rect"]):
                    self._capture_waste(w)
                    break

            if self.net:
                for f in self.fish:
                    if net_rect.colliderect(f["rect"]):
                        self._hit_fish()
                        break

        if self.lives <= 0 or len(self.waste) == 0:
            self._complete_level()

    def draw(self, screen):
        screen.blit(self.background, (0, 0))
        screen.blit(self.sandground, (-120, SCREEN_H - self.sandground.get_height()))
        
        for bubble in self.bubbles:
            x, y, r = int(bubble["x"]), int(bubble["y"] + math.sin(self.timer * 1.8 + bubble["phase"]) * 4), bubble["radius"]
            pygame.draw.circle(screen, (214, 248, 255), (x, y), r, 1)
            pygame.draw.circle(screen, (255, 255, 255), (x - r // 2, y - r // 2), max(1, r // 3))

        if self.aim_pos and self.net is None and not self.show_results:
            direction = pygame.Vector2(self.aim_pos) - self.launch_pos
            if direction.length_squared() > 0:
                direction = direction.normalize()
                for step in range(1, 9):
                    point = self.launch_pos + direction * step * 22
                    pygame.draw.circle(screen, (255, 255, 255), (int(point.x), int(point.y)), max(2, 6 - step // 2))

        for w in self.waste:
            rotated = pygame.transform.rotate(w["sprite"], w["angle"] + math.sin(self.timer * 2.0 + w["phase"]) * 8)
            screen.blit(rotated, rotated.get_rect(center=w["rect"].center).topleft)

        for f in self.fish:
            screen.blit(pygame.transform.flip(f["sprite"], True, False) if f["dx"] < 0 else f["sprite"], f["rect"].topleft)

        if self.net:
            center = (int(self.net.x), int(self.net.y))
            angle = -math.degrees(math.atan2(self.net.vy, self.net.vx)) if hasattr(self.net, "vy") else 0
            rotated = pygame.transform.rotate(self.net_image, angle)
            screen.blit(rotated, rotated.get_rect(center=center).topleft)

        self._draw_feedback(screen, self.timer)
        
        hint = f"Combo x{self.combo_count}!" if self.last_capture_time is not None and self.timer - self.last_capture_time <= self.combo_window and self.combo_count > 1 else "Click to launch"
        collected = self.total_waste - len(self.waste)
        self.hud.draw(screen=screen, timer=self.timer, title=f"Ocean Level {self.level}", score=self.score, objective=f"Trash: {collected}/{self.total_waste}", hint=hint, lives=self.lives, accent_color=(100,220,255), progress=collected / max(1, self.total_waste))

        if self.show_results:
            self._draw_results(screen, "Cleaning Complete!", self.score, self.stars, (5, 20, 34, 175), (18, 38, 62, 235), (120, 220, 255))