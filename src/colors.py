import cv2
import numpy as np

from . import config


def cluster(pixels):
    data = pixels.astype(np.float32)
    k = min(config.KMEANS_K, len(np.unique(pixels, axis=0)))
    if k == 1:
        return [(pixels[0], 1.0)]
    cv2.setRNGSeed(config.SEED)
    criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1.0)
    _, labels, centres = cv2.kmeans(data, k, None, criteria, 3, cv2.KMEANS_PP_CENTERS)
    shares = np.bincount(labels.ravel(), minlength=k) / len(data)
    order = np.argsort(shares)[::-1]
    return [(centres[i].round().astype(np.uint8), float(shares[i])) for i in order]
