"""Per-run metadata only. Called under the video processor lock."""

from collections import Counter, deque


class SessionStats:
    def __init__(self, target=None):
        self.target = target
        self.history = deque(maxlen=10)
        self.recent = deque(maxlen=12)
        self.frequency = Counter()
        self.rejected = self.attempts = self.successes = 0
        self.interrupt()

    def interrupt(self):
        self.last = self.since = None
        self.progress = 0.0
        self.recent.clear()

    def observe(self, result, now):
        label = result["label"] if result["state"] == "recognized" else None
        gap = self.last is not None and now - self.last > 0.5
        if gap:
            self.recent.clear()
        if label:
            if not self.recent or label != self.recent[-1]:
                self.history.append(label)
            self.frequency[label] += 1
        elif result["state"] in {"unknown", "multiple_hands", "invalid_landmarks"}:
            self.rejected += 1
        self.recent.append(label)
        self.last = now
        if not label or label != self.target:
            self.since = None
            self.progress = 0.0
        elif self.progress < 1:
            if gap or self.since is None:
                self.since = now
                self.attempts += 1
            self.progress = min(1.0, now - self.since)
            if self.progress == 1:
                self.successes += 1

    def snapshot(self):
        stable = self.recent and self.recent[-1]
        return {
            "recognized": self.frequency.total(),
            "rejected": self.rejected,
            "frequency": dict(self.frequency),
            "history": list(self.history),
            "stability": self.recent.count(stable) / len(self.recent) if stable else 0.0,
            "target": self.target,
            "progress": self.progress,
            "attempts": self.attempts,
            "successes": self.successes,
        }
