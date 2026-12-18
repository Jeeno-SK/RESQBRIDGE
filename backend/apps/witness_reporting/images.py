import base64
import binascii
from io import BytesIO

from PIL import Image

from apps.identity.services import Rejected

MAX_BYTES = 1024 * 1024
MAX_BASE64_LENGTH = 4 * ((MAX_BYTES + 2) // 3)
MAX_PIXELS = 16_000_000
FORMATS = {
    "image/png": ("PNG", b"\x89PNG\r\n\x1a\n"),
    "image/jpeg": ("JPEG", b"\xff\xd8\xff"),
}


def clean_image(artifact, media_type):
    if media_type not in FORMATS:
        raise Rejected(415, "unsupported_image_type")
    if len(artifact) > MAX_BASE64_LENGTH:
        raise Rejected(413, "attachment_too_large")
    try:
        raw = base64.b64decode(artifact, validate=True)
    except (ValueError, binascii.Error) as error:
        raise Rejected(422, "invalid_image") from error
    if len(raw) > MAX_BYTES:
        raise Rejected(413, "attachment_too_large")
    image_format, signature = FORMATS[media_type]
    if not raw.startswith(signature):
        raise Rejected(415, "image_type_mismatch")

    try:
        with Image.open(BytesIO(raw), formats=[image_format]) as image:
            width, height = image.size
            if not 0 < width * height <= MAX_PIXELS:
                raise Rejected(413, "image_dimensions_exceeded")
            if image.format != image_format or getattr(image, "n_frames", 1) != 1:
                raise Rejected(422, "invalid_image")
            image.verify()
        with Image.open(BytesIO(raw), formats=[image_format]) as image:
            image.load()
            mode = "RGBA" if image_format == "PNG" else "RGB"
            with image.convert(mode) as pixels:
                pixels.info.clear()
                with BytesIO() as output:
                    pixels.save(output, format=image_format)
                    if output.tell() > MAX_BYTES:
                        raise Rejected(413, "attachment_too_large")
                    return output.getvalue()
    except Image.DecompressionBombError as error:
        raise Rejected(413, "image_dimensions_exceeded") from error
    except (OSError, ValueError, SyntaxError, OverflowError) as error:
        raise Rejected(422, "invalid_image") from error
