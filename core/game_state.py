class GameState:
    _instance = None

    @classmethod
    def get(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def __init__(self):
        self.tree_health = 0
        self.lives = 3
        self.levels_unlocked  = {"city": 1, "forest": 0, "ocean": 0}
        self.levels_completed = {"city": 0, "forest": 0, "ocean": 0}
        self.scores = {}
        self.level_stars = {}

    def unlock_world(self, world):
        """Unlock a world while preserving any existing progress."""
        self.levels_unlocked[world] = max(1, self.levels_unlocked.get(world, 0))

    def record_level_result(self, world, level, stars, score):
        """Store the best stars and score reached for a level."""
        self.levels_completed[world] = max(self.levels_completed.get(world, 0), level)
        score_key = f"{world}_{level}"
        stars_key = f"{world}_{level}"
        self.level_stars[stars_key] = max(stars, self.level_stars.get(stars_key, 0))
        self.scores[score_key] = max(score, self.scores.get(score_key, 0))

    def get_level_score(self, world, level):
        return self.scores.get(f"{world}_{level}", 0)

    def get_level_stars(self, world, level):
        return self.level_stars.get(f"{world}_{level}", 0)

    def is_world_unlocked(self, world):
        return self.levels_unlocked.get(world, 0) > 0

    def is_level_unlocked(self, world, level):
        if not self.is_world_unlocked(world):
            return False
        return level == 1 or self.levels_completed.get(world, 0) >= level - 1
