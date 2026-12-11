import math
import sys
import time
from pathlib import Path
import pygame
import config
from camera import CanonG9Camera
from processor import StripProcessor
from ui import BoothUI


class PhotoboothApp:
    """Main application controller managing 4-shot strip sessions."""

    def __init__(self):
        pygame.init()
        flags = pygame.FULLSCREEN if config.FULLSCREEN else 0
        self.screen = pygame.display.set_mode((config.SCREEN_WIDTH, config.SCREEN_HEIGHT), flags)
        pygame.display.set_caption("Pi Photobooth - 2x6 Strip Edition")
        self.clock = pygame.time.Clock()

        self.ui = BoothUI(self.screen)
        self.camera = CanonG9Camera(config.CAPTURE_DIR)
        self.processor = StripProcessor()

        self.state = "CONNECTING"
        self.error_msg = ""
        self.state_start_time = 0.0
        self.session_captures: list[Path] = []
        self.review_surface: pygame.Surface | None = None

    def connect_camera(self) -> None:
        try:
            self.camera.connect()
            self.state = "IDLE"
        except Exception as exc:
            self.error_msg = str(exc)
            self.state = "ERROR"

    def start_session(self) -> None:
        if self.state == "IDLE":
            self.session_captures.clear()
            self.state = "COUNTDOWN"
            self.state_start_time = time.monotonic()

    def handle_events(self) -> bool:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_ESCAPE, pygame.K_q):
                    return False
                if event.key == pygame.K_SPACE:
                    self.start_session()
                if event.key == pygame.K_r and self.state == "ERROR":
                    self.connect_camera()
            if event.type == pygame.MOUSEBUTTONDOWN:
                self.start_session()
        return True

    def update_and_render(self) -> None:
        now = time.monotonic()
        current_shot_num = len(self.session_captures) + 1
        progress = (current_shot_num, config.PHOTOS_PER_STRIP)

        if self.state == "ERROR":
            self.ui.draw_error(self.error_msg)

        elif self.state == "IDLE":
            frame = self.camera.get_preview_surface()
            self.ui.draw_preview(frame)

        elif self.state == "COUNTDOWN":
            elapsed = now - self.state_start_time
            remaining = math.ceil(config.COUNTDOWN_SECONDS - elapsed)
            if remaining > 0:
                frame = self.camera.get_preview_surface()
                self.ui.draw_preview(frame, countdown=remaining, shot_progress=progress)
            else:
                self.state = "CAPTURE"
                self.ui.draw_flash()

        elif self.state == "CAPTURE":
            self.ui.draw_flash()
            pygame.display.flip()

            try:
                saved_path = self.camera.capture_high_res()
                self.session_captures.append(saved_path)

                if len(self.session_captures) < config.PHOTOS_PER_STRIP:
                    self.state = "INTER_SHOT"
                    self.state_start_time = time.monotonic()
                else:
                    self.state = "PROCESSING"
            except Exception as exc:
                self.error_msg = f"Capture failed: {exc}"
                self.state = "ERROR"

        elif self.state == "INTER_SHOT":
            frame = self.camera.get_preview_surface()
            self.ui.draw_preview(
                frame,
                shot_progress=progress,
                status_text="Get ready for the next pose!",
            )
            if (now - self.state_start_time) >= config.INTER_SHOT_DELAY:
                self.state = "COUNTDOWN"
                self.state_start_time = time.monotonic()

        elif self.state == "PROCESSING":
            self.ui.draw_processing()
            pygame.display.flip()

            try:
                strip_path = self.processor.create_strip(self.session_captures)
                self.review_surface = pygame.image.load(str(strip_path)).convert()
                self.state = "REVIEW"
                self.state_start_time = time.monotonic()
            except Exception as exc:
                self.error_msg = f"Strip creation failed: {exc}"
                self.state = "ERROR"

        elif self.state == "REVIEW":
            if self.review_surface:
                self.ui.draw_review(self.review_surface)
            if (now - self.state_start_time) >= config.REVIEW_SECONDS:
                self.review_surface = None
                self.session_captures.clear()
                self.state = "IDLE"

        pygame.display.flip()

    def run(self) -> None:
        self.connect_camera()
        running = True
        try:
            while running:
                running = self.handle_events()
                self.update_and_render()
                self.clock.tick(config.FPS)
        finally:
            self.camera.close()
            pygame.quit()


if __name__ == "__main__":
    PhotoboothApp().run()
    sys.exit(0)