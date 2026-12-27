"""Render text, QR codes and images as printer bitmaps."""

from dataclasses import dataclass
import io
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFont, ImageOps
import segno

FONT = Path(__file__).parent / "fonts" / "DejaVuSans-Bold.ttf"
MARGIN = 4
MIN_FONT_SIZE = 12
MIN_QR_SCALE = 2
QR_BORDER = 2
WHITE = 255


class RenderError(Exception):
    """The content does not fit on the label."""

    def __init__(self, translation_key: str) -> None:
        """Keep the key of the message shown to the user."""
        super().__init__(translation_key)
        self.translation_key = translation_key


@dataclass(frozen=True)
class Rendered:
    """A label as printer data and as a readable preview."""

    bitmap: bytes
    preview: bytes


def _finish(image: Image.Image, dither: bool, preview_rotation: int) -> Rendered:
    """Convert a portrait greyscale image to 1 bit per pixel, 0 is black."""
    if dither:
        mono = image.convert("1", dither=Image.Dither.FLOYDSTEINBERG)
    else:
        mono = image.point(lambda value: WHITE if value >= 128 else 0).convert(
            "1", dither=Image.Dither.NONE
        )
    preview = mono.rotate(preview_rotation, expand=True) if preview_rotation else mono
    buffer = io.BytesIO()
    preview.resize((preview.width * 2, preview.height * 2), Image.Resampling.NEAREST).save(
        buffer, "PNG"
    )
    return Rendered(mono.tobytes(), buffer.getvalue())


def _wrap(text: str, font: ImageFont.FreeTypeFont, width: int) -> list[str] | None:
    """Break text between words, or return None if a word is too wide."""
    lines: list[str] = []
    for paragraph in text.splitlines():
        line = ""
        for word in paragraph.split():
            candidate = f"{line} {word}" if line else word
            if font.getlength(candidate) <= width:
                line = candidate
                continue
            if font.getlength(word) > width:
                return None
            lines.append(line)
            line = word
        lines.append(line)
    return lines


def _layout(
    text: str, size: int, width: int, height: int
) -> tuple[ImageFont.FreeTypeFont, list[str]] | None:
    """Return font and lines if the text fits at this size."""
    font = ImageFont.truetype(FONT, size)
    lines = _wrap(text, font, width)
    if lines is None or len(lines) * sum(font.getmetrics()) > height:
        return None
    return font, lines


def _render_qr(content: str, size: int) -> Image.Image:
    try:
        code = segno.make(content, error="m", micro=False, boost_error=False)
    except segno.DataOverflowError as err:
        raise RenderError("qr_too_long") from err
    scale = size // code.symbol_size(border=QR_BORDER)[0]
    if scale < MIN_QR_SCALE:
        raise RenderError("qr_too_long")
    buffer = io.BytesIO()
    code.save(buffer, kind="png", scale=scale, border=QR_BORDER)
    buffer.seek(0)
    return Image.open(buffer).convert("L")


def render_text(
    size: tuple[int, int],
    text: str = "",
    qr_code: str | None = None,
    font_size: int | None = None,
    align: str = "center",
) -> Rendered:
    """Render text and an optional QR code along the length of the label."""
    height, width = size  # the label is read in landscape orientation
    canvas = Image.new("L", (width, height), WHITE)
    text = text.strip()
    left = MARGIN

    if qr_code:
        code = _render_qr(qr_code, min(width, height))
        x = 0 if text else (width - code.width) // 2
        canvas.paste(code, (x, (height - code.height) // 2))
        left = code.width + MARGIN

    if text:
        area_width = width - left - MARGIN
        sizes = [font_size] if font_size else range(height, MIN_FONT_SIZE - 1, -1)
        for candidate in sizes:
            if layout := _layout(text, candidate, area_width, height):
                break
        else:
            raise RenderError("text_too_long")
        font, lines = layout
        line_height = sum(font.getmetrics())
        y = (height - line_height * len(lines)) // 2
        draw = ImageDraw.Draw(canvas)
        for line in lines:
            free = area_width - font.getlength(line)
            offset = {"left": 0, "center": free / 2, "right": free}[align]
            draw.text((left + offset, y), line, fill=0, font=font)
            y += line_height

    return _finish(canvas.rotate(90, expand=True), dither=False, preview_rotation=-90)


def render_image(size: tuple[int, int], data: bytes, dither: bool = True) -> Rendered:
    """Fit an image on the label, turning landscape images."""
    try:
        with Image.open(io.BytesIO(data)) as source:
            image = ImageOps.exif_transpose(source).convert("RGBA")
    except (OSError, ValueError, Image.DecompressionBombError) as err:
        raise RenderError("invalid_image") from err
    background = Image.new("RGBA", image.size, "white")
    grey = Image.alpha_composite(background, image).convert("L")
    rotation = 0
    if grey.width > grey.height:
        grey = grey.rotate(90, expand=True)
        rotation = -90
    grey = ImageOps.contain(grey, size, Image.Resampling.LANCZOS)
    if dither:
        # Contrast and tone curve of p21_print.py: a thermal head prints
        # mid-tones too dark, so shadows are lifted.
        grey = ImageEnhance.Contrast(ImageOps.autocontrast(grey)).enhance(2)
        grey = grey.point(
            [int(i * 5.0625) if i <= 16 else int(81 + (i - 16) * 0.728) for i in range(256)]
        )
    canvas = Image.new("L", size, WHITE)
    canvas.paste(grey, ((size[0] - grey.width) // 2, (size[1] - grey.height) // 2))
    return _finish(canvas, dither, rotation)
