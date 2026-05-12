import pygame

from core.base_scene import BaseScene


SCREEN_W = 800
SCREEN_H = 600
BODY_FONT = "assets/fonts/PixelifySans-Regular.ttf"
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GOLD = (241, 198, 90)

QUIZ_QUESTIONS = [
    {
        "prompt": "What is the best habit for a clean city?",
        "choices": ["Sort waste into the right bin", "Leave bottles on the sidewalk", "Throw paper near the drain"],
        "correct": 0,
        "fact": "Sorting waste keeps recyclables out of streets, rivers, and parks.",
    },
    {
        "prompt": "Why should we protect the ocean?",
        "choices": ["Fish and plants need clean water to live", "Trash makes beaches look brighter", "Plastic helps coral grow faster"],
        "correct": 0,
        "fact": "Cleaner water protects animals, reefs, and the people who depend on them.",
    },
    {
        "prompt": "What helps a young tree grow well?",
        "choices": ["Seeds, soil, water, and care", "Plastic bags around its roots", "Smoke from cars every day"],
        "correct": 0,
        "fact": "Young plants need healthy soil, water, and time to grow strong.",
    },
    {
        "prompt": "Which action saves energy at home?",
        "choices": ["Turn lights off when leaving a room", "Keep everything on all day", "Open the fridge for fun"],
        "correct": 0,
        "fact": "Small daily habits reduce waste and make homes more efficient.",
    },
    {
        "prompt": "What should you do with a reusable bottle?",
        "choices": ["Refill it many times", "Throw it away after one drink", "Leave it in the street"],
        "correct": 0,
        "fact": "Reusable bottles help reduce plastic waste.",
    },
    {
        "prompt": "Which transport is usually cleaner for short trips?",
        "choices": ["Walking or cycling", "Driving alone every time", "Leaving the engine running"],
        "correct": 0,
        "fact": "Walking and cycling create less pollution and keep the air cleaner.",
    },
    {
        "prompt": "What can children do to help bees and butterflies?",
        "choices": ["Plant flowers", "Pick every flower", "Spray everything with chemicals"],
        "correct": 0,
        "fact": "Flowers give pollinators food and help nature stay balanced.",
    },
    {
        "prompt": "Where should food scraps go if composting is available?",
        "choices": ["Into the compost bin", "Into the ocean", "Under the sofa"],
        "correct": 0,
        "fact": "Compost turns food scraps into rich soil for plants.",
    },
    {
        "prompt": "Why is plastic dangerous for sea animals?",
        "choices": ["They can eat it or get trapped", "It teaches them to swim", "It makes the sea healthier"],
        "correct": 0,
        "fact": "Plastic can hurt animals when they mistake it for food or become stuck in it.",
    },
    {
        "prompt": "What is one way to waste less paper?",
        "choices": ["Use both sides of a sheet", "Crumple clean paper for fun", "Print everything twice"],
        "correct": 0,
        "fact": "Using both sides of paper means fewer trees need to be cut.",
    },
]

