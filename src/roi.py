from . import config


def get_pixels(rgb):
    if config.USE_CENTRE_CROP:
        h, w = rgb.shape[:2]
        ch = max(1, int(h * config.CENTRE_FRACTION))
        cw = max(1, int(w * config.CENTRE_FRACTION))
        top, left = (h - ch) // 2, (w - cw) // 2
        rgb = rgb[top:top + ch, left:left + cw]
    return rgb.reshape(-1, 3)
