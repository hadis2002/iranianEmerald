from io import BytesIO

import pytest
from PIL import Image

from app.exceptions import BadRequestError
from app.services.documents import validate_file


@pytest.mark.parametrize(
    "name", ["image.tiff", "disguised.png", "disguised.jpg", "disguised.webp"]
)
def test_tiff_never_enters_supported_image_decoder(name):
    # A harmless TIFF, not an exploit. Extension changes cannot bypass format restrictions.
    data = BytesIO()
    Image.new("RGB", (2, 2), "white").save(data, format="TIFF")
    with pytest.raises(BadRequestError):
        validate_file(name, data.getvalue())


@pytest.mark.parametrize(
    "format,suffix", [("PNG", "png"), ("JPEG", "jpg"), ("WEBP", "webp")]
)
def test_supported_images_still_decode(format, suffix):
    data = BytesIO()
    Image.new("RGB", (2, 2), "white").save(data, format=format)
    assert validate_file("evidence." + suffix, data.getvalue()) == suffix
