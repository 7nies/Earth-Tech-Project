import math

import pygame

from core.base_scene import BaseScene
from core.game_state import GameState


SCREEN_W = 800
SCREEN_H = 600
BODY_FONT = "assets/fonts/PixelifySans-Regular.ttf"

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
YELLOW = (255, 220, 50)

WORLD_INFO = {
    "city": {
        "color": (197, 192, 227),
        "label": "CITY",
        "subtitle": "Catch the trash and tidy the streets.",
        "pos": (160, 308),
    },
    "forest": {
        "color": (98, 181, 106),
        "label": "FOREST",
        "subtitle": "Grow the path back to life with seeds.",
        "pos": (402, 228),
    },
    "ocean": {
        "color": (82, 168, 230),
        "label": "OCEAN",
        "subtitle": "Clean the water and protect the fish.",
        "pos": (640, 316),
    },
}

LEVEL_POSITIONS = {
    "city": [(96, 436), (160, 498), (234, 436)],
    "forest": [(324, 360), (402, 414), (480, 360)],
    "ocean": [(556, 444), (640, 498), (724, 444)],
}

PATH_POINTS = [
    WORLD_INFO["city"]["pos"],
    LEVEL_POSITIONS["city"][0],
    LEVEL_POSITIONS["city"][1],
    LEVEL_POSITIONS["city"][2],
    WORLD_INFO["forest"]["pos"],
    LEVEL_POSITIONS["forest"][0],
    LEVEL_POSITIONS["forest"][1],
    LEVEL_POSITIONS["forest"][2],
    WORLD_INFO["ocean"]["pos"],
    LEVEL_POSITIONS["ocean"][0],
    LEVEL_POSITIONS["ocean"][1],
    LEVEL_POSITIONS["ocean"][2],
]


