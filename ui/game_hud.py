import math
import pygame
from utils.constants import WHITE, SCREEN_W, SCREEN_H


# ── palette ───────────────────────────────────────────────────────────────────
_SCORE_BG      = (255, 248, 220, 220)   # warm cream, semi-transparent
_SCORE_BORDER  = (255, 200,  60, 255)   # sunny yellow border
_BAR_TRACK     = ( 60,  60,  60,  90)   # dim track
_LABEL_SHADOW  = (  0,   0,   0,  80)   # soft drop-shadow


class GameHUD:
    """Lightweight child-friendly HUD.

    Layout
    ------
    * Top-right  : heart icons (lives) — always visible, no text box
    * Top-left   : small rounded score pill (bounces gently)
    * Bottom     : thin progress bar with rounded ends and world label
    """

    def __init__(self, font_title, font_text, font_small, heart_image):
        self.font_title  = font_title     # kept for API compat
        self.font_text   = font_text
        self.font_small  = font_small
        self.heart_image = heart_image

        # pre-scale hearts to a friendly size
        target_h = 32
        hw = heart_image.get_width()
        hh = heart_image.get_height()
        scale = target_h / hh
        self._heart = pygame.transform.smoothscale(
            heart_image,
            (max(1, int(hw * scale)), target_h),
        )
        self._heart_w = self._heart.get_width()

    # ── public draw ───────────────────────────────────────────────────────────

    def draw(self, screen, timer, title, score, objective, hint, lives,
             accent_color, progress):
        """Draw the HUD overlay.

        Parameters match the original signature so existing call-sites
        don't need to change.
        """
        self._draw_hearts(screen, lives, timer)
        self._draw_score_pill(screen, score, accent_color, timer)
        self._draw_progress_bar(screen, title, progress, accent_color)

    # ── hearts ────────────────────────────────────────────────────────────────

    def _draw_hearts(self, screen, lives, timer):
        """Row of hearts anchored to the top-right corner."""
        margin    = 12
        gap       = 6
        row_w     = lives * self._heart_w + max(0, lives - 1) * gap
        start_x   = SCREEN_W - margin - row_w
        y         = margin

        # subtle background pill so hearts stay readable over any background
        pill_pad  = 8
        pill_rect = pygame.Rect(
            start_x - pill_pad,
            y - pill_pad // 2,
            row_w + pill_pad * 2,
            self._heart_w + pill_pad,
        )
        pill_surf = pygame.Surface(pill_rect.size, pygame.SRCALPHA)
        pygame.draw.rect(
            pill_surf, (255, 255, 255, 140),
            pill_surf.get_rect(), border_radius=20,
        )
        screen.blit(pill_surf, pill_rect.topleft)

        for i in range(lives):
            bob = math.sin(timer * 3.0 + i * 0.8) * 2
            x   = start_x + i * (self._heart_w + gap)
            screen.blit(self._heart, (x, y + bob))

    # ── score pill ────────────────────────────────────────────────────────────

    def _draw_score_pill(self, screen, score, accent_color, timer):
        """Small rounded pill in the top-left showing the current score."""
        bob    = math.sin(timer * 2.2) * 2
        label  = self.font_text.render(f"\u2b50 {score}", True, (60, 40, 0))
        pad_x  = 14
        pad_y  = 8
        w      = label.get_width()  + pad_x * 2
        h      = label.get_height() + pad_y * 2
        x, y   = 12, int(12 + bob)

        pill = pygame.Surface((w, h), pygame.SRCALPHA)

        # shadow
        shadow = pygame.Surface((w, h), pygame.SRCALPHA)
        pygame.draw.rect(
            shadow, (0, 0, 0, 45),
            (4, 4, w - 4, h - 4), border_radius=22,
        )
        pill.blit(shadow, (0, 0))

        # body
        pygame.draw.rect(pill, _SCORE_BG, (0, 0, w - 4, h - 4), border_radius=22)
        pygame.draw.rect(pill, (*accent_color[:3], 200),
                         (0, 0, w - 4, h - 4), width=3, border_radius=22)

        pill.blit(label, (pad_x, pad_y))
        screen.blit(pill, (x, y))

    # ── progress bar ──────────────────────────────────────────────────────────

    def _draw_progress_bar(self, screen, title, progress, accent_color):
        """Slim bar at the very bottom of the screen."""
        bar_h   = 14
        bar_y   = SCREEN_H - bar_h - 10
        margin  = 16
        bar_w   = SCREEN_W - margin * 2

        # track
        track = pygame.Surface((bar_w, bar_h), pygame.SRCALPHA)
        pygame.draw.rect(track, (0, 0, 0, 70), track.get_rect(), border_radius=bar_h)
        screen.blit(track, (margin, bar_y))

        # fill
        fill_w = max(bar_h, int(bar_w * progress))
        fill   = pygame.Surface((fill_w, bar_h), pygame.SRCALPHA)
        pygame.draw.rect(fill, (*accent_color[:3], 230), fill.get_rect(), border_radius=bar_h)
        screen.blit(fill, (margin, bar_y))

        # world label centred just above the bar
        lbl_surf    = self.font_small.render(title.upper(), True, WHITE)
        lbl_x       = SCREEN_W // 2 - lbl_surf.get_width() // 2
        lbl_y       = bar_y - lbl_surf.get_height() - 2
        shadow_surf = self.font_small.render(title.upper(), True, (0, 0, 0))
        screen.blit(shadow_surf, (lbl_x + 1, lbl_y + 1))
        screen.blit(lbl_surf,    (lbl_x,     lbl_y))
