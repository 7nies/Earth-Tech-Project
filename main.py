import math
import pygame

from core.game_state import GameState
from scenes.city import CityScene
from scenes.forest import ForestScene
from scenes.ocean import OceanScene
from scenes.quiz import QuizScene
from scenes.select import WorldSelectScene
from scenes.settings import SettingsScene
from utils.constants import (
    SCREEN_W, SCREEN_H, FPS,
    BODY_FONT, WHITE, BLACK,
    CARD, CARD_BORDER,
)

TITLE_COLOR    = (200,  90,   0)
SUBTITLE_COLOR = (26,  143, 200)

SCENE_BUILDERS = {
    "city":   CityScene,
    "forest": ForestScene,
    "ocean":  OceanScene,
}


class EcoQuestApp:
    def __init__(self):
        pygame.mixer.pre_init(44100, -16, 2, 512)
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
        pygame.display.set_caption("Eco-Quest")
        self.clock = pygame.time.Clock()

        # Fonts — loaded once, shared across the menu
        self.font_title    = pygame.font.Font(BODY_FONT, 24)
        self.font_subtitle = pygame.font.Font(BODY_FONT, 16)
        self.font_small    = pygame.font.Font(BODY_FONT, 15)
        self.font_button   = pygame.font.Font(BODY_FONT, 18)

        self.timer      = 0.0
        self.running    = True
        self.hovered    = None
        self.toast_text = ""
        self.toast_timer = 0.0

        self.audio_state = {"volume": 0.7, "muted": False}
        self.music_loaded = False
        self.scene_name  = "menu"
        self.game_scene  = None

        self._load_menu_assets()
        self._start_music()
        self._build_world_select()
        self._build_settings()
        self.quiz_scene = None

    # ── asset loading ─────────────────────────────────────────────────────────

    def _load_menu_assets(self):
        self.background = pygame.transform.scale(
            pygame.image.load("assets/images/bg_sky.png").convert(),
            (SCREEN_W, SCREEN_H)
        )
        self.logo = pygame.transform.scale(
            pygame.image.load("assets/images/logo_px.png").convert_alpha(),
            (232, 226)
        )
        self.menu_buttons = {
            "play":     pygame.Rect(270, 366, 260, 44),
            "settings": pygame.Rect(270, 422, 260, 44),
            "quiz":     pygame.Rect(270, 478, 260, 44),
        }

    # ── scene builders ────────────────────────────────────────────────────────

    def _start_music(self):
        if not pygame.mixer.get_init():
            return
        try:
            pygame.mixer.music.load("assets/sounds/bgm.mp3")
            pygame.mixer.music.set_volume(self.audio_state["volume"])
            pygame.mixer.music.play(-1)
            self.music_loaded = True
        except pygame.error:
            self.music_loaded = False

    def _build_world_select(self):
        self.world_select = WorldSelectScene(None)
        self.world_select.on_back        = self.switch_to_menu
        self.world_select.on_level_start = self.switch_to_game

    def _build_settings(self):
        self.settings_scene = SettingsScene(None, self.audio_state)
        self.settings_scene.on_back = self.switch_to_menu

    def _build_quiz(self):
        self.quiz_scene = QuizScene(None)
        self.quiz_scene.on_back = self.switch_to_menu

    # ── scene switching ───────────────────────────────────────────────────────

    def switch_to_menu(self):         self.scene_name = "menu";         self.game_scene = None
    def switch_to_world_select(self): self.scene_name = "world_select"
    def switch_to_settings(self):     self.scene_name = "settings"

    def switch_to_quiz(self):
        self._build_quiz()
        self.scene_name = "quiz"

    def switch_to_game(self, world, level):
        self.game_scene = SCENE_BUILDERS[world](None, level, on_complete=self.on_game_complete)
        self.scene_name = "game"

    def on_game_complete(self, world, level, stars, score):
        state = GameState.get()
        if world == "city"   and state.levels_completed.get("city",   0) >= 2: state.unlock_world("forest")
        if world == "forest" and state.levels_completed.get("forest", 0) >= 2: state.unlock_world("ocean")
        self.game_scene = None
        self.switch_to_world_select()

    # ── active scene accessor ─────────────────────────────────────────────────

    def _active_scene(self):
        return {
            "world_select": self.world_select,
            "settings":     self.settings_scene,
            "quiz":         self.quiz_scene,
            "game":         self.game_scene,
        }.get(self.scene_name)

    # ── event handling ────────────────────────────────────────────────────────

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

    def _handle_menu_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.hovered = next(
                (name for name, rect in self.menu_buttons.items() if rect.collidepoint(event.pos)),
                None
            )

        if event.type == pygame.MOUSEBUTTONDOWN:
            actions = {
                "play":     self.switch_to_world_select,
                "settings": self.switch_to_settings,
                "quiz":     self.switch_to_quiz,
            }
            for name, rect in self.menu_buttons.items():
                if rect.collidepoint(event.pos):
                    actions[name]()
                    return

        if event.type == pygame.KEYDOWN:
            key_actions = {
                pygame.K_RETURN: self.switch_to_world_select,
                pygame.K_SPACE:  self.switch_to_world_select,
                pygame.K_s:      self.switch_to_settings,
                pygame.K_q:      self.switch_to_quiz,
                pygame.K_ESCAPE: lambda: setattr(self, "running", False),
            }
            action = key_actions.get(event.key)
            if action:
                action()

    # ── update ────────────────────────────────────────────────────────────────

    def _update(self, dt):
        self.timer += dt
        self.toast_timer = max(0.0, self.toast_timer - dt)
        scene = self._active_scene()
        if scene:
            scene.update(dt)

    # ── drawing ───────────────────────────────────────────────────────────────

    def _draw(self):
        if self.scene_name == "menu":
            self._draw_menu()
        else:
            scene = self._active_scene()
            if scene:
                scene.draw(self.screen)
        pygame.display.flip()

    def _draw_menu(self):
        self.screen.blit(self.background, (0, 0))
        bob = int(4 * math.sin(self.timer * 1.2))

        # Card
        card_rect = pygame.Rect(180, 18 + bob, 440, 564)
        shadow = pygame.Surface(card_rect.size, pygame.SRCALPHA)
        pygame.draw.rect(shadow, (0, 0, 0, 42), shadow.get_rect(), border_radius=24)
        self.screen.blit(shadow, (card_rect.x + 8, card_rect.y + 10))
        pygame.draw.rect(self.screen, CARD,        card_rect, border_radius=24)
        pygame.draw.rect(self.screen, CARD_BORDER, card_rect, 3, border_radius=24)

        # Logo
        self.screen.blit(self.logo, (SCREEN_W // 2 - self.logo.get_width() // 2, 52 + bob))

        # Text
        self._blit_centered(self.font_title.render("An eco adventure across 3 biomes.", True, TITLE_COLOR), 276 + bob)
        self._blit_centered(self.font_subtitle.render("Play, or try the eco quiz.", True, SUBTITLE_COLOR), 306 + bob)

        progress = sum(1 for v in GameState.get().levels_unlocked.values() if v)
        self._blit_centered(self.font_small.render(f"Worlds unlocked: {progress} / 3", True, (74, 74, 74)), 344 + bob)

        # Buttons
        for name, tone in (("play", "blue"), ("settings", "gold"), ("quiz", "blue")):
            self._draw_menu_button(name, self.menu_buttons[name], tone)

        self._draw_toast()

    def _blit_centered(self, surface, y):
        self.screen.blit(surface, (SCREEN_W // 2 - surface.get_width() // 2, y))

    def _draw_menu_button(self, label, rect, tone="blue"):
        hovered  = self.hovered == label
        lift     = 3 if hovered else 0
        draw_rect = rect.move(0, -lift)
        color = {"red": (193, 91, 79), "gold": (193, 152, 66)}.get(tone, (82, 145, 201))

        shadow = pygame.Surface(draw_rect.size, pygame.SRCALPHA)
        pygame.draw.rect(shadow, (0, 0, 0, 42), shadow.get_rect(), border_radius=16)
        self.screen.blit(shadow, (draw_rect.x + 5, draw_rect.y + 6))

        pygame.draw.rect(self.screen, color, draw_rect, border_radius=16)
        pygame.draw.rect(self.screen, BLACK, draw_rect, 2, border_radius=16)

        text = self.font_button.render(label.upper(), True, WHITE)
        self.screen.blit(text, (draw_rect.centerx - text.get_width() // 2,
                                draw_rect.centery - text.get_height() // 2))

    def _draw_toast(self):
        if self.toast_timer <= 0:
            return
        alpha = 220 if self.toast_timer > 0.35 else int(220 * (self.toast_timer / 0.35))
        toast = self.font_small.render(self.toast_text, True, WHITE)
        bg    = pygame.Surface((toast.get_width() + 18, toast.get_height() + 10), pygame.SRCALPHA)
        pygame.draw.rect(bg, (18, 18, 18, alpha), bg.get_rect(), border_radius=12)
        x = SCREEN_W // 2 - bg.get_width() // 2
        self.screen.blit(bg,    (x, 20))
        self.screen.blit(toast, (SCREEN_W // 2 - toast.get_width() // 2, 25))

    # ── main loop ─────────────────────────────────────────────────────────────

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
