import cv2
import numpy as np

from . import config


def gains(rgb):
    data = rgb.reshape(-1, 3).astype(np.float64) + 1
    p = 1 if config.CORRECTION == "grayworld" else config.SHADES_P
    light = np.mean(data ** p, axis=0) ** (1 / p)
    gain = light.mean() / light
    if config.CORRECTION == "shades":
        gain = gain ** config.DAMPING
    return gain


def correct(pixels, rgb):
    if config.CORRECTION != "none":
        pixels = np.clip(pixels * gains(rgb), 0, 255).astype(np.uint8)
    if config.FILTER_GLARE:
        hsv = cv2.cvtColor(pixels[None], cv2.COLOR_RGB2HSV)[0]
        glare = (hsv[:, 2] >= config.GLARE_MIN_V) & (hsv[:, 1] <= config.GLARE_MAX_S)
        if 0 < glare.mean() <= config.GLARE_MAX_SHARE:
            pixels = pixels[~glare]
    return pixels