class WorldSelectScene(BaseScene):
    def __init__(self, game):
        super().__init__(game)
        self.background = pygame.transform.scale(
            pygame.image.load("assets/images/bg_sky.png").convert(),
            (SCREEN_W, SCREEN_H)
        )
        self.font_title = pygame.font.Font(BODY_FONT, 32)
        self.font_world = pygame.font.Font(BODY_FONT, 24)
        self.font_text = pygame.font.Font(BODY_FONT, 18)
        self.font_small = pygame.font.Font(BODY_FONT, 15)
        self.timer = 0.0
        self.hovered_world = None
        self.hovered_level = None
        self.selected_world = "city"
        self.back_button = pygame.Rect(20, 18, 110, 40)
        self.on_back = None
        self.on_level_start = None

    def _is_world_unlocked(self, world):
        return GameState.get().is_world_unlocked(world)

    def _is_level_unlocked(self, world, level):
        return GameState.get().is_level_unlocked(world, level)

    def _star_points(self, cx, cy, r):
        points = []
        for i in range(10):
            angle = math.radians(i * 36 - 90)
            dist = r if i % 2 == 0 else r * 0.45
            points.append((cx + dist * math.cos(angle), cy + dist * math.sin(angle)))
        return points

    def _wrap_lines(self, text, font, max_width):
        words = text.split()
        lines = []
        current = ""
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

    def _draw_hills(self, screen):
        pygame.draw.ellipse(screen, (172, 218, 123), (-80, 390, 280, 170))
        pygame.draw.ellipse(screen, (158, 210, 114), (100, 328, 320, 205))
        pygame.draw.ellipse(screen, (143, 203, 120), (340, 350, 280, 180))
        pygame.draw.ellipse(screen, (162, 214, 139), (530, 318, 300, 210))
        pygame.draw.ellipse(screen, (124, 185, 102), (-30, 485, 860, 180))
        for x, y, w, h, color in (
            (32, 180, 66, 180, (191, 226, 166)),
            (116, 148, 58, 210, (205, 230, 176)),
            (244, 190, 72, 170, (185, 220, 160)),
            (640, 152, 70, 180, (205, 228, 174)),
        ):
            pygame.draw.ellipse(screen, color, (x, y, w, h))

    def _draw_path(self, screen):
        for start, end in zip(PATH_POINTS, PATH_POINTS[1:]):
            pygame.draw.line(screen, (128, 94, 44), start, end, 18)
            pygame.draw.line(screen, (198, 158, 86), start, end, 12)

    def _draw_world_nodes(self, screen):
        for world, data in WORLD_INFO.items():
            unlocked = self._is_world_unlocked(world)
            color = data["color"] if unlocked else (155, 158, 164)
            pulse = int(3 * math.sin(self.timer * 2.2 + list(WORLD_INFO).index(world))) if unlocked else 0
            x, y = data["pos"]
            radius = 50 if self.selected_world == world else 44

            pygame.draw.circle(screen, (0, 0, 0, 50), (x + 6, y + pulse + 7), radius)
            pygame.draw.circle(screen, color, (x, y + pulse), radius)
            pygame.draw.circle(screen, BLACK, (x, y + pulse), radius, 3)

            label = self.font_world.render(data["label"], True, WHITE if unlocked else (80, 80, 80))
            screen.blit(label, (x - label.get_width() // 2, y + pulse - label.get_height() // 2))

            if not unlocked:
                lock = self.font_text.render("LOCKED", True, (66, 66, 66))
                screen.blit(lock, (x - lock.get_width() // 2, y + pulse + 26))

    def _draw_level_nodes(self, screen):
        state = GameState.get()
        for world, positions in LEVEL_POSITIONS.items():
            for index, position in enumerate(positions, start=1):
                unlocked = self._is_level_unlocked(world, index)
                world_unlocked = self._is_world_unlocked(world)
                hovered = self.hovered_level == (world, index)
                radius = 22 if hovered and unlocked else 20
                color = WORLD_INFO[world]["color"] if unlocked else (167, 170, 177)
                outline = YELLOW if hovered and unlocked else BLACK

                pygame.draw.circle(screen, (0, 0, 0, 40), (position[0] + 3, position[1] + 4), radius)
                pygame.draw.circle(screen, color, position, radius)
                pygame.draw.circle(screen, outline, position, radius, 3)

                text = self.font_text.render(str(index), True, WHITE if unlocked else (92, 92, 92))
                screen.blit(text, (position[0] - text.get_width() // 2, position[1] - text.get_height() // 2 - 1))

                stars = state.get_level_stars(world, index)
                if world_unlocked:
                    for star_index in range(3):
                        star_color = YELLOW if star_index < stars else (220, 220, 220)
                        pygame.draw.polygon(screen, star_color, self._star_points(position[0] - 14 + star_index * 14, position[1] + 30, 4))

    def _draw_foreground(self, screen):
        pygame.draw.ellipse(screen, (98, 168, 79), (-60, 522, 260, 120))
        pygame.draw.ellipse(screen, (89, 157, 74), (188, 530, 260, 110))
        pygame.draw.ellipse(screen, (84, 150, 82), (512, 526, 320, 120))
        for x in range(10, SCREEN_W, 72):
            pygame.draw.circle(screen, (248, 230, 255), (x + 12, 540 + (x // 72 % 3) * 4), 4)
            pygame.draw.circle(screen, (255, 242, 190), (x + 28, 548 + (x // 72 % 2) * 5), 4)
            pygame.draw.circle(screen, (208, 235, 255), (x + 40, 536 + (x // 72 % 4) * 3), 4)

    def _world_at_position(self, position):
        for world, data in WORLD_INFO.items():
            if pygame.Vector2(position).distance_to(data["pos"]) <= 50:
                return world
        return None

    def _level_at_position(self, position):
        for world, positions in LEVEL_POSITIONS.items():
            for index, node_pos in enumerate(positions, start=1):
                if pygame.Vector2(position).distance_to(node_pos) <= 22:
                    return world, index
        return None

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.hovered_world = self._world_at_position(event.pos)
            self.hovered_level = self._level_at_position(event.pos)
            if self.hovered_world:
                self.selected_world = self.hovered_world
            elif self.hovered_level:
                self.selected_world = self.hovered_level[0]

        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.back_button.collidepoint(event.pos):
                if self.on_back:
                    self.on_back()
                return

            world_hit = self._world_at_position(event.pos)
            if world_hit:
                self.selected_world = world_hit
                return

            level_hit = self._level_at_position(event.pos)
            if level_hit:
                world, level = level_hit
                self.selected_world = world
                if self._is_level_unlocked(world, level) and self.on_level_start:
                    self.on_level_start(world, level)

        if event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
            if self.on_back:
                self.on_back()

    def update(self, dt):
        self.timer += dt

    def draw(self, screen):
        screen.blit(self.background, (0, 0))

        haze = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        haze.fill((248, 252, 244, 96))
        screen.blit(haze, (0, 0))

        self._draw_hills(screen)
        self._draw_path(screen)
        self._draw_world_nodes(screen)
        self._draw_level_nodes(screen)
        self._draw_foreground(screen)
        self._draw_header(screen)
        self._draw_info_card(screen)
        self._draw_back_button(screen)

    def _draw_header(self, screen):
        title = self.font_title.render("World Map", True, (101, 63, 22))
        subtitle = self.font_text.render("Finish levels 1 and 2 in a biome to unlock the next one.", True, (55, 70, 62))
        screen.blit(title, (SCREEN_W // 2 - title.get_width() // 2, 20))
        screen.blit(subtitle, (SCREEN_W // 2 - subtitle.get_width() // 2, 64))

    def _draw_info_card(self, screen):
        data = WORLD_INFO[self.selected_world]
        state = GameState.get()
        unlocked = self._is_world_unlocked(self.selected_world)
        completed = state.levels_completed.get(self.selected_world, 0)
        panel_rect = pygame.Rect(18, 102, 286, 176)
        panel = pygame.Surface(panel_rect.size, pygame.SRCALPHA)
        pygame.draw.rect(panel, (28, 41, 35, 174), panel.get_rect(), border_radius=18)
        pygame.draw.rect(panel, (222, 240, 219, 130), panel.get_rect(), 2, border_radius=18)
        screen.blit(panel, panel_rect.topleft)

        title = self.font_world.render(data["label"], True, WHITE)
        status = "Unlocked" if unlocked else "Locked"
        status_color = data["color"] if unlocked else (221, 189, 189)
        progress_text = f"Levels cleared: {completed} / 3"
        unlock_hint = "Next biome opens after level 2." if unlocked else "Finish the previous biome first."
        best_stars = sum(state.get_level_stars(self.selected_world, level) for level in range(1, 4))

        screen.blit(title, (panel_rect.x + 18, panel_rect.y + 12))

        for line_index, line in enumerate(self._wrap_lines(data["subtitle"], self.font_text, 250)):
            desc = self.font_text.render(line, True, WHITE)
            screen.blit(desc, (panel_rect.x + 18, panel_rect.y + 48 + line_index * 20))

        screen.blit(self.font_text.render(status, True, status_color), (panel_rect.x + 18, panel_rect.y + 96))
        screen.blit(self.font_small.render(progress_text, True, WHITE), (panel_rect.x + 18, panel_rect.y + 120))
        screen.blit(self.font_small.render(f"Stars earned: {best_stars} / 9", True, WHITE), (panel_rect.x + 18, panel_rect.y + 138))
        screen.blit(self.font_small.render(unlock_hint, True, WHITE), (panel_rect.x + 18, panel_rect.y + 154))

    def _draw_back_button(self, screen):
        pygame.draw.rect(screen, (180, 140, 80), self.back_button, border_radius=10)
        pygame.draw.rect(screen, (120, 80, 40), self.back_button, 2, border_radius=10)
        label = self.font_text.render("< BACK", True, WHITE)
        screen.blit(label, (self.back_button.centerx - label.get_width() // 2, self.back_button.centery - label.get_height() // 2))
