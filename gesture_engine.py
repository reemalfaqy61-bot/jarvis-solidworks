"""Rotation-tolerant hand pose classification from MediaPipe landmarks."""
import math

def _dist(a, b):
    return math.sqrt((a.x-b.x)**2 + (a.y-b.y)**2 + (a.z-b.z)**2)

def _angle(a, b, c):
    ba=(a.x-b.x, a.y-b.y, a.z-b.z)
    bc=(c.x-b.x, c.y-b.y, c.z-b.z)
    denom=math.sqrt(sum(v*v for v in ba)*sum(v*v for v in bc))
    if denom < 1e-8: return 0.0
    cosine=max(-1.0,min(1.0,sum(x*y for x,y in zip(ba,bc))/denom))
    return math.degrees(math.acos(cosine))

def detect_gesture(lm):
    """Return LOCK_TOGGLE, FIST, PINCH, POINT, TWO_FINGERS or IDLE."""
    if len(lm) < 21: return "IDLE"
    palm=max(_dist(lm[0],lm[9]),1e-5)
    if _dist(lm[4],lm[8])/palm < 0.32: return "PINCH"
    extended=[]
    for mcp,pip,tip in ((5,6,8),(9,10,12),(13,14,16),(17,18,20)):
        extended.append(_angle(lm[mcp],lm[pip],lm[tip]) > 150.0)
    thumb_extended=_dist(lm[4],lm[5]) > 0.75*palm
    count=sum(extended)
    if count == 0 and not thumb_extended: return "FIST"
    if extended[0] and not any(extended[1:]) and thumb_extended: return "POINT"
    if extended[0] and extended[1] and not any(extended[2:]): return "TWO_FINGERS"
    if count == 4 and thumb_extended: return "LOCK_TOGGLE"
    return "IDLE"
