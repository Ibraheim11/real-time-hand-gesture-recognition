const VERSION = "0.10.21";
const CDN = `https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@${VERSION}`;
const HASH = "97952348cf6a6a4915c2ea1496b4b37ebabc50cbbf80571435643c455f2b0482";

export async function verify(bytes) {
  if (bytes.byteLength !== 8373440) throw Error("Unexpected model size");
  const digest = await crypto.subtle.digest("SHA-256",bytes);
  const hash = Array.from(new Uint8Array(digest), b => b.toString(16).padStart(2,"0")).join("");
  if (hash !== HASH) throw Error("Model integrity check failed");
}

export async function loadModel(runningMode,signal) {
  const {FilesetResolver, GestureRecognizer} = await import(`${CDN}/vision_bundle.mjs`);
  const response = await fetch("./gesture_recognizer.task",{signal});
  if (!response.ok) throw Error("Model unavailable");
  const bytes = await response.arrayBuffer();
  await verify(bytes);
  const files = await FilesetResolver.forVisionTasks(`${CDN}/wasm`);
  signal.throwIfAborted();
  return GestureRecognizer.createFromOptions(files, {
    baseOptions:{modelAssetBuffer:new Uint8Array(bytes),delegate:"CPU"},runningMode,numHands:2
  });
}
