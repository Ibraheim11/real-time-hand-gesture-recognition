// Session-only practice state; no images, model changes or network access.
export class GesturePractice {
  constructor(labels, holdMs = 1000) {
    if (!Array.isArray(labels) || !labels.length || !Number.isFinite(holdMs) || holdMs <= 0)
      throw new TypeError("Valid labels and hold duration required");
    this.labels = new Set(labels);
    this.holdMs = holdMs;
    this.target = null;
    this.reset();
  }
  reset() {
    this.score = 0;
    this.since = null;
    this.latched = false;
    this.last = null;
  }
  select(target) {
    if (!this.labels.has(target)) throw new RangeError("Unsupported target");
    this.target = target;
    this.reset();
  }
  observe(prediction, now) {
    if (!Number.isFinite(now) || (this.last !== null && now < this.last))
      throw new RangeError("Monotonic timestamp required");
    this.last = now;
    const match = this.target !== null && prediction?.state === "recognized"
      && prediction.label === this.target;
    if (!match) {
      this.since = null;
      this.latched = false;
    } else if (this.since === null) {
      this.since = now;
    }
    const progress = match ? Math.min(1, (now - this.since) / this.holdMs) : 0;
    if (progress === 1 && !this.latched) {
      this.score++;
      this.latched = true;
    }
    return {target: this.target, score: this.score, progress, complete: this.latched};
  }
}
