const video = document.getElementById("webcam");
const cameraAlert = document.getElementById("cameraAlert");
const demoSign = document.getElementById("demoSign");
let stream = null;
let lastSpoken = "";
let lastResult = { label: null };

function setResult(data) {
  const status = data.status || "idle";
  document.getElementById("statusPill").textContent = status.replace("_", " ");
  document.getElementById("predLabel").textContent = data.label || "—";
  document.getElementById("predConf").textContent = data.label ? "Demo placeholder" : "None";
  document.getElementById("predMessage").textContent = data.message || data.error || "";
  if (data.label && data.status === "demo") {
    lastResult = { label: data.label };
  }
}

async function ensureCamera() {
  if (stream) return true;
  if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
    showAlert(cameraAlert, "This browser does not support webcam access.", "warning");
    return false;
  }
  try {
    stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: "user" }, audio: false });
    video.srcObject = stream;
    cameraAlert.classList.add("d-none");
    return true;
  } catch (err) {
    const denied = err && (err.name === "NotAllowedError" || err.name === "PermissionDeniedError");
    showAlert(
      cameraAlert,
      denied
        ? "Camera permission was denied. Allow webcam access in the browser and press Start again."
        : `Could not start the webcam: ${err.message || err.name}`,
      "warning"
    );
    return false;
  }
}

function stopCamera() {
  if (!stream) return;
  stream.getTracks().forEach((track) => track.stop());
  stream = null;
  video.srcObject = null;
}

document.getElementById("startBtn").addEventListener("click", async () => {
  const camOk = await ensureCamera();
  if (!camOk) return;
  const started = await api("/api/recognize/start", { method: "POST" });
  setResult({ status: "demo", message: started.message, label: null });
});

document.getElementById("stopBtn").addEventListener("click", async () => {
  const data = await api("/api/recognize/stop", { method: "POST" });
  stopCamera();
  setResult(data);
});

document.getElementById("clearBtn").addEventListener("click", async () => {
  const data = await api("/api/recognize/clear", { method: "POST" });
  stopCamera();
  lastResult = { label: null };
  setResult({ ...data, status: "idle" });
});

document.getElementById("demoBtn").addEventListener("click", async () => {
  const data = await api("/api/recognize/demo", {
    method: "POST",
    body: { sign_name: demoSign.value },
  });
  setResult(data);
});

document.getElementById("speakBtn").addEventListener("click", () => {
  if (!lastResult.label) return;
  lastSpoken = lastResult.label;
  speakText(lastSpoken);
});
document.getElementById("replayBtn").addEventListener("click", () => speakText(lastSpoken || lastResult.label));
document.getElementById("stopSpeakBtn").addEventListener("click", stopSpeech);

document.getElementById("saveBtn").addEventListener("click", async () => {
  if (!lastResult.label) return;
  await api("/api/history", {
    method: "POST",
    body: { recognized_text: lastResult.label, confidence: 0 },
  });
});

document.getElementById("addSentenceBtn").addEventListener("click", async () => {
  if (!lastResult.label) return;
  await api("/api/sentence/add", { method: "POST", body: { word: lastResult.label } });
});

api("/api/signs").then((data) => {
  demoSign.innerHTML = (data.signs || [])
    .map((sign) => `<option value="${sign.sign_name}">${sign.sign_name}</option>`)
    .join("");
});

api("/api/recognize/status").then((data) => {
  document.getElementById("modelStatus").textContent = data.message;
});
