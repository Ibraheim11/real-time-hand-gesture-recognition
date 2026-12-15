import assert from "node:assert/strict";
import test from "node:test";
import {readFile} from "node:fs/promises";
import {classify, LABELS} from "../src/ui/browser_gesture/state.mjs";
import {Session, directions} from "../src/ui/browser_gesture/session.mjs";
import {verify} from "../src/ui/browser_gesture/model.mjs";
import {mount} from "../src/ui/browser_gesture/controller.mjs";

const sample = (categoryName,score) => ({
  landmarks:[Array.from({length:21},()=>({x:.3,y:.4}))], gestures:[[{categoryName,score}]]
});

test("seven labels, threshold, unsupported and invalid scores", () => {
  assert.deepEqual(Object.keys(directions),LABELS);
  assert.equal(LABELS.length,7);
  for (const label of LABELS) assert.equal(classify(sample(label,.5)).label,label);
  for (const score of [.49,-1,NaN,Infinity,1.1])
    assert.equal(classify(sample("Thumb_Up",score)).state,"unknown");
  assert.equal(classify(sample("rock",1)).state,"unknown");
  assert.equal(classify({landmarks:[]}).state,"no_hand");
  assert.equal(classify({landmarks:[[],[]]}).state,"multiple_hands");
  assert.equal(classify(null).state,"invalid_input");
});

test("analytics count frames separately from attempts and bound history", () => {
  const s = new Session("Thumb_Up");
  const good = classify(sample("Thumb_Up",.9));
  for(let i=0;i<=30;i++) s.record(good,i*100);
  assert.equal(s.fps,10);
  assert.equal(s.practice.score,1);
  assert.equal(s.practice.attempts,1);
  assert.equal(s.stability,1);
  for(let i=31;i<131;i++) s.record(i%2 ? {state:"unknown"} : good,i*100);
  assert.equal(s.recent.length,12);
  assert.equal(s.history.length,10);
  assert.equal(s.rejected,50);
  assert.equal(s.frequency.get("Thumb_Up"),81);
  assert.equal(new Session().frames,0);
});

test("reject bad model size and wrong SHA before initialization",async () => {
  await assert.rejects(verify(new Uint8Array(2)),/size/);
  await assert.rejects(verify(new Uint8Array(8373440)),/integrity/);
  const real = await readFile(new URL("../assets/gesture_recognizer.task", import.meta.url))
    .catch(e=>{if(e.code!=="ENOENT") throw e;});
  if(real) await verify(real);
});

test("browser lifecycle, late resources, denied permission, restart and hidden tabs", async () => {
  const events = {}, nodes = {};
  let closed = 0, stopped = 0, queued, drawn, inferred;
  const context = new Proxy({drawImage(source){drawn=source;}},{get:(o,k)=>o[k]||(()=>{})});
  const element = () => ({value:"", add(){},getContext:()=>context, pause(){}, async play(){}});
  globalThis.document = {getElementById:id=>nodes[id]??=element(),createElement:element,
    addEventListener:(name,fn)=>events[name]=fn};
  Object.assign(globalThis,{parent:{postMessage(){}}, Option:class {}, ResizeObserver:class {observe(){}},
    addEventListener:(name,fn)=>events[name]=fn,isSecureContext:true,
    requestAnimationFrame:fn=>{queued=fn;return 1;}, cancelAnimationFrame(){}});
  const model = {close(){closed++;},recognizeForVideo(frame){inferred=frame;return sample("Victory",.9);}};
  const track = {stop(){stopped++;}};
  const stream = {getVideoTracks:()=>[track],getTracks:()=>[track]};
  let load = async()=>model;
  mount(()=>load());
  const {start,stop,video,status,canvas,stats,reset} = nodes;
  Object.assign(video,{readyState:2,currentTime:0,videoWidth:320,videoHeight:240});
  Object.defineProperty(globalThis,"navigator",{configurable:true,value:{mediaDevices:{getUserMedia(){}}}});
  let resolve;
  load = () => new Promise(r=>resolve=r);
  const pending = start.onclick();
  stop.onclick();
  resolve(model);
  await pending;
  assert.equal(closed,1);
  load = async()=>{throw Error("bad model")};
  await start.onclick();
  assert.match(status.textContent,/Model unavailable/);
  load = async()=>model;
  Object.defineProperty(globalThis,"navigator",{configurable:true,value:{mediaDevices:{}}});
  navigator.mediaDevices.getUserMedia = async()=>{throw {name:"NotAllowedError"};};
  await start.onclick();
  assert.match(status.textContent,/permission denied/);
  navigator.mediaDevices.getUserMedia = () => new Promise(r=>resolve=r);
  const pendingCamera = start.onclick();
  await new Promise(r=>setImmediate(r));
  stop.onclick();
  resolve(stream);
  await pendingCamera;
  assert.equal(stopped,1);
  navigator.mediaDevices.getUserMedia = async opts=>{assert.equal(opts.audio,false);return stream;};
  await start.onclick();
  assert.equal(inferred,drawn);
  assert.match(status.textContent,/Victory/);
  assert.equal(canvas.width,320);
  reset.onclick();
  assert.match(stats.textContent,/^0 frames/);
  stop.onclick();
  queued();
  assert.equal(video.srcObject,null);
  assert.equal(canvas.width,640);
  assert.equal(nodes.confidence.textContent,"");
  assert.match(status.textContent,/stopped/);
  await start.onclick();
  document.hidden=true;
  events.visibilitychange();
  assert.equal(stopped,3);
  assert.equal(closed,5);
  assert.equal(start.disabled,false);
});
