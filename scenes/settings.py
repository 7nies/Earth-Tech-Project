import pygame
from core.base_scene import BaseScene
from utils.constants import SCREEN_W, SCREEN_H, BODY_FONT, WHITE, BLACK


class SettingsScene(BaseScene):
    def __init__(self, game, audio_state):
        super().__init__(game)
        self.audio_state = audio_state
        self.background  = pygame.transform.scale(
            pygame.image.load("assets/images/bg_sky.png").convert(),
            (SCREEN_W, SCREEN_H)
        )
        self.font_title = pygame.font.Font(BODY_FONT, 30)
        self.font_text  = pygame.font.Font(BODY_FONT, 20)
        self.font_small = pygame.font.Font(BODY_FONT, 16)

        self.back_button        = pygame.Rect(24, 22, 112, 42)
        self.mute_button        = pygame.Rect(80, 208, 220, 52)
        self.slider_rect        = pygame.Rect(80, 300, 290, 14)
        self.slider_knob_radius = 12
        self.dragging_slider    = False
        self.on_back            = None
        self._sync_audio()

    # ── audio helpers ─────────────────────────────────────────────────────────

    def _volume_to_x(self):
        return self.slider_rect.x + int(self.audio_state["volume"] * self.slider_rect.width)

    def _sync_audio(self):
        if pygame.mixer.get_init():
            vol = 0.0 if self.audio_state["muted"] else self.audio_state["volume"]
            pygame.mixer.music.set_volume(vol)

    def _set_volume_from_x(self, x):
        ratio = (x - self.slider_rect.x) / self.slider_rect.width
        self.audio_state["volume"] = max(0.0, min(1.0, ratio))
        self._sync_audio()

    def _toggle_mute(self):
        self.audio_state["muted"] = not self.audio_state["muted"]
        self._sync_audio()

    # ── events ────────────────────────────────────────────────────────────────

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.back_button.collidepoint(event.pos):
                self.on_back and self.on_back(); return
            if self.mute_button.collidepoint(event.pos):
                self._toggle_mute()
            knob = pygame.Rect(0, 0, self.slider_knob_radius * 2, self.slider_knob_radius * 2)
            knob.center = (self._volume_to_x(), self.slider_rect.centery)
            if knob.collidepoint(event.pos) or self.slider_rect.inflate(0, 20).collidepoint(event.pos):
                self.dragging_slider = True
                self._set_volume_from_x(event.pos[0])

        if event.type == pygame.MOUSEBUTTONUP:
            self.dragging_slider = False

        if event.type == pygame.MOUSEMOTION and self.dragging_slider:
            self._set_volume_from_x(event.pos[0])

        if event.type == pygame.KEYDOWN:
            if   event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE): self.on_back and self.on_back()
            elif event.key == pygame.K_m:      self._toggle_mute()
            elif event.key == pygame.K_LEFT:
                self.audio_state["volume"] = max(0.0, self.audio_state["volume"] - 0.05)
                self._sync_audio()
            elif event.key == pygame.K_RIGHT:
                self.audio_state["volume"] = min(1.0, self.audio_state["volume"] + 0.05)
                self._sync_audio()

    # ── drawing ───────────────────────────────────────────────────────────────

    def draw(self, screen):
        screen.blit(self.background, (0, 0))

        tint = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        tint.fill((242, 246, 250, 150))
        screen.blit(tint, (0, 0))

        panel = pygame.Surface((692, 454), pygame.SRCALPHA)
        pygame.draw.rect(panel, (27, 36, 48, 180), panel.get_rect(), border_radius=26)
        pygame.draw.rect(panel, (221, 234, 245, 130), panel.get_rect(), 2, border_radius=26)
        screen.blit(panel, (54, 88))

        screen.blit(self.font_title.render("Settings", True, WHITE), (80, 110))
        screen.blit(self.font_small.render("Adjust sound options and review the credits.", True, (224, 234, 241)), (80, 146))

        self._draw_audio_controls(screen)
        self._draw_credits(screen)
        self._draw_back_button(screen, self.back_button)

    def _draw_audio_controls(self, screen):
        screen.blit(self.font_text.render("Sound", True, WHITE), (80, 184))

        btn_color  = (201, 97, 97) if self.audio_state["muted"] else (80, 145, 201)
        mute_label = "Unmute sound" if self.audio_state["muted"] else "Mute sound"
        pygame.draw.rect(screen, btn_color, self.mute_button, border_radius=16)
        pygame.draw.rect(screen, BLACK,     self.mute_button, 2, border_radius=16)
        label = self.font_text.render(mute_label, True, WHITE)
        screen.blit(label, (self.mute_button.centerx - label.get_width() // 2,
                             self.mute_button.centery - label.get_height() // 2))

        screen.blit(self.font_text.render(
            f"Master volume: {int(self.audio_state['volume'] * 100)}%", True, WHITE), (80, 266))

        pygame.draw.rect(screen, (83, 105, 123), self.slider_rect, border_radius=7)
        fill = self.slider_rect.copy()
        fill.width = max(8, int(self.audio_state["volume"] * self.slider_rect.width))
        pygame.draw.rect(screen, (103, 187, 227), fill, border_radius=7)

        knob_x = self._volume_to_x()
        pygame.draw.circle(screen, WHITE, (knob_x, self.slider_rect.centery), self.slider_knob_radius)
        pygame.draw.circle(screen, BLACK, (knob_x, self.slider_rect.centery), self.slider_knob_radius, 2)

        for i, line in enumerate(("Drag the slider or use LEFT / RIGHT.", "Press M to toggle mute.")):
            screen.blit(self.font_small.render(line, True, (221, 234, 245)), (80, 328 + i * 18))

    def _draw_credits(self, screen):
        rect  = pygame.Rect(420, 184, 286, 236)
        panel = pygame.Surface(rect.size, pygame.SRCALPHA)
        pygame.draw.rect(panel, (14, 23, 31, 140), panel.get_rect(), border_radius=18)
        pygame.draw.rect(panel, (201, 221, 237, 110), panel.get_rect(), 2, border_radius=18)
        screen.blit(panel, rect.topleft)

        screen.blit(self.font_text.render("Credits", True, WHITE), (rect.x + 18, rect.y + 14))
        names = ["Ines Maatoug", "Vimandhi Jayamanne", "Aurore Bucher", "Nael Bouadma"]
        for i, name in enumerate(names):
            screen.blit(self.font_small.render(name, True, WHITE), (rect.x + 18, rect.y + 56 + i * 38))
