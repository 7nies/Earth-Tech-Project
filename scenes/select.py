import pygame

from core.base_scene import BaseScene
from core.game_state import GameState
from utils.constants import SCREEN_W, SCREEN_H


TITLE_FONT = "assets/fonts/Jacquard12-Regular.ttf"
BODY_FONT = "assets/fonts/Jersey15-Regular.ttf"


def load_font(path, size):
    try:
        return pygame.font.Font(path, size)
    except (FileNotFoundError, OSError):
        return pygame.font.Font(None, size)


WORLD_ORDER = ("city", "forest", "ocean")

WORLD_INFO = {
    "city": {
        "name": "City",
        "subtitle": "Clean streets, bright homes.",
        "pos": (118, 255),
        "rect": pygame.Rect(28, 150, 260, 245),
    },
    "forest": {
        "name": "Forest",
        "subtitle": "Plant seeds and grow trees.",
        "pos": (500, 160),
        "rect": pygame.Rect(278, 18, 350, 315),
    },
    "ocean": {
        "name": "Ocean",
        "subtitle": "Protect fish and blue water.",
        "pos": (610, 410),
        "rect": pygame.Rect(430, 310, 350, 250),
    },
}

LEVEL_POSITIONS = {
    "city": [(180, 270), (270, 270), (270, 346)],
    "forest": [(509, 131), (509, 241), (592, 241)],
    "ocean": [(548, 400), (654, 404), (684, 484)],
}

NODE_SIZE = (50, 44)
NODE_HOVER_SCALE = 1.08
NODE_HIT_RADIUS = 36

SOFT_BROWN = (104, 70, 36)
DARK_TEXT = (74, 52, 31)
MUTED_TEXT = (95, 84, 62)


