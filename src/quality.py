import cv2
import numpy as np

from . import config


def check(rgb):
    grey = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    low, high = np.percentile(grey, (5, 95))
    if high < config.DARK_MAX_P95:
        return "Too dark. Try brighter light."
    if grey.mean() > config.WASHED_MIN_MEAN:
        return "Too bright. Move away from the light."
    sharpness = cv2.Laplacian(grey, cv2.CV_64F).var()
    if sharpness < config.BLUR_MAX_VARIANCE and high - low > config.BLUR_MIN_CONTRAST:
        return "Too blurry. Hold still and try again."
    return None
