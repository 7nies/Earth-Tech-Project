# ui/game_hud.py

import math
import pygame

WHITE = (255,255,255)
BLACK = (0,0,0)


class GameHUD:
    def __init__(self, font_title, font_text, font_small, heart_image):
        self.font_title = font_title
        self.font_text = font_text
        self.font_small = font_small
        self.heart_image = heart_image

    def draw(
        self,
        screen,
        timer,
        title,
        score,
        objective,
        hint,
        lives,
        accent_color,
        progress,
    ):
        float_y = math.sin(timer * 2.2) * 2

        panel = pygame.Surface((340, 130), pygame.SRCALPHA)

        shadow = pygame.Surface((340, 130), pygame.SRCALPHA)
        pygame.draw.rect(
            shadow,
            (0,0,0,55),
            (6,6,330,120),
            border_radius=24
        )
        panel.blit(shadow, (0,0))

        pygame.draw.rect(
            panel,
            (15,20,28,190),
            (0,0,330,120),
            border_radius=24
        )

        pygame.draw.rect(
            panel,
            accent_color,
            (0,0,330,120),
            width=3,
            border_radius=24
        )

        pygame.draw.rect(
            panel,
            (255,255,255,18),
            (12,10,306,18),
            border_radius=10
        )

        title_text = self.font_title.render(title, True, WHITE)
        score_text = self.font_text.render(f"Score: {score}", True, WHITE)
        objective_text = self.font_text.render(objective, True, WHITE)
        hint_text = self.font_small.render(hint, True, (220,230,240))

        panel.blit(title_text, (18,14))
        panel.blit(score_text, (18,52))
        panel.blit(objective_text, (18,76))
        panel.blit(hint_text, (18,100))

        for i in range(lives):
            x = 220 + i * (self.heart_image.get_width() + 6)
            panel.blit(self.heart_image, (x, 58))

        progress_bg = pygame.Rect(18, 108, 170, 8)
        progress_fill = pygame.Rect(18, 108, int(170 * progress), 8)

        pygame.draw.rect(panel, (40,45,52), progress_bg, border_radius=8)
        pygame.draw.rect(panel, accent_color, progress_fill, border_radius=8)

        screen.blit(panel, (20, 18 + float_y))