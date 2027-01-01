import cv2
import numpy as np

from skimage.color import deltaE_ciede2000, rgb2lab

from . import config


def merge(clusters):
    merged = []
    for colour, share in clusters:
        lab = rgb2lab(colour / 255.0)
        for item in merged:
            if deltaE_ciede2000(lab, item[2]) < config.MERGE_DELTA_E:
                item[1] += share
                break
        else:
            merged.append([colour, share, lab])
    kept = [m for m in merged if m[1] >= config.MIN_SHARE] or merged[:1]
    total = sum(m[1] for m in kept)
    return sorted([(m[0], m[1] / total) for m in kept], key=lambda c: -c[1])


def cluster(pixels):
    data = pixels.astype(np.float32)
    k = min(config.MERGE_K if config.MERGE_SHADES else config.KMEANS_K, len(np.unique(pixels, axis=0)))
    if k == 1:
        return [(pixels[0], 1.0)]
    cv2.setRNGSeed(config.SEED)
    criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1.0)
    _, labels, centres = cv2.kmeans(data, k, None, criteria, 3, cv2.KMEANS_PP_CENTERS)
    shares = np.bincount(labels.ravel(), minlength=k) / len(data)
    order = np.argsort(shares)[::-1]
    clusters = [(centres[i].round().astype(np.uint8), float(shares[i])) for i in order]
    return merge(clusters) if config.MERGE_SHADES else clusters