class WorldSelectScene(BaseScene):
    def __init__(self, game):
        super().__init__(game)

        self.background = self._load_image(
            "assets/images/bg_level.png",
            (SCREEN_W, SCREEN_H),
            fallback_color=(133, 203, 108),
        )

        self.images = {
            "node_locked": self._load_image("assets/images/map_node_locked.png", NODE_SIZE, (142, 142, 142)),
            "node_selected": self._load_image("assets/images/map_node_selected.png", NODE_SIZE, (255, 235, 112)),
            "flag": self._load_image("assets/images/map_flag.png", (36, 42), (235, 70, 62)),
            "sign": self._load_image("assets/images/map_sign.png", (250, 250), (196, 133, 70)),
            "star": self._load_image("assets/images/map_star.png", (18, 18), (255, 218, 54)),
        }

        self.font_title = load_font(TITLE_FONT, 34)
        self.font_world = load_font(TITLE_FONT, 31)
        self.font_ui = load_font(BODY_FONT, 24)
        self.font_small = load_font(BODY_FONT, 20)
        self.font_sign_title = load_font(TITLE_FONT, 24)
        self.font_sign_text = load_font(BODY_FONT, 16)
        self.font_button = load_font(BODY_FONT, 24)

        self.timer = 0.0
        self.hovered_world = None
        self.hovered_level = None
        self.selected_world = "city"

        self.back_button = pygame.Rect(SCREEN_W - 146, 24, 112, 42)
        self.on_back = None
        self.on_level_start = None

    def _load_image(self, path, size=None, fallback_color=(220, 190, 110)):
        try:
            image = pygame.image.load(path).convert_alpha()
        except (FileNotFoundError, OSError, pygame.error):
            image = pygame.Surface(size or (48, 48), pygame.SRCALPHA)
            pygame.draw.ellipse(image, fallback_color, image.get_rect())
            pygame.draw.ellipse(image, (255, 255, 255, 120), image.get_rect(), 3)

        if size:
            image = pygame.transform.smoothscale(image, size)
        return image

    def _draw_centered_image(self, screen, image, center, shadow=True):
        rect = image.get_rect(center=(int(center[0]), int(center[1])))
        if shadow:
            shadow_surf = pygame.Surface((rect.width + 10, rect.height + 8), pygame.SRCALPHA)
            shadow_rect = pygame.Rect(5, 4, rect.width, rect.height)
            pygame.draw.ellipse(shadow_surf, (0, 0, 0, 45), shadow_rect)
            screen.blit(shadow_surf, (rect.x - 5, rect.bottom - shadow_surf.get_height() + 8))
        screen.blit(image, rect)
        return rect

    def _world_at(self, pos):
        for world, data in WORLD_INFO.items():
            if data["rect"].collidepoint(pos):
                return world
        return None

    def _level_at(self, pos):
        mouse = pygame.Vector2(pos)
        for world, positions in LEVEL_POSITIONS.items():
            for level, node_pos in enumerate(positions, start=1):
                if mouse.distance_to(node_pos) <= NODE_HIT_RADIUS:
                    return world, level
        return None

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
                if self.on_back:
                    self.on_back()
                return

            hit_level = self._level_at(event.pos)
            if hit_level:
                world, level = hit_level
                self.selected_world = world
                if GameState.get().is_level_unlocked(world, level) and self.on_level_start:
                    self.on_level_start(world, level)
                return

            hit_world = self._world_at(event.pos)
            if hit_world:
                self.selected_world = hit_world
                return

        if event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
            if self.on_back:
                self.on_back()

    def update(self, dt):
        self.timer += dt

    def draw(self, screen):
        screen.blit(self.background, (0, 0))

        warm_overlay = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        warm_overlay.fill((255, 242, 190, 18))
        screen.blit(warm_overlay, (0, 0))

        self._draw_level_nodes(screen)
        self._draw_top_ui(screen)
        self._draw_back_button_clean(screen)
        self._draw_world_sign(screen)

    def _draw_soft_background(self, screen):
        pygame.draw.rect(screen, (93, 181, 104), (0, 470, SCREEN_W, 130))
        pygame.draw.ellipse(screen, (112, 198, 112), (-80, 430, 310, 130))
        pygame.draw.ellipse(screen, (97, 187, 118), (215, 436, 340, 120))
        pygame.draw.ellipse(screen, (106, 194, 110), (520, 424, 340, 140))

    def _draw_path(self, screen):
        pass

    def _draw_world_nodes(self, screen):
        pass

    def _draw_level_nodes(self, screen):
        state = GameState.get()

        for world, positions in LEVEL_POSITIONS.items():
            for level, pos in enumerate(positions, start=1):
                unlocked = state.is_level_unlocked(world, level)
                stars = state.get_level_stars(world, level)
                completed = state.levels_completed.get(world, 0) >= level
                x, y = pos
                hovered = self.hovered_level == (world, level)

                node_image = self.images["node_selected"] if unlocked else self.images["node_locked"]
                if hovered and unlocked:
                    width = int(node_image.get_width() * NODE_HOVER_SCALE)
                    height = int(node_image.get_height() * NODE_HOVER_SCALE)
                    node_image = pygame.transform.smoothscale(node_image, (width, height))

                self._draw_centered_image(screen, node_image, (x, y), shadow=False)

                if completed:
                    self._draw_centered_image(screen, self.images["flag"], (x + 22, y - 28), shadow=True)

                if stars > 0:
                    total_width = stars * 16 - 4
                    start_x = x - total_width // 2
                    for star_index in range(stars):
                        star = pygame.transform.smoothscale(self.images["star"], (14, 14))
                        screen.blit(star, (start_x + star_index * 16, y + 29))

    def _draw_top_ui(self, screen):
        state = GameState.get()
        worlds_unlocked = sum(1 for world in WORLD_ORDER if state.is_world_unlocked(world))

        rect = pygame.Rect(24, 22, 228, 70)
        pygame.draw.rect(screen, (0, 0, 0, 42), rect.move(4, 5), border_radius=16)
        pygame.draw.rect(screen, (255, 248, 220), rect, border_radius=16)
        pygame.draw.rect(screen, (176, 128, 66), rect, 3, border_radius=16)

        title = self.font_ui.render("World Map", True, DARK_TEXT)
        progress = self.font_small.render(f"Worlds unlocked: {worlds_unlocked}/3", True, MUTED_TEXT)
        screen.blit(title, (rect.x + 18, rect.y + 10))
        screen.blit(progress, (rect.x + 18, rect.y + 40))

    def _draw_world_sign(self, screen):
        state = GameState.get()
        data = WORLD_INFO[self.selected_world]
        completed = state.levels_completed.get(self.selected_world, 0)
        stars = sum(state.get_level_stars(self.selected_world, level) for level in range(1, 4))

        sign = self.images["sign"]
        rect = self._draw_centered_image(screen, sign, (SCREEN_W // 2, SCREEN_H - 125), shadow=True)

        title = self.font_sign_title.render(data["name"], True, (20, 20, 20))
        subtitle = self.font_sign_text.render(data["subtitle"], True, (20, 20, 20))
        progress = self.font_sign_text.render(f"Levels {completed}/3   Stars {stars}/9", True, (20, 20, 20))

        screen.blit(title, (rect.centerx - title.get_width() // 2, rect.y + 66))
        screen.blit(subtitle, (rect.centerx - subtitle.get_width() // 2, rect.y + 101))
        screen.blit(progress, (rect.centerx - progress.get_width() // 2, rect.y + 124))

    def _draw_back_button_clean(self, screen):
        hovered = self.back_button.collidepoint(pygame.mouse.get_pos())
        rect = self.back_button.move(0, -2 if hovered else 0)

        pygame.draw.rect(screen, (0, 0, 0, 38), rect.move(4, 5), border_radius=16)
        pygame.draw.rect(screen, (255, 244, 188), rect, border_radius=16)
        pygame.draw.rect(screen, (181, 127, 59), rect, 3, border_radius=16)

        label = self.font_button.render("MENU", True, SOFT_BROWN)
        screen.blit(label, (rect.centerx - label.get_width() // 2, rect.centery - label.get_height() // 2))
