import {GesturePractice} from "./practice.mjs";
import {LABELS} from "./state.mjs";

export const directions = {
  Closed_Fist: "Curl all fingers into a fist.",
  Open_Palm: "Face your palm toward the camera and spread your fingers.",
  Pointing_Up: "Point your index finger up and curl the others.",
  Thumb_Down: "Make a fist with the thumb pointing down.",
  Thumb_Up: "Make a fist with the thumb pointing up.",
  Victory: "Spread your index and middle fingers in a V.",
  ILoveYou: "Extend your thumb, index and little finger. Fold the middle and ring fingers."
};

export class Session {
  constructor(target = "") {
    this.practice = new GesturePractice(LABELS);
    if (target) this.practice.select(target);
    this.frequency = new Map();
    this.history = [];
    this.recent = [];
    this.frames = this.recognized = this.rejected = this.fps = 0;
  }

  record(prediction, now) {
    const hold = this.practice.observe(prediction, now);
    if (!this.frames++) this.first = now;
    if (now > this.first) this.fps = (this.frames - 1) * 1000 / (now - this.first);
    if (now - this.last > 500) this.recent = [];
    this.last = now;
    const label = prediction.state === "recognized" ? prediction.label : null;
    if (label && LABELS.includes(label)) {
      this.recognized++;
      this.frequency.set(label, (this.frequency.get(label) || 0) + 1);
      if (this.recent.at(-1) !== label) {
        this.history.push(label);
        if (this.history.length > 10) this.history.shift();
      }
    } else if (["unknown", "multiple_hands", "invalid_landmarks"].includes(prediction.state)) {
      this.rejected++;
    }
    this.recent.push(label);
    if (this.recent.length > 12) this.recent.shift();
    this.stability = label ? this.recent.filter(x => x === label).length / this.recent.length : 0;
    return hold;
  }
}
