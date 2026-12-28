"""Small deterministic English command parser; no network or LLM required."""
import re
from typing import Optional

def parse_voice_command(text: str) -> Optional[str]:
    value = re.sub(r"[^a-z0-9. ]+", " ", (text or "").lower())
    value = " ".join(value.split())
    if not value:
        return None
    if re.search(r"\b(unlock|unfreeze)\b", value): return "UNLOCK"
    if re.search(r"\b(lock|freeze)\b", value): return "LOCK"
    if re.search(r"\b(clear|cancel|discard)\b", value): return "CLEAR"
    if re.search(r"\b(execute|run|confirm|do it)\b", value): return "EXECUTE"
    if re.search(r"\b(stop listening|go to sleep)\b", value): return "STOP_LISTENING"
    if re.search(r"\b(circle)\b", value) and re.search(r"\b(create|draw|make)\b", value): return "CIRCLE"
    if re.search(r"\b(rectangle|rectangular)\b", value) and re.search(r"\b(create|draw|make)\b", value): return "RECT_EXTRUDE"
    if re.search(r"\b(cut|pocket)\b", value): return "CUT"
    return None
