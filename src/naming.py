import cv2
import numpy as np

from . import config


def name_colour(rgb):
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
        return "maroon" if v < 140 else "red"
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
