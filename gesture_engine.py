import math


def _dist(a, b) -> float:
    return math.hypot(a.x - b.x, a.y - b.y)


def detect_gesture(lm) -> str:
    """
    يرجع أحد القيم:
    - LOCK_TOGGLE : كف مفتوح بالكامل (تبديل قفل/فتح التنفيذ)
    - FIST        : قبضة (رسم مربع + Extrude)
    - PINCH       : إبهام + سبابة (رسم دائرة)
    - POINT       : سبابة مفرودة (Cut على آخر Sketch)
    - IDLE        : وضع محايد
    """
    palm_size = max(_dist(lm[0], lm[9]), 1e-5)

    tips = [8, 12, 16, 20]
    pips = [6, 10, 14, 18]

    extended = [lm[t].y < lm[p].y for t, p in zip(tips, pips)]
    extended_count = sum(extended)

    if extended_count == 0:
        return "FIST"

    if extended_count >= 4:
        return "LOCK_TOGGLE"

    if extended[0] and sum(extended[1:]) == 0:
        return "POINT"

    pinch_ratio = _dist(lm[4], lm[8]) / palm_size
    if pinch_ratio < 0.35:
        return "PINCH"

    return "IDLE"
