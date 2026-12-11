from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
CAPTURE_DIR = BASE_DIR / "captures"
STRIP_DIR = BASE_DIR / "strips"
ASSETS_DIR = BASE_DIR / "assets"

CAPTURE_DIR.mkdir(exist_ok=True)
STRIP_DIR.mkdir(exist_ok=True)
ASSETS_DIR.mkdir(exist_ok=True)

# Display settings (set FULLSCREEN = True for kiosk deployment)
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FULLSCREEN = True
FPS = 30

# Photobooth session timings (seconds)
PHOTOS_PER_STRIP = 4
COUNTDOWN_SECONDS = 3
INTER_SHOT_DELAY = 1.0 # Brief pause after capture before next countdown
REVIEW_SECONDS = 6

# UI Colors (R, G, B)
BG_COLOR = (18, 18, 22)
ACCENT_COLOR = (255, 75, 92)
TEXT_COLOR = (245, 245, 245)
FLASH_COLOR = (255, 255, 255)

# 2x6 Photo Strip settings (300 DPI -> 600x1800 px)
STRIP_DPI = 300
STRIP_BG_COLOR = (255, 255, 255)
STRIP_BORDER_COLOR = (220, 220, 225)
STRIP_TEXT_COLOR = (25, 25, 30)
STRIP_ACCENT_COLOR = (200, 55, 75)

# Custom Footer Branding (drop a transparent logo.png in assets/ to override text)
FOOTER_TITLE = "SUMMER GALA 2026"
FOOTER_SUBTITLE = "COLUMBIA, MD  .  #PIPHOTOBOOTH"
FOOTER_LOGO_PATH = ASSETS_DIR / "footer_logo.png"
FOOTER_FONT_PATH = ASSETS_DIR / "custom_font.ttf"