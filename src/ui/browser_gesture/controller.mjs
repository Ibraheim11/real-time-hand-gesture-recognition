import {classify, LABELS, stopTracks} from "./state.mjs";
import {Session, directions} from "./session.mjs";
// Each Streamlit component iframe owns exactly one controller.
export function mount(loadModel) {

  const el = id => document.getElementById(id);
  const video = el("video"), canvas = el("canvas"), status = el("status");
  const start = el("start"), stop = el("stop"), example = el("example");
  const target = el("target"), progress = el("progress");
  const ctx = canvas.getContext("2d");
  const frame = document.createElement("canvas");
  const frameCtx = frame.getContext("2d");
  const EDGES = [
    [0,1],[1,2],[2,3],[3,4],[0,5],[5,6],[6,7],[7,8],
    [5,9],[9,10],[10,11],[11,12],[9,13],[13,14],[14,15],[15,16],
    [13,17],[0,17],[17,18],[18,19],[19,20]
  ];
  function message(type, extras={}) { parent.postMessage({isStreamlitMessage:true,type,...extras},"*"); }

  message("streamlit:componentReady", {apiVersion:1});
  new ResizeObserver(() => message("streamlit:setFrameHeight", {
    height: Math.ceil(document.body.getBoundingClientRect().height)
  })).observe(document.body);

  let current = null, session;
  const title = label => label.replaceAll("_"," ");
  for (const label of LABELS) target.add(new Option(title(label),label));

  function updateStats() {
    const {frames, fps, recognized, rejected, stability, frequency, history, practice} = session;
    el("stats").textContent = [
      frames + " frames", (frames > 1 ? fps.toFixed(1) : "—") + " FPS",
      recognized + " recognized", rejected + " rejected",
      Math.round(100 * (stability || 0)) + "% recent stability"
    ].join(" · ");
    el("frequency").textContent = "Frames by gesture · " + ([...frequency].map(([k,n]) => title(k)+" "+n).join(" · ") || "—");
    el("history").textContent = "Recent sequence · " + (history.map(title).join(" → ") || "—");
    const score = `${practice.score} successes / ${practice.attempts} attempts` + (practice.latched ? " · Release to repeat" : "");
    if (el("score").textContent !== score) el("score").textContent = score;
  }

  function resetSession() {
    session = new Session(target.value);
    el("tip").textContent = target.value ? directions[target.value]+" Hold for one second." : "Choose a target for guided practice. Changing it resets the session.";
    progress.value = 0;
    updateStats();
  }
  target.onchange = el("reset").onclick = resetSession;
  resetSession();

  function clearPreview() {
    // Reset backing buffers as well as any saved drawing transforms.
    canvas.width = 640;
    canvas.height = 480;
    frame.width = frame.height = 0;
    el("confidence").textContent = "";
  }

  function halt(text="Camera stopped. Start again for a new session.") {
    const run = current;
    current = null;
    if (run) {
      run.abort.abort();
      cancelAnimationFrame(run.raf);
      stopTracks(run.stream);
      try { run.model?.close(); } catch { /* The camera has already been released. */ }
    }
    video.pause();
    video.srcObject = null;
    clearPreview();
    resetSession();
    start.disabled = example.disabled = false;
    stop.disabled = true;
    status.textContent = text;
  }

  function draw(result) {
    ctx.clearRect(0,0,canvas.width,canvas.height);
    ctx.save();
    // Mirror pixels and normalized landmarks together, exactly once. Inference
    // receives original pixels; CSS scales the composite without cropping.
    ctx.translate(canvas.width,0);ctx.scale(-1,1);
    ctx.drawImage(frame,0,0,canvas.width,canvas.height);
    for (const hand of result.landmarks) {
      ctx.strokeStyle="#22d3ee";ctx.lineWidth=3;
      for (const [a,b] of EDGES) {
        ctx.beginPath();
        ctx.moveTo(hand[a].x * canvas.width, hand[a].y * canvas.height);
        ctx.lineTo(hand[b].x * canvas.width, hand[b].y * canvas.height);
        ctx.stroke();
      }
      ctx.fillStyle="white";
      for (const p of hand) {
        ctx.beginPath();
        ctx.arc(p.x * canvas.width, p.y * canvas.height, 3, 0, 2*Math.PI);
        ctx.fill();
      }
    }
    ctx.restore();
  }

  function show(prediction) {
    const text = prediction.label ? "Recognized · "+title(prediction.label) :
      ({no_hand:"No hand detected", multiple_hands:"Show one hand", unknown:"Unknown gesture"})[prediction.state] || "Invalid frame";
    if (status.textContent !== text) status.textContent = text;
    el("confidence").textContent = prediction.confidence === null ? "" :
      "Pretrained score · "+(prediction.confidence*100).toFixed(1)+"%";
  }

  function loop(run) {
    if (current !== run) return;
    let failure = "Camera frame unavailable";
    try {
      if (video.readyState >= 2 && video.currentTime !== run.lastTime) {
        run.lastTime = video.currentTime;
        run.lastFrame = performance.now();
        if (!video.videoWidth || !video.videoHeight) throw Error();
        if (frame.width !== video.videoWidth || frame.height !== video.videoHeight) {
          canvas.width = frame.width = video.videoWidth;
          canvas.height = frame.height = video.videoHeight;
        }
        // Inference and the mirrored composite use exactly the same frozen pixels.
        frameCtx.drawImage(video,0,0);
        failure = "MediaPipe inference failed";
        const result = run.model.recognizeForVideo(frame,performance.now());
        const prediction = classify(result);
        failure = "Preview rendering failed";
        draw(result);
        show(prediction);
        const now = performance.now();
        progress.value = session.record(prediction,now).progress;
        if (now - run.updated >= 200) {
          updateStats();
          run.updated = now;
        }
      }
      if (performance.now() - run.lastFrame > 5000) {
        halt("Camera stopped sending frames. Check the camera and restart.");
        return;
      }
      run.raf = requestAnimationFrame(() => loop(run));
    } catch { halt(failure+". Restart or use a snapshot."); }
  }

  async function still(run) {
    const response = await fetch("./thumb_up.jpg", {signal:run.abort.signal});
    if (!response.ok) throw Error();
    const image = await createImageBitmap(await response.blob());
    try {
      if (current !== run) return;
      const prediction = classify(run.model.recognize(image));
      canvas.width=image.width;
      canvas.height=image.height;
      ctx.drawImage(image,0,0);
      show(prediction);
      status.textContent = "Official example · "+status.textContent;
      run.model.close();
      run.model = null;
      start.disabled = example.disabled = false;
    } finally { image.close(); }
  }

  async function begin(isExample) {
    halt("Loading verified MediaPipe model and WASM…");
    const run = {abort:new AbortController(), lastTime:-1, updated:-Infinity};
    current = run;
    start.disabled = example.disabled = true;
    stop.disabled = false;
    let failure = "Model unavailable or integrity check failed. Retry or use image upload.";
    try {
      if (!isExample && (!isSecureContext || !navigator.mediaDevices?.getUserMedia ||
          document.permissionsPolicy?.allowsFeature?.("camera") === false)) {
        halt("Enable camera access on HTTPS or localhost, or use an uploaded image.");
        return;
      }
      const model = await loadModel(isExample ? "IMAGE" : "VIDEO",run.abort.signal);
      if (current !== run) { model.close(); return; }
      run.model = model;
      if (isExample) {
        failure = "Example unavailable. Check the example asset or try an upload.";
        await still(run);
        return;
      }
      status.textContent = "Allow camera access in your browser. Stop cancels startup.";
      failure = "Camera unavailable. Close other camera apps or use an image.";
      const stream = await navigator.mediaDevices.getUserMedia({
        video:{width:{ideal:640},height:{ideal:480},frameRate:{ideal:15}},audio:false
      });
      if (current !== run) { stopTracks(stream); return; }
      run.stream = stream;
      for (const track of stream.getVideoTracks()) {
        track.onended = () => { if (current === run) halt("Camera disconnected. Reconnect and start again."); };
      }
      video.srcObject = stream;
      await video.play();
      if (current === run) {
        status.textContent = "Waiting for the first frame…";
        run.lastFrame = performance.now();
        loop(run);
      }
    } catch (error) {
      if (current === run) halt(error.name === "NotAllowedError" ?
        "Camera permission denied. Allow camera access in site settings and try again." : failure);
    }
  }

  start.onclick = () => begin(false);
  example.onclick = () => begin(true);
  stop.onclick = () => halt();
  addEventListener("pagehide", () => halt());
  document.addEventListener("visibilitychange", () => {
    if (document.hidden) halt("Camera stopped while hidden. Start again to resume.");
  });
}