class QuizScene(BaseScene):
    def __init__(self, game):
        super().__init__(game)
        self.background = pygame.transform.scale(
            pygame.image.load("assets/images/bg_sky.png").convert(),
            (SCREEN_W, SCREEN_H)
        )
        self.font_title = pygame.font.Font(BODY_FONT, 30)
        self.font_text = pygame.font.Font(BODY_FONT, 20)
        self.font_button = pygame.font.Font(BODY_FONT, 18)
        self.font_small = pygame.font.Font(BODY_FONT, 16)
        self.back_button = pygame.Rect(24, 22, 112, 42)
        self.next_button = pygame.Rect(564, 490, 156, 44)
        self.restart_button = pygame.Rect(326, 428, 148, 46)
        self.choice_rects = [
            pygame.Rect(88, 338 + index * 60, 624, 44)
            for index in range(3)
        ]
        self.hovered_choice = None
        self.choice_offsets = [0.0, 0.0, 0.0]
        self.choice_click_timer = [0.0, 0.0, 0.0]
        self.timer = 0.0
        self.on_back = None
        self.reset()

    def reset(self):
        self.question_index = 0
        self.score = 0
        self.selected_choice = None
        self.finished = False

    def _current_question(self):
        return QUIZ_QUESTIONS[self.question_index]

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

    def _submit_choice(self, index):
        if self.finished or self.selected_choice is not None:
            return
        self.selected_choice = index
        if index == self._current_question()["correct"]:
            self.score += 1

    def _advance(self):
        if self.selected_choice is None:
            return
        self.selected_choice = None
        if self.question_index >= len(QUIZ_QUESTIONS) - 1:
            self.finished = True
            return
        self.question_index += 1

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.back_button.collidepoint(event.pos):
                if self.on_back:
                    self.on_back()
                return
        if event.type == pygame.MOUSEMOTION:
            self.hovered_choice = None
            if not self.finished and self.selected_choice is None:
                for index, rect in enumerate(self.choice_rects):
                    if rect.collidepoint(event.pos):
                        self.hovered_choice = index
                        break

            if self.finished:
                if self.restart_button.collidepoint(event.pos):
                    self.reset()
                return

            for index, rect in enumerate(self.choice_rects):
                if rect.collidepoint(event.pos):
                    self.choice_click_timer[index] = 0.16
                    self._submit_choice(index)
                    return

            if self.next_button.collidepoint(event.pos):
                self._advance()

        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                if self.on_back:
                    self.on_back()
            elif self.finished and event.key in (pygame.K_r, pygame.K_RETURN, pygame.K_SPACE):
                self.reset()
            elif not self.finished and self.selected_choice is None and event.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                self._submit_choice(event.key - pygame.K_1)
            elif not self.finished and self.selected_choice is not None and event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self._advance()

    def update(self, dt):
        self.timer += dt

        for i in range(3):
            target = -8.0 if self.hovered_choice == i and self.selected_choice is None else 0.0
            self.choice_offsets[i] += (target - self.choice_offsets[i]) * min(1.0, dt * 12)

            if self.choice_click_timer[i] > 0:
                self.choice_click_timer[i] = max(0.0, self.choice_click_timer[i] - dt)

    def draw(self, screen):
        screen.blit(self.background, (0, 0))
        tint = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        tint.fill((243, 247, 250, 132))
        screen.blit(tint, (0, 0))

        panel_rect = pygame.Rect(54, 84, 692, 460)
        panel = pygame.Surface(panel_rect.size, pygame.SRCALPHA)
        pygame.draw.rect(panel, (22, 31, 45, 180), panel.get_rect(), border_radius=28)
        pygame.draw.rect(panel, (224, 236, 244, 120), panel.get_rect(), 2, border_radius=28)
        screen.blit(panel, panel_rect.topleft)

        self._draw_back_button(screen)
        if self.finished:
            self._draw_results(screen)
        else:
            self._draw_quiz(screen)

    def _draw_quiz(self, screen):
        question = self._current_question()
        progress = f"Question {self.question_index + 1} / {len(QUIZ_QUESTIONS)}"
        screen.blit(self.font_title.render("Eco Quiz", True, WHITE), (82, 108))
        screen.blit(self.font_small.render(progress, True, (212, 228, 239)), (82, 144))
        if self.selected_choice is None:
            screen.blit(self.font_small.render("Press 1, 2 or 3 to answer quickly.", True, (212, 228, 239)), (82, 166))
        else:
            for line_index, line in enumerate(self._wrap_lines(question["fact"], self.font_small, 470)):
                fact = self.font_small.render(line, True, GOLD)
                screen.blit(fact, (82, 166 + line_index * 18))

        bar_rect = pygame.Rect(82, 206, 636, 14)
        pygame.draw.rect(screen, (78, 96, 114), bar_rect, border_radius=7)
        fill_rect = bar_rect.copy()
        fill_rect.width = int(bar_rect.width * ((self.question_index + 1) / len(QUIZ_QUESTIONS)))
        pygame.draw.rect(screen, (101, 188, 130), fill_rect, border_radius=7)

        question_card = pygame.Rect(82, 232, 636, 92)
        pygame.draw.rect(screen, (245, 248, 252), question_card, border_radius=22)
        pygame.draw.rect(screen, (44, 58, 74), question_card, 2, border_radius=22)
        for line_index, line in enumerate(self._wrap_lines(question["prompt"], self.font_text, 580)):
            label = self.font_text.render(line, True, (27, 39, 52))
            screen.blit(label, (102, 250 + line_index * 24))

        for index, rect in enumerate(self.choice_rects):
            offset_y = int(self.choice_offsets[index])

            if self.choice_click_timer[index] > 0:
                offset_y += 5

            draw_rect = rect.move(0, offset_y)

            is_selected = self.selected_choice == index
            is_correct = self.selected_choice is not None and index == question["correct"]
            is_hovered = self.hovered_choice == index and self.selected_choice is None

            color = (91, 158, 224) if is_hovered else (71, 128, 191)

            if is_correct:
                color = (82, 185, 112)
            elif is_selected:
                color = (220, 108, 108)

            shadow = pygame.Surface(draw_rect.size, pygame.SRCALPHA)
            pygame.draw.rect(shadow, (0, 0, 0, 36), shadow.get_rect(), border_radius=20)
            screen.blit(shadow, (draw_rect.x + 5, draw_rect.y + 7))

            pygame.draw.rect(screen, color, draw_rect, border_radius=20)
            pygame.draw.rect(screen, BLACK, draw_rect, 2, border_radius=20)

            pygame.draw.circle(screen, (255, 255, 255), (draw_rect.x + 22, draw_rect.y + 16), 5)

            prefix = f"{index + 1}. "
            label = self.font_button.render(prefix + question["choices"][index], True, WHITE)
            screen.blit(label, (draw_rect.x + 40, draw_rect.centery - label.get_height() // 2))

        if self.selected_choice is not None:
            pygame.draw.rect(screen, (79, 148, 201), self.next_button, border_radius=16)
            pygame.draw.rect(screen, BLACK, self.next_button, 2, border_radius=16)
            label = self.font_button.render("NEXT", True, WHITE)
            screen.blit(label, (self.next_button.centerx - label.get_width() // 2, self.next_button.centery - label.get_height() // 2))

    def _draw_results(self, screen):
        title = self.font_title.render("Quiz Complete", True, WHITE)
        summary = self.font_text.render(f"Score: {self.score} / {len(QUIZ_QUESTIONS)}", True, GOLD)
        if self.score == len(QUIZ_QUESTIONS):
            message = "Perfect run. You know your eco basics."
        elif self.score >= len(QUIZ_QUESTIONS) - 1:
            message = "Very strong. One more pass and it is flawless."
        else:
            message = "Nice start. Replay to lock the answers in."

        screen.blit(title, (SCREEN_W // 2 - title.get_width() // 2, 182))
        screen.blit(summary, (SCREEN_W // 2 - summary.get_width() // 2, 240))
        for line_index, line in enumerate(self._wrap_lines(message, self.font_text, 420)):
            label = self.font_text.render(line, True, WHITE)
            screen.blit(label, (SCREEN_W // 2 - label.get_width() // 2, 288 + line_index * 26))

        pygame.draw.rect(screen, (79, 148, 201), self.restart_button, border_radius=16)
        pygame.draw.rect(screen, BLACK, self.restart_button, 2, border_radius=16)
        restart = self.font_button.render("RESTART", True, WHITE)
        screen.blit(restart, (self.restart_button.centerx - restart.get_width() // 2, self.restart_button.centery - restart.get_height() // 2))

        hint = self.font_small.render("Press R to replay or ESC to return to the menu.", True, (221, 233, 240))
        screen.blit(hint, (SCREEN_W // 2 - hint.get_width() // 2, 498))

    def _draw_back_button(self, screen):
        pygame.draw.rect(screen, (180, 140, 80), self.back_button, border_radius=10)
        pygame.draw.rect(screen, (120, 80, 40), self.back_button, 2, border_radius=10)
        label = self.font_small.render("< BACK", True, WHITE)
        screen.blit(label, (self.back_button.centerx - label.get_width() // 2, self.back_button.centery - label.get_height() // 2))
