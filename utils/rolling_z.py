import numpy as np
from collections import deque

class RollingZ:
    def __init__(self, window):
        self.window = int(window)
        self.buf = deque(maxlen=self.window)

    def push(self, v):
        self.buf.append(float(v))

    def ready(self):
        return len(self.buf) >= 10  # need some history for a stable std

    def z(self, v):
        if not self.buf:
            return 0.0
        arr = np.array(self.buf, dtype=float)
        mu = arr.mean()
        sd = arr.std(ddof=1) if len(arr) > 1 else 0.0
        if sd <= 1e-12:
            return 0.0
        return (float(v) - mu) / sd