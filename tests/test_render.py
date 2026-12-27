"""Rendering tests."""

import io

from PIL import Image
import pytest

from custom_components.nelko_p21.render import RenderError, render_image, render_text

SIZE = (96, 320)


def _png(mode, size, color):
    buffer = io.BytesIO()
    Image.new(mode, size, color).save(buffer, "PNG")
    return buffer.getvalue()


def test_text_size_and_orientation():
    result = render_text(SIZE, "Schrauben M4", align="left", font_size=30)
    assert len(result.bitmap) == 12 * 320
    printed = Image.frombytes("1", SIZE, result.bitmap)
    preview = Image.open(io.BytesIO(result.preview))
    assert preview.size == (640, 192)
    assert printed.rotate(-90, expand=True).tobytes() == preview.resize((320, 96), 0).tobytes()


def test_umlauts_are_in_the_font():
    images = {render_text(SIZE, char).bitmap for char in "äöüßÄÖÜ€°\ufffe"}
    assert len(images) == 10


@pytest.mark.parametrize(
    ("kwargs", "key"),
    [
        ({"text": "wort " * 200}, "text_too_long"),
        ({"text": "Donaudampfschiff", "font_size": 60}, "text_too_long"),
        ({"qr_code": "x" * 300}, "qr_too_long"),
        ({"qr_code": "x" * 9000}, "qr_too_long"),
    ],
)
def test_content_that_does_not_fit(kwargs, key):
    with pytest.raises(RenderError) as err:
        render_text(SIZE, **kwargs)
    assert err.value.translation_key == key


def test_transparent_image_stays_white():
    assert set(render_image(SIZE, _png("RGBA", (50, 50), (0, 0, 0, 0)), False).bitmap) == {0xFF}


def test_landscape_image_fills_label():
    assert set(render_image(SIZE, _png("L", (640, 192), 0), False).bitmap) == {0}


def test_invalid_image():
    with pytest.raises(RenderError):
        render_image(SIZE, b"no image")
