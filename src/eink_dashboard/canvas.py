"""The two image layers the display takes: one for black ink, one for red."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFont, ImageOps

# The 2.7 inch panel is 176 x 264 and is mounted in landscape.
WIDTH = 264
HEIGHT = 176

ASSETS = Path(__file__).parent / "assets"

_WHITE = 255
_INK = 0


class Canvas:
    def __init__(self) -> None:
        self.black = Image.new("1", (WIDTH, HEIGHT), _WHITE)
        self.red = Image.new("1", (WIDTH, HEIGHT), _WHITE)
        self.draw_black = ImageDraw.Draw(self.black)
        self.draw_red = ImageDraw.Draw(self.red)
        self.small = _font("Rubik-Light.ttf", 14)
        self.medium = _font("Rubik-Regular.ttf", 19)
        self.large = _font("Rubik-Bold.ttf", 24)

    def text_black(self, xy: tuple[int, int], text: str, font: ImageFont.FreeTypeFont) -> None:
        self.draw_black.text(xy, text, font=font, fill=_INK)

    def text_red(self, xy: tuple[int, int], text: str, font: ImageFont.FreeTypeFont) -> None:
        self.draw_red.text(xy, text, font=font, fill=_INK)

    def icon_black(self, name: str, size: int, xy: tuple[int, int]) -> None:
        self.black.paste(load_icon(name, size), xy)

    def icon_red(self, name: str, size: int, xy: tuple[int, int]) -> None:
        self.red.paste(load_icon(name, size), xy)

    def preview(self) -> Image.Image:
        """Both layers merged into one colour image, as the display would show them."""
        merged = Image.new("RGB", (WIDTH, HEIGHT), "white")
        merged.paste((0, 0, 0), mask=ImageOps.invert(self.black.convert("L")))
        merged.paste((200, 30, 30), mask=ImageOps.invert(self.red.convert("L")))
        return merged


def _font(file_name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(ASSETS / "font" / file_name), size)


def load_icon(name: str, size: int) -> Image.Image:
    """Open an icon from the assets folder, resized and with its contrast raised."""
    with Image.open(ASSETS / name) as source:
        # Going through RGBA keeps the pixels the same as a direct conversion to RGB,
        # without Pillow's warning about palette images that carry transparency.
        icon = source.resize((size, size)).convert("RGBA").convert("RGB")
    return ImageEnhance.Contrast(icon).enhance(2)
