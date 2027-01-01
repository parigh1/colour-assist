from pathlib import Path

import cv2
import numpy as np

from . import config

_session = None


def load_model():
    global _session
    if _session is None:
        import onnxruntime as ort
        path = Path(__file__).resolve().parents[1] / config.MODEL_PATH
        _session = ort.InferenceSession(str(path), providers=["CPUExecutionProvider"])


def _centre(rgb):
    h, w = rgb.shape[:2]
    ch = max(1, int(h * config.CENTRE_FRACTION))
    cw = max(1, int(w * config.CENTRE_FRACTION))
    top, left = (h - ch) // 2, (w - cw) // 2
    return rgb[top:top + ch, left:left + cw].reshape(-1, 3)


def _grabcut(rgb):
    h, w = rgb.shape[:2]
    mx, my = int(w * config.GRABCUT_MARGIN), int(h * config.GRABCUT_MARGIN)
    mask = np.zeros((h, w), np.uint8)
    cv2.setRNGSeed(config.SEED)
    cv2.grabCut(cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR), mask, (mx, my, w - 2 * mx, h - 2 * my),
                np.zeros((1, 65)), np.zeros((1, 65)), config.GRABCUT_ITERATIONS,
                cv2.GC_INIT_WITH_RECT)
    return np.isin(mask, (cv2.GC_FGD, cv2.GC_PR_FGD))


def _u2netp(rgb):
    load_model()
    h, w = rgb.shape[:2]
    x = cv2.resize(rgb, (320, 320)).astype(np.float32)
    x /= max(x.max(), 1)
    x = (x - (0.485, 0.456, 0.406)) / (0.229, 0.224, 0.225)
    x = x.transpose(2, 0, 1)[None].astype(np.float32)
    out = _session.run(None, {_session.get_inputs()[0].name: x})[0][0, 0]
    if out.max() < config.MASK_MIN_PEAK:
        return np.zeros((h, w), bool)
    low, high = out.min(), out.max()
    out = cv2.resize((out - low) / max(high - low, 1e-6), (w, h))
    yy, xx = np.mgrid[-1:1:h * 1j, -1:1:w * 1j]
    out *= np.exp(-(xx ** 2 + yy ** 2) / (2 * (2 * config.CENTRE_SIGMA) ** 2))
    return out > config.MASK_THRESHOLD


def is_patterned(rgb):
    h, w = rgb.shape[:2]
    centre = rgb[h // 4:h - h // 4, w // 4:w - w // 4]
    edges = cv2.Canny(cv2.cvtColor(centre, cv2.COLOR_RGB2GRAY), 50, 150)
    return (edges > 0).mean() >= config.PATTERN_MIN_EDGES


def get_pixels(rgb):
    if config.ROI_METHOD == "centre":
        return _centre(rgb)
    mask = _grabcut(rgb) if config.ROI_METHOD == "grabcut" else _u2netp(rgb)
    if config.MASK_MIN_AREA <= mask.mean() <= config.MASK_MAX_AREA:
        return rgb[mask]
    return _centre(rgb)
