const LANGUAGES = [
  // Indian languages first
  { code: "hi", name: "Hindi",              group: "Indian" },
  { code: "ta", name: "Tamil",              group: "Indian" },
  { code: "te", name: "Telugu",             group: "Indian" },
  { code: "kn", name: "Kannada",            group: "Indian" },
  { code: "ml", name: "Malayalam",          group: "Indian" },
  { code: "mr", name: "Marathi",            group: "Indian" },
  { code: "gu", name: "Gujarati",           group: "Indian" },
  { code: "pa", name: "Punjabi",            group: "Indian" },
  { code: "bn", name: "Bengali",            group: "Indian" },
  { code: "or", name: "Odia",               group: "Indian" },   // gTTS maps to 'ory'
  { code: "as", name: "Assamese",           group: "Indian" },   // gTTS falls back to Hindi
  { code: "ur", name: "Urdu",               group: "Indian" },
  { code: "ne", name: "Nepali",             group: "Indian" },
  { code: "si", name: "Sinhala",            group: "Indian" },
  // International
  { code: "es", name: "Spanish",            group: "International" },
  { code: "fr", name: "French",             group: "International" },
  { code: "de", name: "German",             group: "International" },
  { code: "ar", name: "Arabic",             group: "International" },
  { code: "pt", name: "Portuguese",         group: "International" },
  { code: "ja", name: "Japanese",           group: "International" },
  { code: "zh-CN", name: "Chinese (Simplified)", group: "International" },
  { code: "ko", name: "Korean",             group: "International" },
  { code: "it", name: "Italian",            group: "International" },
  { code: "ru", name: "Russian",            group: "International" },
  { code: "tr", name: "Turkish",            group: "International" },
  { code: "nl", name: "Dutch",              group: "International" },
  { code: "pl", name: "Polish",             group: "International" },
  { code: "id", name: "Indonesian",         group: "International" },
  { code: "vi", name: "Vietnamese",         group: "International" },
  { code: "th", name: "Thai",               group: "International" },
  { code: "sv", name: "Swedish",            group: "International" },
];

let selectedFiles = [];
let eventSource = null;

// ---------- Init ----------

function init() {
  buildLangGrid();

  document.getElementById("lang-search").addEventListener("input", e => buildLangGrid(e.target.value));
  document.getElementById("file-input").addEventListener("change", e => addFiles(e.target.files));
  document.getElementById("folder-input").addEventListener("change", e => addFiles(e.target.files));

  // Drop zone
  const dz = document.getElementById("drop-zone");
  dz.addEventListener("click", () => document.getElementById("file-input").click());
  dz.addEventListener("dragover", e => { e.preventDefault(); dz.classList.add("drag-over"); });
  dz.addEventListener("dragleave", () => dz.classList.remove("drag-over"));
  dz.addEventListener("drop", e => {
    e.preventDefault();
    dz.classList.remove("drag-over");
    addFiles(e.dataTransfer.files);
  });
}

// ---------- Language Grid ----------

function buildLangGrid(filter = "") {
  const grid = document.getElementById("lang-grid");
  grid.innerHTML = "";

  const query = filter.trim().toLowerCase();
  const visible = LANGUAGES.filter(l =>
    l.name.toLowerCase().includes(query) || l.code.toLowerCase().includes(query)
  );

  if (visible.length === 0) {
    grid.innerHTML = '<span class="no-results">No languages found</span>';
    return;
  }

  // Group headers
  const groups = [...new Set(visible.map(l => l.group))];
  groups.forEach(group => {
    const groupLangs = visible.filter(l => l.group === group);

    const header = document.createElement("div");
    header.className = "lang-group-header";
    header.textContent = group + " Languages";
    grid.appendChild(header);

    const row = document.createElement("div");
    row.className = "lang-row";
    groupLangs.forEach(lang => {
      const item = document.createElement("div");
      item.className = "lang-item";
      item.dataset.code = lang.code;
      // Preserve checked state across re-renders
      const alreadyChecked = document.getElementById("lang-" + lang.code)?.checked ||
        getSelectedLangs().includes(lang.code);
      item.innerHTML = `
        <input type="checkbox" id="lang-${lang.code}" value="${lang.code}" ${alreadyChecked ? "checked" : ""} />
        <label for="lang-${lang.code}">${lang.name}</label>
      `;
      if (alreadyChecked) item.classList.add("selected");
      item.addEventListener("click", () => toggleLang(item));
      row.appendChild(item);
    });
    grid.appendChild(row);
  });
}

function toggleLang(item) {
  const cb = item.querySelector("input[type=checkbox]");
  cb.checked = !cb.checked;
  item.classList.toggle("selected", cb.checked);
}

function selectAllLangs() {
  document.querySelectorAll(".lang-item").forEach(item => {
    item.querySelector("input").checked = true;
    item.classList.add("selected");
  });
}

function clearAllLangs() {
  document.querySelectorAll(".lang-item").forEach(item => {
    item.querySelector("input").checked = false;
    item.classList.remove("selected");
  });
}

function getSelectedLangs() {
  return [...document.querySelectorAll(".lang-item input:checked")].map(cb => cb.value);
}

// ---------- File Handling ----------

function addFiles(fileList) {
  const videoExts = [".mp4", ".mkv", ".avi", ".mov", ".webm"];
  Array.from(fileList).forEach(f => {
    const ext = f.name.slice(f.name.lastIndexOf(".")).toLowerCase();
    if (!videoExts.includes(ext)) return;
    if (selectedFiles.some(sf => sf.name === f.name && sf.size === f.size)) return;
    selectedFiles.push(f);
  });
  renderFileList();
}

