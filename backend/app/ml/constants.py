"""Frozen feature and annotation constants shared with the M2 training code."""

SAMPLE_RATE_HZ = 360
WINDOW_HALF = 100
WINDOW_SAMPLES = 2 * WINDOW_HALF + 1
CLASS_ORDER = ("N", "S", "V", "F", "Q")

AAMI_MAP = {
    "N": "N", "L": "N", "R": "N", "e": "N", "j": "N",
    "A": "S", "a": "S", "J": "S", "S": "S",
    "V": "V", "E": "V", "F": "F", "/": "Q", "f": "Q", "Q": "Q",
}
BEAT_SYMBOLS = tuple(AAMI_MAP)
MASK_SYMBOLS = ("~", "|", "!", "[", "]")
KEEP_SYMBOLS = ("x", "+", '"')
KNOWN_ANNOTATION_SYMBOLS = frozenset(BEAT_SYMBOLS + MASK_SYMBOLS + KEEP_SYMBOLS)
RR_WINDOW = 10
RR_MIN_VALID = 5

REFERENCE_FEATURE_NAMES = (
    "d1_mean", "d1_std", "d1_max", "d1_min", "d1_abs_mean", "d1_energy",
    "d2_std", "d2_abs_mean", "normalized_median", "normalized_IQR",
    "normalized_q25", "normalized_q75",
)
RR_FEATURE_NAMES = (
    "pre_RR", "post_RR", "mean_previous_10_RR",
    "pre_RR_div_mean_previous_10_RR", "post_RR_div_pre_RR",
)
FEATURE_NAMES = REFERENCE_FEATURE_NAMES + RR_FEATURE_NAMES
FEATURE_COUNT = 17

if len(REFERENCE_FEATURE_NAMES) != 12 or len(RR_FEATURE_NAMES) != 5 or len(FEATURE_NAMES) != FEATURE_COUNT:
    raise RuntimeError("The frozen M2 feature contract must contain exactly 12 + 5 = 17 features.")
