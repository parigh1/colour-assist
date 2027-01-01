import cv2
import numpy as np
from skimage.color import deltaE_ciede2000, rgb2lab

from . import config


ANCHORS = {
    "black": [(15, 15, 15), (35, 35, 38)],
    "white": [(245, 245, 245), (215, 215, 210)],
    "grey": [(128, 128, 128), (80, 80, 80), (170, 170, 170)],
    "red": [(200, 30, 40), (165, 35, 40)],
    "maroon": [(110, 20, 35)],
    "pink": [(240, 150, 180), (210, 170, 165)],
    "orange": [(235, 125, 30)],
    "brown": [(120, 75, 45), (85, 55, 40)],
    "beige": [(210, 185, 150), (180, 160, 135)],
    "cream": [(245, 235, 200)],
    "yellow": [(235, 215, 40)],
    "olive green": [(125, 125, 40)],
    "green": [(50, 160, 70), (60, 135, 120)],
    "dark green": [(20, 80, 45)],
    "light blue": [(150, 195, 235)],
    "blue": [(40, 100, 200)],
    "navy blue": [(30, 40, 75), (45, 55, 90)],
    "purple": [(110, 60, 150), (135, 90, 120)],
}
NAMES = [n for n, values in ANCHORS.items() for _ in values]
LAB = rgb2lab(np.array([v for values in ANCHORS.values() for v in values]) / 255.0)


def _by_anchor(rgb):
    lab = rgb2lab(np.asarray(rgb) / 255.0)
    return NAMES[int(np.argmin(deltaE_ciede2000(lab[None, :], LAB)))]


def second_guess(rgb):
    name = name_colour(rgb)
    hsv = cv2.cvtColor(np.uint8([[rgb]]), cv2.COLOR_RGB2HSV)[0, 0].astype(int)
    for ds, dv in ((0, -config.HEDGE_V), (0, config.HEDGE_V), (-config.HEDGE_S, 0), (config.HEDGE_S, 0)):
        moved = np.clip(hsv + (0, ds, dv), 0, 255).astype(np.uint8)
        other = name_colour(cv2.cvtColor(moved[None, None], cv2.COLOR_HSV2RGB)[0, 0])
        if other != name:
            return other
    return None


def name_colour(rgb):
    if config.NAMING_METHOD == "anchors":
        return _by_anchor(rgb)
    hsv = cv2.cvtColor(np.uint8([[rgb]]), cv2.COLOR_RGB2HSV)[0, 0]
    h, s, v = int(hsv[0]) * 2, int(hsv[1]), int(hsv[2])

    if v < config.BLACK_MAX_V:
        return "black"
    if s < config.WHITE_MAX_S and v >= config.WHITE_MIN_V:
        return "white"
    if s < config.GREY_MAX_S:
        return "grey"

    if h < 15 or h >= 345:
        if s < 130 and v > 180:
            return "pink"
        return "maroon" if v < config.MAROON_MAX_V else "red"
    if h < 45:
        if v < 170:
            return "brown"
        return "beige" if s < 100 else "orange"
    if h < 70:
        if s < 90 and v > 190:
            return "cream"
        return "olive green" if v < 160 else "yellow"
    if h < 170:
        return "dark green" if v < 110 else "green"
    if h < 255:
        if v < 130:
            return "navy blue"
        return "light blue" if s < 120 and v > 180 else "blue"
    if h < 290:
        return "purple"
    return "purple" if v < 140 else "pink"