function removeFile(index) {
  selectedFiles.splice(index, 1);
  renderFileList();
}

function renderFileList() {
  const list = document.getElementById("file-list");
  list.innerHTML = "";
  if (selectedFiles.length === 0) {
    list.innerHTML = '<span style="font-family:\'Share Tech Mono\',monospace;font-size:11px;color:var(--text-dim);letter-spacing:0.1em;">NO FILES LOADED</span>';
    return;
  }
  selectedFiles.forEach((f, i) => {
    const item = document.createElement("div");
    item.className = "file-item";
    item.innerHTML = `
      <span class="file-icon">&#9654;</span>
      <span class="file-name">${f.name}</span>
      <span class="file-size">${formatSize(f.size)}</span>
      <button class="remove-btn" onclick="removeFile(${i})">&#10005;</button>
    `;
    list.appendChild(item);
  });
}

function formatSize(bytes) {
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + " KB";
  return (bytes / 1024 / 1024).toFixed(1) + " MB";
}

// ---------- Dubbing ----------

async function startDubbing() {
  const langs = getSelectedLangs();
  if (selectedFiles.length === 0) { alert("Please select at least one video."); return; }
  if (langs.length === 0) { alert("Please select at least one language."); return; }

  const outputDir = document.getElementById("output-dir").value.trim() || "dubbed_output";

  // We need file paths — since browser security doesn't give us full paths,
  // we send file names and rely on the user having set matching paths,
  // OR we upload via FormData. Here we use FormData to upload files.
  const formData = new FormData();
  selectedFiles.forEach(f => formData.append("videos", f));
  formData.append("languages", JSON.stringify(langs));
  formData.append("output_dir", outputDir);

  setUI("running");
  document.getElementById("progress-section").style.display = "block";
  document.getElementById("job-list").innerHTML = "";
  setOverall(0);
  log("Starting dubbing job...", "info");

  // Upload files first
  let videoNames;
  try {
    const uploadRes = await fetch("/api/upload", {
      method: "POST",
      body: formData,
    });
    const uploadData = await uploadRes.json();
    if (!uploadRes.ok) throw new Error(uploadData.error || "Upload failed");
    videoNames = uploadData.paths;
  } catch (err) {
    log("Upload error: " + err.message, "error");
    setUI("idle");
    return;
  }

  // Start dubbing
  try {
    const res = await fetch("/api/start", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ videos: videoNames, languages: langs, output_dir: outputDir }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "Start failed");
  } catch (err) {
    log("Error: " + err.message, "error");
    setUI("idle");
    return;
  }

  // Listen for SSE progress
  if (eventSource) eventSource.close();
  eventSource = new EventSource("/api/progress");
  eventSource.onmessage = e => handleEvent(JSON.parse(e.data));
  eventSource.onerror = () => {
    log("Connection lost.", "error");
    setUI("idle");
  };
}

function handleEvent(event) {
  if (event.type === "ping") return;

  if (event.type === "step") {
    const key = `${event.video}__${event.language}`;
    updateJobCard(key, event.video, event.language, event.step, event.percent);
    log(`[${event.video}][${event.language}] ${event.step} (${event.percent}%)`, "info");
    if (event.output) {
      log(`Saved: ${event.output}`, "success");
    }
  }

  if (event.type === "error") {
    log(`[${event.video}][${event.language}] ERROR: ${event.message}`, "error");
  }

  if (event.type === "overall") {
    setOverall(event.percent);
  }

  if (event.type === "done") {
    log("All done!", "success");
    setOverall(100);
    setUI("idle");
    if (eventSource) { eventSource.close(); eventSource = null; }
  }

  if (event.type === "cancelled") {
    log("Cancelled.", "info");
    setUI("idle");
    if (eventSource) { eventSource.close(); eventSource = null; }
  }
}

async function cancelDubbing() {
  await fetch("/api/cancel", { method: "POST" });
  log("Cancellation requested...", "info");
}

// ---------- UI Helpers ----------

function setUI(state) {
  const startBtn = document.getElementById("start-btn");
  const cancelBtn = document.getElementById("cancel-btn");
  startBtn.disabled = state === "running";
  cancelBtn.disabled = state !== "running";
}

function setOverall(pct) {
  document.getElementById("overall-bar").style.width = pct + "%";
  document.getElementById("overall-pct").textContent = pct + "%";
}

function updateJobCard(key, videoName, lang, step, percent) {
  let card = document.getElementById("job-" + key);
  if (!card) {
    card = document.createElement("div");
    card.className = "job-item";
    card.id = "job-" + key;
    card.innerHTML = `
      <div class="job-header">
        <span class="job-name">${videoName}</span>
        <span class="job-lang">${lang}</span>
      </div>
      <div class="job-step" id="step-${key}"></div>
      <div class="progress-bar-wrap" style="margin-top:4px">
        <div class="progress-bar" id="bar-${key}" style="width:0%"></div>
      </div>
    `;
    document.getElementById("job-list").appendChild(card);
  }
  document.getElementById("step-" + key).textContent = step;
  document.getElementById("bar-" + key).style.width = percent + "%";
}

function log(msg, type = "") {
  const logEl = document.getElementById("log");
  const line = document.createElement("div");
  line.className = "log-line" + (type ? " log-" + type : "");
  const ts = new Date().toLocaleTimeString();
  line.textContent = `[${ts}] ${msg}`;
  logEl.appendChild(line);
  logEl.scrollTop = logEl.scrollHeight;
}

init();
