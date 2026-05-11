import math

import pygame

from core.game_state import GameState
from scenes.city import CityScene
from scenes.forest import ForestScene
from scenes.ocean import OceanScene
from scenes.quiz import QuizScene
from scenes.select import WorldSelectScene
from scenes.settings import SettingsScene
from utils.constants import SCREEN_W, SCREEN_H, FPS, WHITE, BLACK


BODY_FONT = "assets/fonts/PixelifySans-Regular.ttf"

CARD = (255, 248, 220)
CARD_BORDER = (200, 160, 0)
TITLE_COLOR = (200, 90, 0)
SUBTITLE_COLOR = (26, 143, 200)


class EcoQuestApp:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
        pygame.display.set_caption("Eco-Quest")
        self.clock = pygame.time.Clock()
        self.font_title = pygame.font.Font(BODY_FONT, 24)
        self.font_subtitle = pygame.font.Font(BODY_FONT, 16)
        self.font_small = pygame.font.Font(BODY_FONT, 15)
        self.font_button = pygame.font.Font(BODY_FONT, 18)
        self.timer = 0.0
        self.running = True
        self.hovered = None
        self.toast_text = ""
        self.toast_timer = 0.0
        self.scene_name = "menu"
        self.game_scene = None
        self.audio_state = {"volume": 0.7, "muted": False}
        self._load_menu_assets()
        self._build_world_select()
        self._build_settings()
        self.quiz_scene = None

    def _load_menu_assets(self):
        self.background = pygame.transform.scale(
            pygame.image.load("assets/images/bg_sky.png").convert(),
            (SCREEN_W, SCREEN_H)
        )
        self.logo = pygame.transform.scale(
            pygame.image.load("assets/images/logo_px.png.png").convert_alpha(),
            (232, 226)
        )
        self.menu_buttons = {
            "play": pygame.Rect(270, 366, 260, 44),
            "settings": pygame.Rect(270, 422, 260, 44),
            "quiz": pygame.Rect(270, 478, 260, 44),
            "quit": pygame.Rect(270, 534, 260, 44),
        }

    def _draw_centered_lines(self, lines, font, color, start_y):
        for index, line in enumerate(lines):
            text = font.render(line, True, color)
            self.screen.blit(text, (SCREEN_W // 2 - text.get_width() // 2, start_y + index * (text.get_height() + 4)))

    def _build_world_select(self):
        self.world_select = WorldSelectScene(None)
        self.world_select.on_back = self.switch_to_menu
        self.world_select.on_level_start = self.switch_to_game

    def _build_settings(self):
        self.settings_scene = SettingsScene(None, self.audio_state)
        self.settings_scene.on_back = self.switch_to_menu

    def _build_quiz(self):
        self.quiz_scene = QuizScene(None)
        self.quiz_scene.on_back = self.switch_to_menu

    def switch_to_menu(self):
        self.scene_name = "menu"
        self.game_scene = None

    def switch_to_world_select(self):
        self.scene_name = "world_select"

    def switch_to_settings(self):
        self.scene_name = "settings"

    def switch_to_quiz(self):
        self._build_quiz()
        self.scene_name = "quiz"

    def switch_to_game(self, world, level):
        builders = {
            "city": CityScene,
            "forest": ForestScene,
            "ocean": OceanScene,
        }
        self.game_scene = builders[world](None, level, on_complete=self.on_game_complete)
        self.scene_name = "game"

    def on_game_complete(self, world, level, stars, score):
        state = GameState.get()
        if world == "city" and state.levels_completed.get("city", 0) >= 2:
            state.unlock_world("forest")
        elif world == "forest" and state.levels_completed.get("forest", 0) >= 2:
            state.unlock_world("ocean")
        self.game_scene = None
        self.switch_to_world_select()

    def _set_toast(self, text, duration=1.6):
        self.toast_text = text
        self.toast_timer = duration

    def _handle_menu_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.hovered = None
            for name, rect in self.menu_buttons.items():
                if rect.collidepoint(event.pos):
                    self.hovered = name
                    break

        if event.type == pygame.MOUSEBUTTONDOWN:
            for name, rect in self.menu_buttons.items():
                if not rect.collidepoint(event.pos):
                    continue
                if name == "play":
                    self.switch_to_world_select()
                elif name == "settings":
                    self.switch_to_settings()
                elif name == "quiz":
                    self.switch_to_quiz()
                elif name == "quit":
                    self.running = False
                return

        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self.switch_to_world_select()
            elif event.key == pygame.K_s:
                self.switch_to_settings()
            elif event.key == pygame.K_q:
                self.switch_to_quiz()
            elif event.key == pygame.K_ESCAPE:
                self.running = False

    def _active_scene(self):
        if self.scene_name == "world_select":
            return self.world_select
        if self.scene_name == "settings":
            return self.settings_scene
        if self.scene_name == "quiz":
            return self.quiz_scene
        if self.scene_name == "game":
            return self.game_scene
        return None

    def _handle_event(self, event):
        if event.type == pygame.QUIT:
            self.running = False
            return

        if self.scene_name == "menu":
            self._handle_menu_event(event)
            return

        scene = self._active_scene()
        if scene:
            scene.handle_event(event)

    def _update(self, dt):
        self.timer += dt
        self.toast_timer = max(0.0, self.toast_timer - dt)
        scene = self._active_scene()
        if scene:
            scene.update(dt)

    def _draw_menu_button(self, label, rect, tone="blue"):
        hovered = self.hovered == label.lower()
        lift = 3 if hovered else 0
        draw_rect = rect.move(0, -lift)
        if tone == "red":
            color = (193, 91, 79)
        elif tone == "gold":
            color = (193, 152, 66)
        else:
            color = (82, 145, 201)
        shadow = pygame.Surface(draw_rect.size, pygame.SRCALPHA)
        pygame.draw.rect(shadow, (0, 0, 0, 42), shadow.get_rect(), border_radius=16)
        self.screen.blit(shadow, (draw_rect.x + 5, draw_rect.y + 6))
        pygame.draw.rect(self.screen, color, draw_rect, border_radius=16)
        pygame.draw.rect(self.screen, BLACK, draw_rect, 2, border_radius=16)
        text = self.font_button.render(label.upper(), True, WHITE)
        self.screen.blit(text, (draw_rect.centerx - text.get_width() // 2, draw_rect.centery - text.get_height() // 2))

    def _draw_menu(self):
        self.screen.blit(self.background, (0, 0))
        bob = int(4 * math.sin(self.timer * 1.2))
        card_rect = pygame.Rect(180, 18 + bob, 440, 564)

        shadow = pygame.Surface(card_rect.size, pygame.SRCALPHA)
        pygame.draw.rect(shadow, (0, 0, 0, 42), shadow.get_rect(), border_radius=24)
        self.screen.blit(shadow, (card_rect.x + 8, card_rect.y + 10))

        pygame.draw.rect(self.screen, CARD, card_rect, border_radius=24)
        pygame.draw.rect(self.screen, CARD_BORDER, card_rect, 3, border_radius=24)

        logo_x = SCREEN_W // 2 - self.logo.get_width() // 2
        logo_y = 52 + bob
        self.screen.blit(self.logo, (logo_x, logo_y))

        title = self.font_title.render("An eco adventure across 3 biomes.", True, TITLE_COLOR)
        progress = sum(1 for unlocked in GameState.get().levels_unlocked.values() if unlocked)
        progress_text = self.font_small.render(f"Worlds unlocked: {progress} / 3", True, (74, 74, 74))

        self.screen.blit(title, (SCREEN_W // 2 - title.get_width() // 2, 276 + bob))
        self._draw_centered_lines(
            [
                "Play, open settings,",
                "or try the eco quiz.",
            ],
            self.font_subtitle,
            SUBTITLE_COLOR,
            306 + bob,
        )
        self.screen.blit(progress_text, (SCREEN_W // 2 - progress_text.get_width() // 2, 344 + bob))

        self._draw_menu_button("play", self.menu_buttons["play"], tone="blue")
        self._draw_menu_button("settings", self.menu_buttons["settings"], tone="gold")
        self._draw_menu_button("quiz", self.menu_buttons["quiz"], tone="blue")
        self._draw_menu_button("quit", self.menu_buttons["quit"], tone="red")
        self._draw_toast()

    def _draw_toast(self):
        if self.toast_timer <= 0:
            return
        alpha = 220 if self.toast_timer > 0.35 else int(220 * (self.toast_timer / 0.35))
        toast = self.font_small.render(self.toast_text, True, WHITE)
        background = pygame.Surface((toast.get_width() + 18, toast.get_height() + 10), pygame.SRCALPHA)
        pygame.draw.rect(background, (18, 18, 18, alpha), background.get_rect(), border_radius=12)
        x = SCREEN_W // 2 - background.get_width() // 2
        y = 20
        self.screen.blit(background, (x, y))
        self.screen.blit(toast, (SCREEN_W // 2 - toast.get_width() // 2, y + 5))

    def _draw(self):
        if self.scene_name == "menu":
            self._draw_menu()
        else:
            scene = self._active_scene()
            if scene:
                scene.draw(self.screen)
        pygame.display.flip()

    def run(self):
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0
            for event in pygame.event.get():
                self._handle_event(event)
            self._update(dt)
            self._draw()
        pygame.quit()


if __name__ == "__main__":
    EcoQuestApp().run()
