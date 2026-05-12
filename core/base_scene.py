import math
import pygame
from utils.constants import BODY_FONT, WHITE, BLACK, YELLOW


class BaseScene:
    def __init__(self, game):
        self.game = game
        self.font_title    = pygame.font.Font(BODY_FONT, 28)
        self.font_text     = pygame.font.Font(BODY_FONT, 18)
        self.font_small    = pygame.font.Font(BODY_FONT, 15)
        self.font_feedback = pygame.font.Font(BODY_FONT, 22)

        self.feedback_text  = ""
        self.feedback_color = WHITE
        self.feedback_timer = 0.0

    def handle_event(self, event): pass
    def update(self, dt):         pass
    def draw(self, screen):       pass

    # ── geometry ──────────────────────────────────────────────────────────────

    def _fit_sprite(self, image, max_size):
        w, h  = image.get_size()
        scale = min(max_size[0] / w, max_size[1] / h)
        return pygame.transform.smoothscale(
            image, (max(1, int(w * scale)), max(1, int(h * scale)))
        )

    @staticmethod
    def _star_points(cx, cy, r):
        points = []
        for i in range(10):
            angle = math.radians(i * 36 - 90)
            dist  = r if i % 2 == 0 else r * 0.45
            points.append((cx + dist * math.cos(angle), cy + dist * math.sin(angle)))
        return points

    @staticmethod
    def _wrap_lines(text, font, max_width):
        words, lines, current = text.split(), [], ""
        for word in words:
            test = word if not current else f"{current} {word}"
            if font.size(test)[0] <= max_width:
                current = test
            else:
                lines.append(current)
                current = word
        if current:
            lines.append(current)
        return lines

    # ── common drawing ────────────────────────────────────────────────────────

    def _draw_feedback(self, screen, timer):
        if self.feedback_timer <= 0:
            return
        float_offset = math.sin(timer * 10) * 4
        text   = self.font_feedback.render(self.feedback_text, True, self.feedback_color)
        shadow = self.font_feedback.render(self.feedback_text, True, BLACK)
        x = 400 - text.get_width() // 2
        y = 150 - float_offset
        screen.blit(shadow, (x + 3, y + 3))
        screen.blit(text, (x, y))

    def _draw_back_button(self, screen, rect):
        """standard amber back button"""
        pygame.draw.rect(screen, (180, 140, 80), rect, border_radius=10)
        pygame.draw.rect(screen, (120,  80, 40), rect, 2, border_radius=10)
        label = self.font_text.render("< BACK", True, WHITE)
        screen.blit(
            label,
            (rect.centerx - label.get_width() // 2,
             rect.centery  - label.get_height() // 2),
        )

    def _draw_results(self, screen, title_text, score, stars,
                      overlay_color, card_bg, card_border):
        overlay = pygame.Surface((800, 600), pygame.SRCALPHA)
        overlay.fill(overlay_color)
        screen.blit(overlay, (0, 0))

        card = pygame.Surface((520, 252), pygame.SRCALPHA)
        pygame.draw.rect(card, card_bg,     card.get_rect(), border_radius=28)
        pygame.draw.rect(card, card_border, card.get_rect(), 3, border_radius=28)
        screen.blit(card, (140, 154))

        for surf, y in (
            (self.font_title.render(title_text, True, WHITE), 192),
            (self.font_text.render(f"Score: {score} ¤ Stars: {stars}", True, WHITE), 244),
            (self.font_small.render("Click or press any key to return.", True, WHITE), 338),
        ):
            screen.blit(surf, (400 - surf.get_width() // 2, y))

        for i in range(3):
            color = YELLOW if i < stars else (96, 96, 96)
            pygame.draw.polygon(screen, color, self._star_points(330 + i * 60, 298, 18))
