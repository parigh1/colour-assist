import numpy as np
from PIL import Image, ImageOps
from pillow_heif import register_heif_opener

from . import config

register_heif_opener()


def load_image(path):
    with Image.open(path) as img:
        img = ImageOps.exif_transpose(img)
        if img.mode in ("RGBA", "LA", "PA") or "transparency" in img.info:
            img = img.convert("RGBA")
            img = Image.alpha_composite(Image.new("RGBA", img.size, "white"), img)
        img = img.convert("RGB")
        img.thumbnail((config.MAX_SIDE, config.MAX_SIDE))
        return np.array(img)
