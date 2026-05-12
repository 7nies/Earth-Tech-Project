import math
import pygame
from core.base_scene import BaseScene
from core.game_state import GameState
from utils.constants import SCREEN_W, SCREEN_H, BODY_FONT, TITLE_FONT, WHITE, BLACK, YELLOW


WORLD_META = {
    "city":   {"accent": (80,  140, 200), "bg": (215, 229, 247), "subtitle": "Catch, sort, and protect the streets."},
    "forest": {"accent": (89,  166,  96), "bg": (219, 238, 210), "subtitle": "Plant with care and regrow the route ahead."},
    "ocean":  {"accent": (63,  146, 208), "bg": (206, 227, 244), "subtitle": "Clean the water and avoid the fish."},
}

LOCK_COLOR = (144, 148, 157)


class LevelSelectScene(BaseScene):
    def __init__(self, game, world):
        super().__init__(game)
        self.world      = world
        self.background = pygame.transform.scale(
            pygame.image.load("assets/images/bg_sky.png").convert(),
            (SCREEN_W, SCREEN_H)
        )
        self.font_title = pygame.font.Font(TITLE_FONT, 48)
        self.font_btn   = pygame.font.Font(BODY_FONT,  24)

        self.back_button   = pygame.Rect(22, 20, 108, 40)
        self.on_back       = None
        self.on_level_start = None
        self.timer         = 0.0
        self.hovered_index = None
        self.selected_index = 0
        self.level_buttons = [pygame.Rect(252, 158 + i * 118, 296, 84) for i in range(3)]

    # ── helpers ───────────────────────────────────────────────────────────────

    def _is_unlocked(self, level):
        return level == 1 or GameState.get().levels_completed.get(self.world, 0) >= level - 1

    def _cycle_selection(self, direction):
        self.selected_index = (self.selected_index + direction) % len(self.level_buttons)

    # ── events / update ───────────────────────────────────────────────────────

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.hovered_index = None
            for i, btn in enumerate(self.level_buttons):
                if btn.collidepoint(event.pos):
                    self.hovered_index = self.selected_index = i
                    break

        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.back_button.collidepoint(event.pos):
                self.on_back and self.on_back(); return
            for i, btn in enumerate(self.level_buttons):
                if btn.collidepoint(event.pos) and self._is_unlocked(i + 1):
                    self.on_level_start and self.on_level_start(self.world, i + 1)

        if event.type == pygame.KEYDOWN:
            if   event.key in (pygame.K_UP,     pygame.K_w):             self._cycle_selection(-1)
            elif event.key in (pygame.K_DOWN,   pygame.K_s):             self._cycle_selection(1)
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                level = self.selected_index + 1
                if self._is_unlocked(level) and self.on_level_start:
                    self.on_level_start(self.world, level)
            elif event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):     self.on_back and self.on_back()

    def update(self, dt):
        self.timer += dt

    # ── drawing ───────────────────────────────────────────────────────────────

    def draw(self, screen):
        screen.blit(self.background, (0, 0))

        tint = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        tint.fill((*WORLD_META[self.world]["bg"], 155))
        screen.blit(tint, (0, 0))

        title    = self.font_title.render(self.world.upper(), True, BLACK)
        subtitle = self.font_text.render(WORLD_META[self.world]["subtitle"], True, (61, 68, 73))
        screen.blit(title,    (400 - title.get_width() // 2,    40))
        screen.blit(subtitle, (400 - subtitle.get_width() // 2, 94))

        for i, btn in enumerate(self.level_buttons):
            self._draw_level_button(screen, i, btn)

        footer = self.font_small.render("UP/DOWN to choose a level, ENTER to play.", True, (52, 63, 70))
        screen.blit(footer, (400 - footer.get_width() // 2, 548))
        self._draw_back_button(screen, self.back_button)

    def _draw_level_button(self, screen, index, button):
        level    = index + 1
        unlocked = self._is_unlocked(level)
        hovered  = self.hovered_index == index or self.selected_index == index
        accent   = WORLD_META[self.world]["accent"] if unlocked else LOCK_COLOR
        bob      = int(3 * math.sin(self.timer * 2.2 + index)) if hovered and unlocked else 0
        rect     = button.move(0, -bob)

        shadow = pygame.Surface(rect.size, pygame.SRCALPHA)
        pygame.draw.rect(shadow, (0, 0, 0, 40), shadow.get_rect(), border_radius=18)
        screen.blit(shadow, (rect.x + 6, rect.y + 8))
        pygame.draw.rect(screen, accent, rect, border_radius=18)
        pygame.draw.rect(screen, BLACK,  rect, 2, border_radius=18)

        screen.blit(self.font_btn.render(f"LEVEL {level}", True, WHITE), (rect.x + 24, rect.y + 18))

        if unlocked:
            state = GameState.get()
            screen.blit(self.font_small.render(f"Best score: {state.get_level_score(self.world, level)}", True, WHITE),
                        (rect.x + 24, rect.y + 50))
            for si in range(3):
                color = YELLOW if si < state.get_level_stars(self.world, level) else (205, 211, 216)
                pygame.draw.polygon(screen, color, self._star_points(rect.right - 92 + si * 24, rect.y + 42, 8))
            hint = self.font_small.render("ENTER or click to start", True, WHITE)
            screen.blit(hint, (rect.right - hint.get_width() - 18, rect.y + 52))
        else:
            screen.blit(self.font_small.render("Complete the previous level to unlock", True, WHITE),
                        (rect.x + 24, rect.y + 52))
            self._draw_lock(screen, (rect.right - 48, rect.y + 42))

    def _draw_lock(self, screen, center):
        body = pygame.Rect(0, 0, 22, 18)
        body.center = (center[0], center[1] + 8)
        pygame.draw.rect(screen, WHITE, body, border_radius=4)
        pygame.draw.arc(screen, WHITE, (center[0] - 11, center[1] - 5, 22, 18),
                        math.radians(180), math.radians(360), 3)
