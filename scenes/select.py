import math
import pygame
from core.base_scene import BaseScene
from core.game_state import GameState
from utils.constants import SCREEN_W, SCREEN_H, BODY_FONT, WHITE, BLACK, YELLOW


WORLD_INFO = {
    "city":   {"color": (197, 192, 227), "label": "CITY",
                "subtitle": "Catch the trash and tidy the streets.", "pos": (160, 308)},
    "forest": {"color": (98,  181, 106), "label": "FOREST",
                "subtitle": "Grow the path back to life with seeds.",  "pos": (402, 228)},
    "ocean":  {"color": (82,  168, 230), "label": "OCEAN",
                "subtitle": "Clean the water and protect the fish.",   "pos": (640, 316)},
}

LEVEL_POSITIONS = {
    "city":   [(96, 436),  (160, 498), (234, 436)],
    "forest": [(324, 360), (402, 414), (480, 360)],
    "ocean":  [(556, 444), (640, 498), (724, 444)],
}

PATH_POINTS = [
    pt
    for world in ("city", "forest", "ocean")
    for pt in [WORLD_INFO[world]["pos"]] + LEVEL_POSITIONS[world]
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

        self.timer         = 0.0
        self.hovered_world = None
        self.hovered_level = None
        self.selected_world = "city"
        self.back_button   = pygame.Rect(20, 18, 110, 40)
        self.on_back       = None
        self.on_level_start = None

        self.background = pygame.transform.scale(pygame.image.load("assets/images/bg_level.png").convert(), (SCREEN_W, SCREEN_H))

    # ── helpers ───────────────────────────────────────────────────────────────

    def _world_at(self, pos):
        for world, data in WORLD_INFO.items():
            if pygame.Vector2(pos).distance_to(data["pos"]) <= 50:
                return world
        return None

    def _level_at(self, pos):
        for world, positions in LEVEL_POSITIONS.items():
            for idx, node_pos in enumerate(positions, start=1):
                if pygame.Vector2(pos).distance_to(node_pos) <= 22:
                    return world, idx
        return None

    # ── events / update ───────────────────────────────────────────────────────

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.hovered_world = self._world_at(event.pos)
            self.hovered_level = self._level_at(event.pos)
            if self.hovered_world:
                self.selected_world = self.hovered_world
            elif self.hovered_level:
                self.selected_world = self.hovered_level[0]

        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.back_button.collidepoint(event.pos):
                self.on_back and self.on_back()
                return
            hit = self._world_at(event.pos)
            if hit:
                self.selected_world = hit
                return
            hit = self._level_at(event.pos)
            if hit:
                world, level = hit
                self.selected_world = world
                if GameState.get().is_level_unlocked(world, level) and self.on_level_start:
                    self.on_level_start(world, level)

        if event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
            self.on_back and self.on_back()

    def update(self, dt):
        self.timer += dt


    # ── drawing ───────────────────────────────────────────────────────────────
    
    def draw(self, screen):
        screen.blit(self.background, (0, 0))
        haze = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        haze.fill((248, 252, 244, 96))
        screen.blit(haze, (0, 0))

        self._draw_path(screen)
        self._draw_world_nodes(screen)
        self._draw_level_nodes(screen)
        self._draw_header(screen)
        self._draw_info_card(screen)
        self._draw_back_button(screen, self.back_button)

    def _draw_path(self, screen):
        for start, end in zip(PATH_POINTS, PATH_POINTS[1:]):
            pygame.draw.line(screen, (128,  94, 44), start, end, 18)
            pygame.draw.line(screen, (198, 158, 86), start, end, 12)

    def _draw_world_nodes(self, screen):
        worlds = list(WORLD_INFO)
        for i, (world, data) in enumerate(WORLD_INFO.items()):
            unlocked = GameState.get().is_world_unlocked(world)
            color    = data["color"] if unlocked else (155, 158, 164)
            pulse    = int(3 * math.sin(self.timer * 2.2 + i)) if unlocked else 0
            x, y     = data["pos"]
            radius   = 50 if self.selected_world == world else 44

            pygame.draw.circle(screen, (0, 0, 0, 50), (x + 6, y + pulse + 7), radius)
            pygame.draw.circle(screen, color,          (x, y + pulse),          radius)
            pygame.draw.circle(screen, BLACK,          (x, y + pulse),          radius, 3)

            label = self.font_world.render(data["label"], True, WHITE if unlocked else (80, 80, 80))
            screen.blit(label, (x - label.get_width() // 2, y + pulse - label.get_height() // 2))

            if not unlocked:
                lock = self.font_text.render("LOCKED", True, (8, 8, 8))
                screen.blit(lock, (x - lock.get_width() // 2, y + pulse + 10))

    def _draw_level_nodes(self, screen):
        state = GameState.get()
        for world, positions in LEVEL_POSITIONS.items():
            for idx, pos in enumerate(positions, start=1):
                unlocked        = state.is_level_unlocked(world, idx)
                world_unlocked  = state.is_world_unlocked(world)
                hovered         = self.hovered_level == (world, idx)
                radius          = 22 if hovered and unlocked else 20
                color           = WORLD_INFO[world]["color"] if unlocked else (167, 170, 177)
                outline         = YELLOW if hovered and unlocked else BLACK

                pygame.draw.circle(screen, (0, 0, 0, 40), (pos[0] + 3, pos[1] + 4), radius)
                pygame.draw.circle(screen, color,           pos,                      radius)
                pygame.draw.circle(screen, outline,         pos,                      radius, 3)

                num = self.font_text.render(str(idx), True, WHITE if unlocked else (92, 92, 92))
                screen.blit(num, (pos[0] - num.get_width() // 2, pos[1] - num.get_height() // 2 - 1))

                if world_unlocked:
                    stars = state.get_level_stars(world, idx)
                    for si in range(3):
                        star_color = YELLOW if si < stars else (220, 220, 220)
                        pygame.draw.polygon(screen, star_color,
                                            self._star_points(pos[0] - 14 + si * 14, pos[1] + 30, 4))

    def _draw_foreground(self, screen):
        for args in (
            ((98,  168,  79), (-60, 522, 260, 120)),
            ((89,  157,  74), (188, 530, 260, 110)),
            ((84,  150,  82), (512, 526, 320, 120)),
        ):
            pygame.draw.ellipse(screen, *args)
        for x in range(10, SCREEN_W, 72):
            b = x // 72
            pygame.draw.circle(screen, (248, 230, 255), (x + 12, 540 + (b % 3) * 4), 4)
            pygame.draw.circle(screen, (255, 242, 190), (x + 28, 548 + (b % 2) * 5), 4)
            pygame.draw.circle(screen, (208, 235, 255), (x + 40, 536 + (b % 4) * 3), 4)

    def _draw_header(self, screen):
        title    = self.font_title.render("World Map", True, (101, 63, 22))
        subtitle = self.font_text.render(
            "Finish levels 1 and 2 in a biome to unlock the next one.", True, (55, 70, 62)
        )
        for surf, y in ((title, 20), (subtitle, 64)):
            screen.blit(surf, (SCREEN_W // 2 - surf.get_width() // 2, y))

    def _draw_info_card(self, screen):
        data       = WORLD_INFO[self.selected_world]
        state      = GameState.get()
        unlocked   = state.is_world_unlocked(self.selected_world)
        completed  = state.levels_completed.get(self.selected_world, 0)
        best_stars = sum(state.get_level_stars(self.selected_world, l) for l in range(1, 4))

        # Bright, cheerful card — white background with a coloured border
        rect       = pygame.Rect(18, 102, 268, 158)
        border_col = data["color"] if unlocked else (190, 190, 190)
        panel      = pygame.Surface(rect.size, pygame.SRCALPHA)
        pygame.draw.rect(panel, (255, 255, 255, 220), panel.get_rect(), border_radius=20)
        pygame.draw.rect(panel, (*border_col, 255),   panel.get_rect(), width=4, border_radius=20)
        screen.blit(panel, rect.topleft)

        dark = (50, 40, 30)

        # World name
        screen.blit(self.font_world.render(data["label"], True, border_col),
                    (rect.x + 16, rect.y + 10))

        # Short subtitle (wrapped)
        for i, line in enumerate(self._wrap_lines(data["subtitle"], self.font_text, 236)):
            screen.blit(self.font_text.render(line, True, dark),
                        (rect.x + 16, rect.y + 42 + i * 20))

        # Stars row
        star_y = rect.y + 96
        screen.blit(self.font_small.render("Stars:", True, dark), (rect.x + 16, star_y))
        for si in range(9):
            color = YELLOW if si < best_stars else (210, 210, 210)
            pygame.draw.polygon(screen, color,
                                self._star_points(rect.x + 80 + si * 18, star_y + 7, 6))

        # Levels cleared
        screen.blit(
            self.font_small.render(f"Levels: {completed} / 3", True, dark),
            (rect.x + 16, rect.y + 118),
        )

        # Lock / unlock badge
        badge_text  = "Unlocked!" if unlocked else "Locked"
        badge_color = (60, 160, 80) if unlocked else (180, 80, 80)
        screen.blit(self.font_small.render(badge_text, True, badge_color),
                    (rect.x + 16, rect.y + 136))
