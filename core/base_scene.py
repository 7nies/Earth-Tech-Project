import pygame
import math
from utils.constants import WHITE, BLACK, YELLOW

BODY_FONT = "assets/fonts/PixelifySans-Regular.ttf"

class BaseScene:
    def __init__(self, game):
        self.game = game
        
        # Centralized Font Loading (Saves Memory!)
        self.font_title = pygame.font.Font(BODY_FONT, 28)
        self.font_text = pygame.font.Font(BODY_FONT, 18)
        self.font_small = pygame.font.Font(BODY_FONT, 15)
        self.font_feedback = pygame.font.Font(BODY_FONT, 22)
        
        # Centralized Feedback Variables
        self.feedback_text = ""
        self.feedback_color = WHITE
        self.feedback_timer = 0.0

    def handle_event(self, event): pass
    def update(self, dt): pass
    def draw(self, screen): pass

    # --- SHARED UTILITIES ---
    def _fit_sprite(self, image, max_size):
        width, height = image.get_size()
        scale = min(max_size[0] / width, max_size[1] / height)
        return pygame.transform.smoothscale(
            image,
            (max(1, int(width * scale)), max(1, int(height * scale)))
        )

    def _star_points(self, cx, cy, r):
        points = []
        for i in range(10):
            angle = math.radians(i * 36 - 90)
            dist = r if i % 2 == 0 else r * 0.45
            points.append((cx + dist * math.cos(angle), cy + dist * math.sin(angle)))
        return points

    # --- SHARED DRAWING ---
    def _draw_feedback(self, screen, timer):
        if self.feedback_timer <= 0: return
        float_offset = math.sin(timer * 10) * 4
        text = self.font_feedback.render(self.feedback_text, True, self.feedback_color)
        shadow = self.font_feedback.render(self.feedback_text, True, BLACK)
        x = 400 - text.get_width() // 2
        y = 150 - float_offset
        screen.blit(shadow, (x + 3, y + 3))
        screen.blit(text, (x, y))

    def _draw_results(self, screen, title_text, score, stars, overlay_color, card_bg, card_border):
        # Universal Results Card with customizable colors for each biome
        overlay = pygame.Surface((800, 600), pygame.SRCALPHA)
        overlay.fill(overlay_color)
        screen.blit(overlay, (0, 0))

        card = pygame.Surface((520, 252), pygame.SRCALPHA)
        pygame.draw.rect(card, card_bg, card.get_rect(), border_radius=28)
        pygame.draw.rect(card, card_border, card.get_rect(), 3, border_radius=28)
        screen.blit(card, (140, 154))

        result_title = self.font_title.render(title_text, True, WHITE)
        result_score = self.font_text.render(f"Score: {score}   Stars: {stars}", True, WHITE)
        cont_text = self.font_small.render("Click or press any key to return.", True, WHITE)

        screen.blit(result_title, (400 - result_title.get_width() // 2, 192))
        screen.blit(result_score, (400 - result_score.get_width() // 2, 244))
        
        for star_index in range(3):
            color = YELLOW if star_index < stars else (96, 96, 96)
            cx = 330 + star_index * 60
            pygame.draw.polygon(screen, color, self._star_points(cx, 298, 18))
            
        screen.blit(cont_text, (400 - cont_text.get_width() // 2, 338))