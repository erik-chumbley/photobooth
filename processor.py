from datetime import datetime
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
import config


class StripProcessor:
    """Composites 4 captures into a 300-DPI 2x6 inch (600x1800 px) photo strip."""

    def __init__(self):
        self.dpi = config.STRIP_DPI
        self.width = int(2 * self.dpi)   # 600 px
        self.height = int(6 * self.dpi)  # 1800 px
        self.margin = 30
        self.gap = 24
        self.footer_height = 240

        # Calculate exact slot dimensions for 4 stacked photos
        self.slot_width = self.width - (2 * self.margin)  # 540 px
        available_height = (
            self.height - (2 * self.margin) - (3 * self.gap) - self.footer_height
        )
        self.slot_height = available_height // 4  # ~357 px (~3:2 / 4:3 crop)

    def _load_font(self, size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
        if config.FOOTER_FONT_PATH and config.FOOTER_FONT_PATH.exists():
            return ImageFont.truetype(str(config.FOOTER_FONT_PATH), size)
        try:
            return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", size)
        except OSError:
            return ImageFont.load_default()

    def create_strip(self, image_paths: list[Path]) -> Path:
        """Builds and saves the 2x6 photo strip JPEG from 4 image paths."""
        if len(image_paths) != config.PHOTOS_PER_STRIP:
            raise ValueError(f"Expected {config.PHOTOS_PER_STRIP} images, got {len(image_paths)}")

        strip = Image.new("RGB", (self.width, self.height), config.STRIP_BG_COLOR)
        draw = ImageDraw.Draw(strip)

        # Paste each photo into its slot with center-crop scaling
        y_cursor = self.margin
        for path in image_paths:
            with Image.open(path) as img:
                img = ImageOps.exif_transpose(img).convert("RGB")
                fitted = ImageOps.fit(
                    img,
                    (self.slot_width, self.slot_height),
                    method=Image.Resampling.LANCZOS,
                    centering=(0.5, 0.5),
                )
                strip.paste(fitted, (self.margin, y_cursor))

                # Subtle border around each frame
                draw.rectangle(
                    [
                        self.margin,
                        y_cursor,
                        self.margin + self.slot_width - 1,
                        y_cursor + self.slot_height - 1,
                    ],
                    outline=config.STRIP_BORDER_COLOR,
                    width=2,
                )
            y_cursor += self.slot_height + self.gap

        self._draw_footer(strip, draw, y_cursor)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = config.STRIP_DIR / f"STRIP_{timestamp}.jpg"
        strip.save(output_path, "JPEG", quality=95, dpi=(self.dpi, self.dpi))
        return output_path

    def _draw_footer(self, strip: Image.Image, draw: ImageDraw.ImageDraw, top_y: int) -> None:
        """Renders either a custom logo PNG or two-line centered event branding."""
        footer_center_x = self.width // 2
        footer_center_y = top_y + (self.footer_height // 2) - 10

        # Optional custom PNG logo takes priority if present
        if config.FOOTER_LOGO_PATH and config.FOOTER_LOGO_PATH.exists():
            with Image.open(config.FOOTER_LOGO_PATH) as logo:
                logo = logo.convert("RGBA")
                logo.thumbnail((self.slot_width, self.footer_height - 20), Image.Resampling.LANCZOS)
                logo_x = footer_center_x - (logo.width // 2)
                logo_y = footer_center_y - (logo.height // 2)
                strip.paste(logo, (logo_x, logo_y), logo)
            return

        # Default text-based branding
        title_font = self._load_font(34)
        sub_font = self._load_font(22)

        draw.text(
            (footer_center_x, footer_center_y - 22),
            config.FOOTER_TITLE,
            fill=config.STRIP_TEXT_COLOR,
            font=title_font,
            anchor="mm",
        )
        draw.text(
            (footer_center_x, footer_center_y + 24),
            config.FOOTER_SUBTITLE,
            fill=config.STRIP_ACCENT_COLOR,
            font=sub_font,
            anchor="mm",
        )