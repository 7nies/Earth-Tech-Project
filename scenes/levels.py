import math

import pygame

from core.base_scene import BaseScene
from core.game_state import GameState


SCREEN_W = 800
SCREEN_H = 600
TITLE_FONT = "assets/fonts/Jacquard12-Regular.ttf"
BODY_FONT = "assets/fonts/PixelifySans-Regular.ttf"

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
YELLOW = (255, 220, 50)
LOCK_COLOR = (144, 148, 157)

WORLD_META = {
    "city": {
        "accent": (80, 140, 200),
        "bg": (215, 229, 247),
        "subtitle": "Catch, sort, and protect the streets.",
    },
    "forest": {
        "accent": (89, 166, 96),
        "bg": (219, 238, 210),
        "subtitle": "Plant with care and regrow the route ahead.",
    },
    "ocean": {
        "accent": (63, 146, 208),
        "bg": (206, 227, 244),
        "subtitle": "Clean the water and avoid the fish.",
    },
}


class LevelSelectScene(BaseScene):
    def __init__(self, game, world):
        super().__init__(game)
        self.world = world
        self.background = pygame.transform.scale(
            pygame.image.load("assets/images/bg_sky.png").convert(),
            (SCREEN_W, SCREEN_H)
        )
        self.font_title = pygame.font.Font(TITLE_FONT, 48)
        self.font_btn = pygame.font.Font(BODY_FONT, 24)
        self.font_text = pygame.font.Font(BODY_FONT, 18)
        self.font_small = pygame.font.Font(BODY_FONT, 15)
        self.back_button = pygame.Rect(22, 20, 108, 40)
        self.on_back = None
        self.on_level_start = None
        self.timer = 0.0
        self.hovered_index = None
        self.selected_index = 0
        self.level_buttons = [pygame.Rect(252, 158 + index * 118, 296, 84) for index in range(3)]

    def _is_unlocked(self, level):
        completed = GameState.get().levels_completed.get(self.world, 0)
        return level == 1 or completed >= level - 1

    def _cycle_selection(self, direction):
        self.selected_index = (self.selected_index + direction) % len(self.level_buttons)

    def _star_points(self, cx, cy, r):
        points = []
        for i in range(10):
            angle = math.radians(i * 36 - 90)
            dist = r if i % 2 == 0 else r * 0.45
            points.append((cx + dist * math.cos(angle), cy + dist * math.sin(angle)))
        return points

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.hovered_index = None
            for index, button in enumerate(self.level_buttons):
                if button.collidepoint(event.pos):
                    self.hovered_index = index
                    self.selected_index = index
                    break

        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.back_button.collidepoint(event.pos):
                if self.on_back:
                    self.on_back()
                return
            for index, button in enumerate(self.level_buttons):
                level = index + 1
                if button.collidepoint(event.pos) and self._is_unlocked(level):
                    if self.on_level_start:
                        self.on_level_start(self.world, level)

        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_w):
                self._cycle_selection(-1)
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self._cycle_selection(1)
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                level = self.selected_index + 1
                if self._is_unlocked(level) and self.on_level_start:
                    self.on_level_start(self.world, level)
            elif event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                if self.on_back:
                    self.on_back()

    def update(self, dt):
        self.timer += dt

    def draw(self, screen):
        screen.blit(self.background, (0, 0))

        tint = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        tint.fill((*WORLD_META[self.world]["bg"], 155))
        screen.blit(tint, (0, 0))

        title = self.font_title.render(self.world.upper(), True, BLACK)
        subtitle = self.font_text.render(WORLD_META[self.world]["subtitle"], True, (61, 68, 73))
        screen.blit(title, (400 - title.get_width() // 2, 40))
        screen.blit(subtitle, (400 - subtitle.get_width() // 2, 94))

        for index, button in enumerate(self.level_buttons):
            self._draw_level_button(screen, index, button)

        self._draw_footer(screen)
        self._draw_back_button(screen)

    def _draw_level_button(self, screen, index, button):
        level = index + 1
        unlocked = self._is_unlocked(level)
        hovered = self.hovered_index == index or self.selected_index == index
        accent = WORLD_META[self.world]["accent"] if unlocked else LOCK_COLOR
        bob = int(3 * math.sin(self.timer * 2.2 + index)) if hovered and unlocked else 0
        rect = button.move(0, -bob)

        shadow = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        pygame.draw.rect(shadow, (0, 0, 0, 40), shadow.get_rect(), border_radius=18)
        screen.blit(shadow, (rect.x + 6, rect.y + 8))

        pygame.draw.rect(screen, accent, rect, border_radius=18)
        pygame.draw.rect(screen, BLACK, rect, 2, border_radius=18)

        level_text = self.font_btn.render(f"LEVEL {level}", True, WHITE)
        score = GameState.get().get_level_score(self.world, level)
        stars = GameState.get().get_level_stars(self.world, level)

        screen.blit(level_text, (rect.x + 24, rect.y + 18))
        if unlocked:
            score_text = self.font_small.render(f"Best score: {score}", True, WHITE)
            screen.blit(score_text, (rect.x + 24, rect.y + 50))
            for star_index in range(3):
                color = YELLOW if star_index < stars else (205, 211, 216)
                pygame.draw.polygon(screen, color, self._star_points(rect.right - 92 + star_index * 24, rect.y + 42, 8))
            hint = self.font_small.render("ENTER or click to start", True, WHITE)
            screen.blit(hint, (rect.right - hint.get_width() - 18, rect.y + 52))
        else:
            lock_text = self.font_small.render("Complete the previous level to unlock", True, WHITE)
            screen.blit(lock_text, (rect.x + 24, rect.y + 52))
            self._draw_lock(screen, (rect.right - 48, rect.y + 42))

    def _draw_lock(self, screen, center):
        body = pygame.Rect(0, 0, 22, 18)
        body.center = (center[0], center[1] + 8)
        pygame.draw.rect(screen, WHITE, body, border_radius=4)
        pygame.draw.arc(screen, WHITE, (center[0] - 11, center[1] - 5, 22, 18), math.radians(180), math.radians(360), 3)

    def _draw_footer(self, screen):
        footer = self.font_small.render("UP/DOWN to choose a level, ENTER to play.", True, (52, 63, 70))
        screen.blit(footer, (400 - footer.get_width() // 2, 548))

    def _draw_back_button(self, screen):
        pygame.draw.rect(screen, (180, 140, 80), self.back_button, border_radius=10)
        pygame.draw.rect(screen, (120, 80, 40), self.back_button, 2, border_radius=10)
        label = self.font_text.render("< BACK", True, WHITE)
        screen.blit(label, (self.back_button.centerx - label.get_width() // 2, self.back_button.centery - label.get_height() // 2))
