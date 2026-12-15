"""Conservative image cleanup for scanned agreement OCR...HRUTIK"""

from io import BytesIO
import math

from PIL import Image, ImageOps, ImageEnhance, UnidentifiedImageError


def prepare_image(content: bytes) -> Image.Image:
    """Decode, grayscale, improve contrast, and upscale a scan for OCR."""
    try:
        image = Image.open(BytesIO(content)).convert("RGB")
    except (UnidentifiedImageError, OSError) as exc:
        raise ValueError("The uploaded image is invalid or corrupted.") from exc
    image = ImageOps.grayscale(image)
    image = ImageOps.autocontrast(image)
    image = ImageEnhance.Sharpness(image).enhance(1.3)
    if image.width < 1800:
        factor = min(3, max(1, math.ceil(1800 / max(image.width, 1))))
        if factor > 1:
            image = image.resize((image.width * factor, image.height * factor))
    return image
