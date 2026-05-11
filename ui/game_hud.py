import math
import pygame

WHITE = (255, 255, 255)

class GameHUD:
    def __init__(self, font_title, font_text, font_small, heart_image):
        self.font_title = font_title
        self.font_text = font_text
        self.font_small = font_small
        self.heart_image = heart_image

    def draw(self, screen, timer, title, score, objective, hint, lives, accent_color, progress):
        float_y = math.sin(timer * 2.2) * 2

        # DYNAMIC WIDTH: Find the widest piece of text
        title_w = self.font_title.size(title)[0]
        obj_w = self.font_text.size(objective)[0]
        hint_w = self.font_small.size(hint)[0]
        
        # Calculate space for hearts (2px spacing instead of 6px)
        heart_w = self.heart_image.get_width()
        total_heart_width = (heart_w * lives) + (2 * lives) 
        
        # Panel adapts to whatever is widest
        max_text_width = max(title_w, obj_w, hint_w)
        panel_width = max(340, max_text_width + total_heart_width + 40)
        panel_height = 130

        panel = pygame.Surface((panel_width, panel_height), pygame.SRCALPHA)

        # Backgrounds
        shadow = pygame.Surface((panel_width, panel_height), pygame.SRCALPHA)
        pygame.draw.rect(shadow, (0,0,0,55), (6, 6, panel_width-10, panel_height-10), border_radius=24)
        panel.blit(shadow, (0,0))

        pygame.draw.rect(panel, (15,20,28,190), (0, 0, panel_width-10, panel_height-10), border_radius=24)
        pygame.draw.rect(panel, accent_color, (0, 0, panel_width-10, panel_height-10), width=3, border_radius=24)
        pygame.draw.rect(panel, (255,255,255,18), (12, 10, panel_width-34, 18), border_radius=10)

        # Render Text
        panel.blit(self.font_title.render(title, True, WHITE), (18, 14))
        panel.blit(self.font_text.render(f"Score: {score}", True, WHITE), (18, 52))
        panel.blit(self.font_text.render(objective, True, WHITE), (18, 76))
        panel.blit(self.font_small.render(hint, True, (220,230,240)), (18, 100))

        # SAFE HEART DRAWING (Anchored to the right side)
        heart_start_x = panel_width - total_heart_width - 25 
        for i in range(lives):
            x = heart_start_x + i * (heart_w + 2)
            panel.blit(self.heart_image, (x, 58))

        # Progress Bar
        bar_width = panel_width - 170
        progress_bg = pygame.Rect(18, 108, bar_width, 8)
        progress_fill = pygame.Rect(18, 108, int(bar_width * progress), 8)

        pygame.draw.rect(panel, (40,45,52), progress_bg, border_radius=8)
        pygame.draw.rect(panel, accent_color, progress_fill, border_radius=8)

        screen.blit(panel, (20, 18 + float_y))