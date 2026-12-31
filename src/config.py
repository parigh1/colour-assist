# All values are untested starting points.
from pathlib import Path

EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".heic"}
MAX_SIDE = 320
SEED = 0

ROI_METHOD = "u2netp"  # "centre" or "u2netp"
MODEL_PATH = Path(__file__).resolve().parent.parent / "models" / "u2netp.onnx"
MASK_THRESHOLD = 0.5
MASK_MIN_AREA = 0.06
MASK_MAX_AREA = 0.78
CENTRE_FRACTION = 0.5

KMEANS_K = 3

BLACK_MAX_V = 50
WHITE_MAX_S = 40
WHITE_MIN_V = 190
GREY_MAX_S = 40

SOLID_MIN = 0.75
ACCENT_MAIN_MIN = 0.55
ACCENT_MIN = 0.12
ACCENT_MAX = 0.35
SECOND_MIN = 0.25
