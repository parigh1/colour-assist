import cv2
import numpy as np
import onnxruntime as ort

from . import config

_session = None


def load_model():
    global _session
    if _session is None:
        _session = ort.InferenceSession(str(config.MODEL_PATH), providers=["CPUExecutionProvider"])
    return _session


def saliency(rgb):
    x = cv2.resize(rgb, (320, 320), interpolation=cv2.INTER_AREA).astype(np.float32)
    x /= max(x.max(), 1)
    x = (x - (0.485, 0.456, 0.406)) / (0.229, 0.224, 0.225)
    x = x.transpose(2, 0, 1)[None].astype(np.float32)
    session = load_model()
    out = session.run(None, {session.get_inputs()[0].name: x})[0][0, 0]
    out = (out - out.min()) / max(out.max() - out.min(), 1e-6)
    return cv2.resize(out, (rgb.shape[1], rgb.shape[0])), float(out.max())


def centre_crop(rgb):
    h, w = rgb.shape[:2]
    ch = max(1, int(h * config.CENTRE_FRACTION))
    cw = max(1, int(w * config.CENTRE_FRACTION))
    top, left = (h - ch) // 2, (w - cw) // 2
    return rgb[top:top + ch, left:left + cw].reshape(-1, 3)


def get_pixels(rgb):
    if config.ROI_METHOD == "u2netp":
        mask, _ = saliency(rgb)
        keep = mask > config.MASK_THRESHOLD
        if config.MASK_MIN_AREA <= keep.mean() <= config.MASK_MAX_AREA:
            return rgb[keep]
    return centre_crop(rgb)
