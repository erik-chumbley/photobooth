import pygame
import config

class BoothUI:
    """Pygame presentation layerfor live viewfinder, overlays, and strip review."""

    def __init__(self, screen: pygame.Surface):
        self.screen = screen
        self.width, self.height = screen.get_size()
        self.font_large = pygame.font.SysFont("sans", 140, bold=True)
        self.font_medium = pygame.font.SysFont("sans", 42, bold=True)
        self.font_small = pygame.font.SysFont("sans", 26, bold=True)

    def _fit_surface(
            self, surface: pygame.Surface, max_w: int | None = None, max_h: int | None = None
    ) -> tuple[pygame.Surface, tuple[int, int]]:
        """Scales an image proportionally to fit within target bounds."""
        target_w = max_w or self.width
        target_h = max_h or self.height
        img_w, img_h = surface.get_size()
        scale = min(target_w / img_w, target_h / img_h)
        new_w, new_h = int(img_w * scale), int(img_h * scale)
        scaled = pygame.transform.smoothscale(surface, (new_w, new_h))
        pos = ((self.width - new_w) // 2, (self.height - new_h) // 2)
        return scaled, pos