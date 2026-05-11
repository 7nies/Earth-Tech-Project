import pygame

from core.base_scene import BaseScene


SCREEN_W = 800
SCREEN_H = 600
BODY_FONT = "assets/fonts/PixelifySans-Regular.ttf"
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)


class SettingsScene(BaseScene):
    def __init__(self, game, audio_state):
        super().__init__(game)
        self.audio_state = audio_state
        self.background = pygame.transform.scale(
            pygame.image.load("assets/images/bg_sky.png").convert(),
            (SCREEN_W, SCREEN_H)
        )
        self.font_title = pygame.font.Font(BODY_FONT, 30)
        self.font_text = pygame.font.Font(BODY_FONT, 20)
        self.font_small = pygame.font.Font(BODY_FONT, 16)
        self.back_button = pygame.Rect(24, 22, 112, 42)
        self.mute_button = pygame.Rect(80, 208, 220, 52)
        self.slider_rect = pygame.Rect(80, 300, 290, 14)
        self.slider_knob_radius = 12
        self.dragging_slider = False
        self.on_back = None
        self._sync_audio()

    def _volume_to_x(self):
        return self.slider_rect.x + int(self.audio_state["volume"] * self.slider_rect.width)

    def _sync_audio(self):
        if pygame.mixer.get_init():
            volume = 0.0 if self.audio_state["muted"] else self.audio_state["volume"]
            pygame.mixer.music.set_volume(volume)

    def _set_volume_from_x(self, x_pos):
        ratio = (x_pos - self.slider_rect.x) / self.slider_rect.width
        self.audio_state["volume"] = max(0.0, min(1.0, ratio))
        self._sync_audio()

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.back_button.collidepoint(event.pos):
                if self.on_back:
                    self.on_back()
                return
            if self.mute_button.collidepoint(event.pos):
                self.audio_state["muted"] = not self.audio_state["muted"]
                self._sync_audio()
            knob_rect = pygame.Rect(0, 0, self.slider_knob_radius * 2, self.slider_knob_radius * 2)
            knob_rect.center = (self._volume_to_x(), self.slider_rect.centery)
            if knob_rect.collidepoint(event.pos) or self.slider_rect.inflate(0, 20).collidepoint(event.pos):
                self.dragging_slider = True
                self._set_volume_from_x(event.pos[0])

        if event.type == pygame.MOUSEBUTTONUP:
            self.dragging_slider = False

        if event.type == pygame.MOUSEMOTION and self.dragging_slider:
            self._set_volume_from_x(event.pos[0])

        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                if self.on_back:
                    self.on_back()
            elif event.key == pygame.K_m:
                self.audio_state["muted"] = not self.audio_state["muted"]
                self._sync_audio()
            elif event.key == pygame.K_LEFT:
                self.audio_state["volume"] = max(0.0, self.audio_state["volume"] - 0.05)
                self._sync_audio()
            elif event.key == pygame.K_RIGHT:
                self.audio_state["volume"] = min(1.0, self.audio_state["volume"] + 0.05)
                self._sync_audio()

    def update(self, dt):
        return

    def draw(self, screen):
        screen.blit(self.background, (0, 0))
        tint = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        tint.fill((242, 246, 250, 150))
        screen.blit(tint, (0, 0))

        panel_rect = pygame.Rect(54, 88, 692, 454)
        panel = pygame.Surface(panel_rect.size, pygame.SRCALPHA)
        pygame.draw.rect(panel, (27, 36, 48, 180), panel.get_rect(), border_radius=26)
        pygame.draw.rect(panel, (221, 234, 245, 130), panel.get_rect(), 2, border_radius=26)
        screen.blit(panel, panel_rect.topleft)

        title = self.font_title.render("Settings", True, WHITE)
        subtitle = self.font_small.render("Adjust sound options and review the credits.", True, (224, 234, 241))
        screen.blit(title, (80, 110))
        screen.blit(subtitle, (80, 146))

        self._draw_audio_controls(screen)
        self._draw_credits(screen)
        self._draw_back_button(screen)

    def _draw_audio_controls(self, screen):
        screen.blit(self.font_text.render("Sound", True, WHITE), (80, 184))
        button_color = (201, 97, 97) if self.audio_state["muted"] else (80, 145, 201)
        pygame.draw.rect(screen, button_color, self.mute_button, border_radius=16)
        pygame.draw.rect(screen, BLACK, self.mute_button, 2, border_radius=16)
        mute_label = "Unmute sound" if self.audio_state["muted"] else "Mute sound"
        label = self.font_text.render(mute_label, True, WHITE)
        screen.blit(label, (self.mute_button.centerx - label.get_width() // 2, self.mute_button.centery - label.get_height() // 2))

        volume_text = self.font_text.render(f"Master volume: {int(self.audio_state['volume'] * 100)}%", True, WHITE)
        screen.blit(volume_text, (80, 266))
        pygame.draw.rect(screen, (83, 105, 123), self.slider_rect, border_radius=7)
        fill_rect = self.slider_rect.copy()
        fill_rect.width = max(8, int(self.audio_state["volume"] * self.slider_rect.width))
        pygame.draw.rect(screen, (103, 187, 227), fill_rect, border_radius=7)
        knob_center = (self._volume_to_x(), self.slider_rect.centery)
        pygame.draw.circle(screen, WHITE, knob_center, self.slider_knob_radius)
        pygame.draw.circle(screen, BLACK, knob_center, self.slider_knob_radius, 2)
        hint_lines = [
            "Drag the slider or use LEFT / RIGHT.",
            "Press M to toggle mute.",
        ]
        for index, line in enumerate(hint_lines):
            hint = self.font_small.render(line, True, (221, 234, 245))
            screen.blit(hint, (80, 328 + index * 18))

    def _draw_credits(self, screen):
        credits_rect = pygame.Rect(420, 184, 286, 236)
        credits_panel = pygame.Surface(credits_rect.size, pygame.SRCALPHA)
        pygame.draw.rect(credits_panel, (14, 23, 31, 140), credits_panel.get_rect(), border_radius=18)
        pygame.draw.rect(credits_panel, (201, 221, 237, 110), credits_panel.get_rect(), 2, border_radius=18)
        screen.blit(credits_panel, credits_rect.topleft)

        screen.blit(self.font_text.render("Credits", True, WHITE), (credits_rect.x + 18, credits_rect.y + 14))
        names = [
            "Ines Maatoug",
            "Vimandhi Jayamanne",
            "Aurore Bucher",
            "Nael Bouadma",
        ]
        for index, name in enumerate(names):
            label = self.font_small.render(name, True, WHITE)
            screen.blit(label, (credits_rect.x + 18, credits_rect.y + 56 + index * 38))

    def _draw_back_button(self, screen):
        pygame.draw.rect(screen, (180, 140, 80), self.back_button, border_radius=10)
        pygame.draw.rect(screen, (120, 80, 40), self.back_button, 2, border_radius=10)
        label = self.font_small.render("< BACK", True, WHITE)
        screen.blit(label, (self.back_button.centerx - label.get_width() // 2, self.back_button.centery - label.get_height() // 2))
