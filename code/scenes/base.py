class Scene:
    """One screen of the app. The App calls these every frame on the current scene."""

    def __init__(self, app):
        self.app = app

    def handle_event(self, event):
        pass

    def update(self, dt):
        pass

    def draw(self, screen):
        pass

    def on_exit(self):
        """Called when the app switches away from this scene."""
        pass
