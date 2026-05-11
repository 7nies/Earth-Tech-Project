class SceneManager:
    def __init__(self, game):
        self.game = game
        self.scenes = {}
        self.current = None

    def register(self, name, scene_class):
        self.scenes[name] = scene_class

    def switch(self, name, **kwargs):
        self.current = self.scenes[name](self.game, **kwargs)

    def handle_event(self, event):
        if self.current:
            self.current.handle_event(event)

    def update(self, dt):
        if self.current:
            self.current.update(dt)

    def draw(self, screen):
        if self.current:
            self.current.draw(screen)