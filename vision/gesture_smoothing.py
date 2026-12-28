"""Temporal stabilization for frame-by-frame hand gesture predictions."""
from collections import Counter, deque
from typing import Deque, Optional

class GestureStabilizer:
    """Accept a gesture only when enough recent frames agree."""
    def __init__(self, window_size: int = 7, min_votes: int = 5):
        if window_size < 1 or not 1 <= min_votes <= window_size:
            raise ValueError("Require window_size >= 1 and 1 <= min_votes <= window_size")
        self._history: Deque[str] = deque(maxlen=window_size)
        self.min_votes = min_votes
        self.current: Optional[str] = None

    def update(self, gesture: str) -> Optional[str]:
        self._history.append(gesture)
        if len(self._history) < self._history.maxlen:
            return self.current
        candidate, votes = Counter(self._history).most_common(1)[0]
        if votes >= self.min_votes:
            self.current = candidate
        return self.current

    def reset(self) -> None:
        self._history.clear()
        self.current = None
