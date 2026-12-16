import test from "node:test";
import assert from "node:assert/strict";
import {GesturePractice} from "../src/ui/practice.mjs";

const good = {state:"recognized", label:"Thumb_Up"};
const bad = {state:"unknown", label:null};
test("hold counts once and release allows another attempt", () => {
  const p = new GesturePractice(["Thumb_Up"], 1000);
  p.select("Thumb_Up");
  assert.equal(p.observe(good, 0).score, 0);
  assert.equal(p.observe(good, 500).score, 0);
  assert.equal(p.observe(good, 1000).score, 1);
  assert.equal(p.observe(good, 2000).score, 1);
  p.observe(bad, 2100);
  p.observe(good, 2200);
  p.observe(good, 2700);
  assert.equal(p.observe(good, 3200).score, 2);
});
test("interruption and target change reset progress", () => {
  const p = new GesturePractice(["Thumb_Up", "Victory"]);
  p.select("Thumb_Up");
  p.observe(good, 0);
  p.observe({state:"multiple_hands"}, 900);
  assert.equal(p.observe(good, 1000).progress, 0);
  p.select("Victory");
  assert.equal(p.observe(good, 2000).score, 0);
  assert.throws(() => p.select("rock"), RangeError);
});
test("reset clears counters and timing", () => {
  const p = new GesturePractice(["Thumb_Up"]);
  p.select("Thumb_Up");
  p.observe(good, 100);
  p.observe(good, 600);
  p.observe(good, 1100);
  assert.equal(p.score, 1);
  p.reset();
  assert.equal(p.observe(good, 0).score, 0);
  assert.throws(() => p.observe(good, -1), RangeError);
});

test("a gap interrupts a partial hold without scoring a held gesture twice", () => {
  const p = new GesturePractice(["Thumb_Up"]);
  p.select("Thumb_Up");
  for (const t of [0, 400, 1800]) p.observe(good,t);
  assert.equal(p.score,0);
  for (const t of [2300, 2800, 5500, 6000, 6500]) p.observe(good,t);
  assert.equal(p.score,1);
  assert.equal(p.attempts,2);
  p.observe({state:"no_hand"},6600);
  assert.equal(p.observe(good,6700).progress,0);
});
