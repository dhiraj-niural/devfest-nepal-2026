const byId = id => document.getElementById(id);
const fields = ["merchant", "date", "currency", "total"];
const inspect = document.querySelector("details");
const pause = ms => new Promise(resolve => setTimeout(resolve, ms));
let mode = "live";
const dropFirstTotal = true;

function stage(badge, status, detail, tone = "") {
  byId("badge").className = tone;
  byId("badge").textContent = badge;
  byId("status").textContent = status;
  byId("detail").textContent = detail;
}

function reset(next) {
  mode = next;
  for (const key of ["live", "replay"]) {
    byId(key).setAttribute("aria-pressed", key === mode);
  }
  for (const key of fields) {
    byId(key).value = "";
    byId(key).className = "";
  }
  inspect.hidden = true;
  inspect.open = false;
  const replay = mode === "replay";
  byId("source").textContent = replay ? "Replay · Recorded Gemma 4 E2B call" : "Gemma 4 E2B · Local vision";
  byId("speedLabel").textContent = replay ? "HISTORICAL CALL" : "MODEL REQUEST";
  byId("elapsed").textContent = byId("speed").textContent = "—";
  byId("start").textContent = replay ? "Replay recorded call →" : "Fill from receipt →";
  stage("Empty", replay ? "Replay · No live inference" : "Ready to read the image",
        dropFirstTotal ? "The demo will intentionally drop the first total." : "All writes enabled.");
}

// Acknowledgement alone can't prove that the input held its value.
function write(key, value, drop = false) {
  if (!drop) byId(key).value = value;
  return "accepted";
}

function readBack(expected, trace) {
  const actual = Object.fromEntries(fields.map(key => [key, byId(key).value]));
  const missing = fields.filter(key => actual[key] !== expected[key]);
  trace.push({actual, missing});
  return missing;
}

async function fillExpense(args, trace) {
  const expected = {...args, total: args.total.toFixed(2)};
  stage("Filling", "fill_expense · 4 fields", "The browser applies the tool arguments.");
  for (const key of fields) {
    byId(key).className = "writing";
    trace.push({key, value: expected[key], result: write(key, expected[key], dropFirstTotal && key === "total")});
    await pause(285);
    byId(key).className = "";
  }
  const missing = readBack(expected, trace);
  if (missing.length) {
    for (const key of missing) byId(key).className = "lost";
    stage("Check failed", "Accepted, but the total is blank", "Read-back caught the dropped field. Reusing the same call…", "warn");
    await pause(1300);
    for (const key of missing) {
      byId(key).className = "writing";
      trace.push({retry: key, result: write(key, expected[key])});
    }
    if (readBack(expected, trace).length) throw Error("Read-back failed after one retry.");
  }
  return missing.length;
}

async function start() {
  reset(mode);
  const live = mode === "live";
  const began = performance.now();
  const controls = document.querySelectorAll("button");
  controls.forEach(el => el.disabled = true);
  fields.forEach(key => byId(key).readOnly = true);
  byId("start").textContent = live ? "Reading image…" : "Loading replay…";
  stage("Reading", live ? "Gemma 4 E2B is reading the image" : "Loading a recorded tool call",
        live ? "One local request to Ollama" : "No live inference");
  document.body.classList.add("reading");
  let received = false;
  try {
    const res = await fetch("/" + mode, {method: "POST"});
    if (!res.ok) throw Error();
    const result = await res.json();
    received = true;
    byId("speed").textContent = result.ms + " ms";
    document.body.classList.remove("reading");
    byId("start").textContent = "Filling and checking…";
    const trace = [];
    const call = result.calls[0].function;
    if (call.name !== "fill_expense") throw Error("Unexpected tool.");
    const retries = await fillExpense(call.arguments, trace);
    byId("elapsed").textContent = ((performance.now() - began) / 1000).toFixed(2) + " s";
    stage("4 / 4 match", retries ? "Total restored · Ready for review" : "Ready for review",
          (live ? "1 model call" : "1 recorded call") +
          (retries ? " · 1 field retry" : " · No retries") + " · 0 extra model calls", "good");
    document.querySelector("pre").textContent = JSON.stringify({result, trace}, null, 2);
    inspect.hidden = false;
  } catch (error) {
    stage("Stopped", received ? error.message : live ? "Live call failed" : "Replay unavailable",
          received ? "Review the fields manually." : live ? "Check Ollama and the model tag, or select Replay." : "Check the recording and image.", "warn");
  } finally {
    document.body.classList.remove("reading");
    fields.forEach(key => byId(key).readOnly = false);
    controls.forEach(el => el.disabled = false);
    byId("start").textContent = live ? "Run again ↻" : "Replay again ↻";
  }
}

if (!dropFirstTotal) reset(mode);
byId("start").onclick = start;
for (const key of ["live", "replay"]) byId(key).onclick = () => reset(key);
for (const key of fields) byId(key).oninput = () => {
  fields.forEach(id => byId(id).className = "");
  stage("Edited", "Draft changed by hand", "Check your edits against the receipt.");
};
