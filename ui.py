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
            self,
            surface: pygame.Surface,
            max_w: int | None = None,
            max_h: int | None = None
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

    def draw_preview(
            self,
            frame: pygame.Surface | None,
            countdown: int | None = None,
            shot_progress: tuple[int, int] | None = None,
            status_text: str = "Press SPACE or Tap Screen for 4-Photo Strip",
            mirror: bool = True
    ) -> None:
        self.screen.fill(config.BG_COLOR)

        if frame is not None:
            if mirror:
                frame = pygame.transform.flip(frame, True, False)
            scaled, pos = self._fit_surface(frame)
            self.screen.blit(scaled, pos)
        else:
            no_cam = self.font_medium.render("Waiting for Camera Feed...", True, config.TEXT_COLOR)
            self.screen.blit(no_cam, no_cam.get_rect(center=(self.width // 2, self.height // 2)))

        if shot_progress is not None:
            current, total = shot_progress
            self._draw_shot_badge(f"Photo {current} of {total}")

        if countdown is not None:
            self._draw_countdown_badge(countdown)
        elif shot_progress is None:
            self._draw_bottom_banner(status_text)

    def _draw_shot_badge(self, text: str) -> None:
        pill = pygame.Surface((240, 54), pygame.SRCALPHA)
        pygame.draw.rect(pill, (0, 0, 0, 180), pill.get_rect(), border_radius=27)
        pygame.draw.rect(pill, (*config.ACCENT_COLOR, 230), pill.get_rect(), width=3, border_radius=27)
        self.screen.blit(pill, (30, 30))

        label = self.font_small.render(text, True, config.TEXT_COLOR)
        self.screen.blit(label, label.get_rect(center=(30 + 120, 30 + 27)))

    def _draw_countdown_badge(self, number: int) -> None:
        badge = pygame.Surface((220, 220), pygame.SRCALPHA)
        pygame.draw.circle(badge, (0, 0, 0, 160), (110, 110), 105)
        pygame.draw.circle(badge, (*config.ACCENT_COLOR, 230), (110, 110), 105, width=6)
        self.screen.blit(badge, badge.get_rect(center=(self.width // 2, self.height // 2)))
    
        label = self.font_large.render(str(number), True, config.TEXT_COLOR)
        self.screen.blit(label, label.get_rect(center=(self.width // 2, self.height // 2)))
        
    def _draw_bottom_banner(self, text: str) -> None:
        banner = pygame.Surface((self.width, 72), pygame.SRCALPHA)
        banner.fill((0, 0, 0, 175))
        self.screen.blit(banner, (0, self.height - 72))

        label = self.font_medium.render(text, True, config.TEXT_COLOR)
        self.screen.blit(label, label.get_rect(center=(self.width // 2, self.height - 36)))

    def draw_flash(self) -> None:
        self.screen.fill(config.FLASH_COLOR)

    def draw_processing(self) -> None:
        self.screen.fill(config.BG_COLOR)
        msg = self.font_medium.render("Creating Your 2x6 Photo Strip...", True, config.TEXT_COLOR)
        self.screen.blit(msg, msg.get_rect(center=(self.width // 2, self.height // 2)))

    def draw_review(self, strip_surface: pygame.Surface) -> None:
        self.screen.fill(config.BG_COLOR)
        # Leave padding around the vertical 2x6 strip and above the bottom banner
        scaled, (x, _) = self._fit_surface(
            strip_surface, max_w=self.width - 80, max_h=self.height - 110
        )
        self.screen.blit(scaled, (x, 20))
        self._draw_bottom_banner("Strip Saved! Ready for next session shortly...")
    
    def draw_error(self, message: str) -> None:
        self.screen.fill(config.BG_COLOR)
        title = self.font_medium.render("Photobooth Error", True, config.ACCENT_COLOR)
        detail = self.font_small.render(message, True, config.TEXT_COLOR)
        hint = self.font_small.render("Press R to retry or ESC to quit.", True, config.TEXT_COLOR)

        cx, cy = self.width // 2, self.height // 2
        self.screen.blit(title, title.get_rect(center=(cx, cy - 50)))
        self.screen.blit(detail, detail.get_rect(center=(cx, cy)))
        self.screen.blit(hint, hint.get_rect(center=(cx, cy + 50)))