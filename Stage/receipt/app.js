const byId = id => document.getElementById(id);
const fields = ["merchant", "date", "currency", "total"];
const inspect = document.querySelector("details");
const command = byId("command");
const pointer = byId("pointer");
const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
const pause = ms => new Promise(resolve => setTimeout(resolve, reduced ? 0 : ms));
let mode = LIVE ? "live" : "replay";
if (!LIVE) byId("live").hidden = true;

function stage(badge, status, detail, tone = "") {
  byId("badge").className = tone;
  byId("badge").textContent = badge;
  byId("status").textContent = status;
  byId("detail").textContent = detail;
}

function reset(next) {
  mode = next;
  const replay = mode === "replay";
  for (const key of ["live", "replay"]) {
    byId(key).setAttribute("aria-pressed", key === mode);
  }
  for (const key of fields) {
    byId(key).value = "";
    byId(key).className = "";
  }
  inspect.hidden = true;
  inspect.open = false;
  command.readOnly = replay;
  if (replay) command.value = command.placeholder;
  byId("source").textContent = replay ? "Gemma 4 E2B · Recorded" : "Gemma 4 E2B · Local vision · $0 external API fee";
  byId("speedLabel").textContent = replay ? "Past request" : "Model request";
  byId("tokenLabel").textContent = replay ? "Past tokens" : "Tokens";
  byId("callLabel").textContent = replay ? "Recorded calls" : "Model calls";
  byId("calls").textContent = byId("tokens").textContent = byId("speed").textContent = "—";
  byId("start").textContent = replay ? "Replay ↑" : "Run ↑";
  stage("Empty", replay ? "Replay · No live inference" : "Ready to read the receipt",
        "Watch the total as the form fills in.");
}

// The pointer illustrates DOM writes. Coordinates on this fixed receipt are in style.css.
function point(element, x, y) {
  const rect = element.getBoundingClientRect();
  return "translate(" + (rect.left + x * rect.width) + "px," + (rect.top + y * rect.height) + "px)";
}

function appear() {
  pointer.style.transform = point(byId("start"), .48, .58);
  pointer.classList.add("moving");
}

async function travel(target, x, y, duration) {
  if (reduced || pointer.offsetWidth === 0) return;
  const from = pointer.style.transform;
  const to = point(target, x, y);
  const move = pointer.animate([{transform: from}, {transform: to}], {
    duration, easing: "cubic-bezier(.32,0,.1,1)"
  });
  pointer.style.transform = to;
  await move.finished;
}

async function write(key, value, drop = false) {
  const field = byId(key);
  const mark = byId("src-" + key);
  mark.className = "active";
  await travel(mark, .9, .82, 235);
  await pause(110);
  await travel(field, .75, .66, 260);
  field.className = "writing";
  field.value = "";
  for (const character of value) {
    field.value += character;
    await pause(25);
  }
  await pause(135);
  if (drop) field.value = "";
  field.className = mark.className = "";
  return "accepted";
}

async function readBack(expected, trace) {
  const actual = {};
  const missing = [];
  for (const key of fields) {
    const field = byId(key);
    actual[key] = field.value;
    if (actual[key] === expected[key]) {
      field.className = "checked";
    } else {
      missing.push(key);
      field.className = "lost";
    }
    await pause(100);
  }
  trace.push({actual, missing});
  return missing;
}

async function fillExpense(args, trace, drop) {
  const expected = {...args, total: args.total.toFixed(2)};
  for (const [index, key] of fields.entries()) {
    stage("Filling", "Filling " + key + " · " + (index + 1) + " of 4",
          mode === "live" ? "One local request" : "One recorded request");
    const result = await write(key, expected[key], drop && key === "total");
    trace.push({key, value: expected[key], result});
  }
  stage("Checking", "Checking all four fields", "Comparing draft values with the tool call.");
  const missing = await readBack(expected, trace);
  if (missing.length) {
    stage("Total missing", "The tool reported success.",
          "The total is still blank. Should we ask Gemma again?", "warn");
    const decide = document.createElement("button");
    decide.textContent = "Restore the missing total →";
    decide.style.cssText = "display:block;margin-top:.6em;background:#5634bd;color:white;padding:.65em 1em;border-radius:.5em";
    byId("detail").append(decide);
    await new Promise(resolve=>decide.onclick=resolve);
    stage("Repairing", "Restoring the total", "Reusing the same value · No new model call");
    for (const key of missing) {
      trace.push({retry: key, result: await write(key, expected[key])});
    }
    if ((await readBack(expected, trace)).length) throw Error("Read-back failed after one retry.");
  }
  return missing.length;
}

async function start(event) {
  event.preventDefault();
  reset(mode);
  command.value = command.value.trim() || command.placeholder;
  command.blur();
  const live = mode === "live";
  const began = performance.now();
  const controls = document.querySelectorAll("button, #drop");
  controls.forEach(el => el.disabled = true);
  command.readOnly = true;
  fields.forEach(key => byId(key).readOnly = true);
  byId("start").textContent = "Running…";
  stage("Reading", live ? "Gemma 4 E2B is reading the image" : "Loading a recorded tool call",
        live ? "One local request to Ollama" : "No live inference");
  document.body.classList.add("reading");
  appear();
  let received = false;
  try {
    let result = RECORD;
    if (live) {
      const res = await fetch("/receipt", {
        method: "POST", headers: {"Content-Type": "application/json"},
        body: JSON.stringify({command: command.value})
      });
      if (!res.ok) throw Error();
      result = await res.json();
    }
    received = true;
    // One completed model request per run. The browser retries fields locally.
    byId("calls").textContent = "1";
    byId("speed").textContent = result.ms + " ms";
    byId("tokens").textContent = result.input + result.output;
    document.body.classList.remove("reading");
    const trace = [];
    const call = result.calls[0].function;
    if (call.name !== "fill_expense") throw Error("Unexpected tool.");
    const retries = await fillExpense(call.arguments, trace, byId("drop").checked);
    const elapsed = ((performance.now() - began) / 1000).toFixed(2);
    stage("4 / 4 match", (retries ? "Total restored" : "Ready for review") + " · " + elapsed + " s",
          retries ? "One field retried. No extra model calls." : "All four fields match the tool call on the first try.", "good");
    document.querySelector("pre").textContent = JSON.stringify({command: command.value, result, trace}, null, 2);
    inspect.hidden = false;
  } catch (error) {
    stage("Stopped", received ? error.message : live ? "Live call failed" : "Replay unavailable",
          received ? "Review the fields manually." : live ? "Check Ollama and the model tag, or select Replay." : "Check the recording and image.", "warn");
  } finally {
    pointer.classList.remove("moving");
    document.body.classList.remove("reading");
    fields.forEach(key => byId(key).readOnly = false);
    command.readOnly = !live;
    controls.forEach(el => el.disabled = false);
    byId("start").textContent = live ? "Run ↑" : "Replay ↑";
  }
}

reset(mode);
byId("bar").onsubmit = start;
for (const key of ["live", "replay"]) byId(key).onclick = () => reset(key);
for (const key of fields) byId(key).oninput = () => {
  fields.forEach(id => byId(id).className = "");
  stage("Edited", "Draft changed by hand", "Check your edits against the receipt.");
};
