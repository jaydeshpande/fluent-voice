"use strict";
// The lab works two ways: served by scripts/sound_lab.py on the learner's own
// computer (results save themselves), or as plain static files (results are copied).
const $ = (id) => document.getElementById(id);
const q = new URLSearchParams(location.search);
const KEY = new URLSearchParams(location.hash.slice(1)).get("key");
const PACK = /^[a-z]{2,3}-[A-Z]{2}$/.test(q.get("pack") || "") ? q.get("pack") : "fr-FR";
const TRIALS = 12;
const S = { pack: null, sounds: [], modules: [], clips: new Map(), stats: {}, started: Date.now(), talks: [], used: null, saved: false };

function problem(msg) { $("problem").textContent = msg; $("problem").hidden = !msg; }
function stat(id) { return S.stats[id] ||= { listen_tries: 0, listen_correct: 0, say_tries: 0, say_ok: 0 }; }
const pick = (a) => a[Math.floor(Math.random() * a.length)];
const contrast = () => S.sounds.find((c) => c.id === $("sound").value);
async function getJSON(name) {
  const r = await fetch(`../packs/${PACK}/${name}.json`);
  if (!r.ok) throw new Error(`${name}: ${r.status}`);
  return r.json();
}

/* ---- tabs ---- */
const TABS = ["listen", "say", "talk", "video", "finish"];
function show(tab) {
  for (const t of TABS) { $(t).hidden = t !== tab; $("t-" + t).setAttribute("aria-selected", t === tab); }
  stopSound();
  if (tab === "finish") finish();
}
for (const t of TABS) $("t-" + t).onclick = () => show(t);

/* ---- native clips from Wikimedia Commons, streamed ---- */
async function findClips(words) {
  const cfg = S.pack.clips;
  const want = [...new Set(words)].filter((w) => !S.clips.has(w));
  want.forEach((w) => S.clips.set(w, []));
  if (!cfg.title_pattern || !cfg.speakers.length || !want.length) return;
  const index = new Map();
  for (const w of want) for (const s of cfg.speakers)
    index.set(cfg.title_pattern.replace("{speaker}", s).replace("{word}", w), { w, s });
  const titles = [...index.keys()];
  for (let i = 0; i < titles.length; i += 50) {
    const p = new URLSearchParams({ action: "query", format: "json", formatversion: "2", origin: "*", prop: "imageinfo", iiprop: "url", titles: titles.slice(i, i + 50).join("|") });
    const r = await fetch("https://commons.wikimedia.org/w/api.php?" + p);
    const data = await r.json();
    for (const page of data.query?.pages || []) {
      const hit = index.get(page.title), url = page.imageinfo?.[0]?.url;
      if (hit && url && url.startsWith("https://upload.wikimedia.org/")) S.clips.get(hit.w).push({ speaker: hit.s, url });
    }
  }
}
let audio = null;
function stopSound() { if (audio) audio.pause(); window.speechSynthesis?.cancel(); }
function playUrl(url) { stopSound(); audio = new Audio(url); return audio.play(); }
function synth(text) {
  if (!window.speechSynthesis) return Promise.reject(new Error("no voice"));
  stopSound();
  const u = new SpeechSynthesisUtterance(text);
  u.lang = S.pack.speech_locale; u.rate = 0.9;
  const base = u.lang.slice(0, 2);
  const v = speechSynthesis.getVoices().filter((x) => x.lang.replace("_", "-").startsWith(base));
  const best = v.find((x) => x.lang.replace("_", "-") === u.lang) || v[0];
  if (!best) return Promise.reject(new Error("no voice"));
  u.voice = best; speechSynthesis.speak(u); return Promise.resolve();
}

/* ---- listen ---- */
let trial = null, done = 0, right = 0;
async function newContrast() {
  const c = contrast();
  $("sound2").value = c.id; $("tip").textContent = $("tip2").textContent = c.tip;
  const earOnly = c.kind === "say_only";
  $("ear").hidden = earOnly; $("say-only").hidden = !earOnly;
  done = right = 0; newPhrase();
  if (earOnly) return;
  $("play").disabled = true; $("count").textContent = "Looking for native recordings…";
  try { await findClips(c.pairs.flat()); } catch { /* offline: computer voice below */ }
  if (contrast() !== c) return;
  $("play").disabled = false; nextTrial();
}
function nextTrial() {
  const c = contrast();
  // Only compare like with like: if one word lacks a native clip, using it would
  // give the answer away, so prefer pairs where the same person said both words.
  const options = [];
  for (const [a, b] of c.pairs) {
    const A = S.clips.get(a) || [], B = S.clips.get(b) || [];
    for (const x of A) { const y = B.find((k) => k.speaker === x.speaker); if (y) options.push({ pair: [a, b], urls: [x.url, y.url], speaker: x.speaker }); }
  }
  const chosen = options.length ? pick(options) : { pair: pick(c.pairs), urls: null, speaker: null };
  trial = { ...chosen, answer: Math.random() < 0.5 ? 0 : 1, over: false };
  $("choices").replaceChildren(...trial.pair.map((w, i) => {
    const b = document.createElement("button"); b.textContent = w; b.lang = S.pack.speech_locale; b.disabled = true; b.onclick = () => answer(i); return b;
  }));
  $("verdict").textContent = ""; $("next").hidden = true; $("play").textContent = "Play";
  $("count").textContent = `${done} of ${TRIALS} done, ${right} right.`;
  $("voice").textContent = trial.urls ? `Recorded by ${trial.speaker}, Lingua Libre.` : "Computer voice: no native recording of this pair.";
}
const hear = (i) => (trial.urls ? playUrl(trial.urls[i]) : synth(trial.pair[i]));
$("play").onclick = async () => {
  try { await hear(trial.answer); problem(""); $("play").textContent = "Play again"; if (!trial.over) for (const b of $("choices").children) b.disabled = false; }
  catch { problem("No sound came through. Check your connection, or install a voice for this language in your system settings."); }
};
function answer(i) {
  if (trial.over) { hear(i).catch(() => {}); return; }
  trial.over = true; done++;
  const ok = i === trial.answer; if (ok) right++;
  const st = stat(contrast().id); st.listen_tries++; if (ok) st.listen_correct++;
  $("choices").children[trial.answer].classList.add("right"); if (!ok) $("choices").children[i].classList.add("wrong");
  $("verdict").textContent = (ok ? "Yes. " : `It was "${trial.pair[trial.answer]}". `) + "Tap either word to compare them.";
  $("count").textContent = `${done} of ${TRIALS} done, ${right} right.`;
  $("next").hidden = false; $("next").textContent = done >= TRIALS ? "Now say it" : "Next"; $("next").focus();
}
$("next").onclick = () => { if (done >= TRIALS) { done = right = 0; nextTrial(); show("say"); } else nextTrial(); };

/* ---- recorder shared by say, talk and video ---- */
let live = null;
async function record() {
  if (!navigator.mediaDevices?.getUserMedia) throw new Error("This browser cannot record here.");
  const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
  const rec = new MediaRecorder(stream), parts = [];
  rec.ondataavailable = (e) => e.data.size && parts.push(e.data);
  const result = new Promise((ok) => { rec.onstop = () => { stream.getTracks().forEach((t) => t.stop()); ok(new Blob(parts, { type: rec.mimeType })); }; });
  rec.start(); live = { stop: () => rec.state !== "inactive" && rec.stop(), result }; return live;
}
function micProblem(e) { problem(e.name === "NotAllowedError" ? "The microphone is blocked. Allow it for this page, then try again." : e.name === "NotFoundError" ? "No microphone found." : e.message); }
function toggleRecorder(button, onDone) {
  let on = null;
  button.onclick = async () => {
    if (on) { on.stop(); return; }
    stopSound(); problem("");
    try { on = await record(); } catch (e) { micProblem(e); return; }
    button.classList.add("on"); button.textContent = "Stop";
    const blob = await on.result; on = null;
    button.classList.remove("on"); button.textContent = "Record again"; onDone(URL.createObjectURL(blob), blob);
  };
}

/* ---- say ---- */
let phrase = null, mineUrl = null, turn = 0;
const ORDER = ["A1", "A2", "B1", "B2"];
function newPhrase() {
  const c = contrast(), max = ORDER.indexOf($("level").value);
  const lines = c.sentences.filter((s) => ORDER.indexOf(s.level) <= max).reverse();
  const items = [...c.pairs.slice(0, 3).map((p) => ({ text: p.join(" … "), words: p })), ...lines.map((s) => ({ text: s.text }))];
  phrase = items[turn++ % items.length];
  $("phrase").textContent = phrase.text; $("phrase").lang = S.pack.speech_locale;
  $("rate").hidden = true; $("mine").disabled = true; $("rec").textContent = "Record"; $("model-note").textContent = "";
  const st = stat(c.id); $("say-count").textContent = st.say_tries ? `${st.say_ok} of ${st.say_tries} felt close.` : "";
}
$("model").onclick = async () => {
  try {
    const clips = phrase.words?.map((w) => S.clips.get(w)?.[0]);
    if (clips && clips.every(Boolean)) {
      await playUrl(clips[0].url); const first = audio;
      first.onended = () => { if (audio === first) playUrl(clips[1].url).catch(() => {}); };
      $("model-note").textContent = `Recorded by ${clips[0].speaker}, Lingua Libre.`;
    } else { await synth(phrase.text); $("model-note").textContent = "Computer voice. Good for rhythm, less reliable for single sounds."; }
  } catch { problem("No model voice available. Install a voice for this language in your system settings."); }
};
toggleRecorder($("rec"), (url) => { mineUrl = url; $("mine").disabled = false; $("rate").hidden = false; playUrl(url).catch(() => {}); });
$("mine").onclick = () => playUrl(mineUrl).catch(() => {});
$("rate").querySelectorAll("button").forEach((b) => { b.onclick = () => { const st = stat(contrast().id); st.say_tries++; st.say_ok += Number(b.dataset.ok); newPhrase(); }; });

/* ---- talk ---- */
const mmss = (s) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, "0")}`;
async function measure(blob) {
  const ctx = new AudioContext();
  try {
    const buf = await ctx.decodeAudioData(await blob.arrayBuffer()), d = buf.getChannelData(0), step = Math.round(buf.sampleRate * 0.05), v = [];
    for (let i = 0; i + step <= d.length; i += step) { let e = 0; for (let k = i; k < i + step; k++) e += d[k] * d[k]; v.push(Math.sqrt(e / step)); }
    const sorted = [...v].sort((a, b) => a - b), loud = sorted[Math.floor(sorted.length * 0.9)] || 0, gate = Math.max(loud * 0.12, 0.004);
    const a = v.findIndex((x) => x > gate), z = v.length - 1 - [...v].reverse().findIndex((x) => x > gate);
    if (a < 0) return { seconds: buf.duration, pauses: null, share: 0 };
    let run = 0, pauses = 0, talking = 0;
    for (let i = a; i <= z; i++) { if (v[i] > gate) { talking++; if (run >= 20) pauses++; run = 0; } else run++; }
    return { seconds: buf.duration, pauses, share: talking / (z - a + 1) };
  } finally { ctx.close(); }
}
let talkUrl = null, ticking = null;
$("lengths").querySelectorAll("button").forEach((b) => { b.onclick = async () => {
  problem(""); let r; try { r = await record(); } catch (e) { micProblem(e); return; }
  const total = Number(b.dataset.s), t0 = Date.now(); $("talk-stop").disabled = false; $("lengths").querySelectorAll("button").forEach((x) => (x.disabled = true));
  const tick = () => { const left = Math.max(0, total - (Date.now() - t0) / 1000); $("clock").textContent = mmss(Math.ceil(left)); if (left <= 0) r.stop(); };
  tick(); ticking = setInterval(tick, 250); $("talk-stop").onclick = () => r.stop();
  const blob = await r.result; clearInterval(ticking); $("talk-stop").disabled = true; $("lengths").querySelectorAll("button").forEach((x) => (x.disabled = false));
  talkUrl = URL.createObjectURL(blob); $("talk-play").disabled = false; $("talk-save").href = talkUrl; $("talk-save").hidden = false;
  const m = await measure(blob).catch(() => null); if (!m) return;
  S.talks.push(m); $("talks").hidden = false; const row = $("talks").tBodies[0].insertRow();
  for (const x of [S.talks.length, mmss(m.seconds), m.pauses ?? "no speech heard", `${Math.round(m.share * 100)}%`]) row.insertCell().textContent = x;
}; });
$("talk-play").onclick = () => playUrl(talkUrl).catch(() => {});

/* ---- video ---- */
function loadModule() {
  const m = S.modules.find((x) => x.id === $("module").value); $("player").replaceChildren(); if (!m) return; S.used = m;
  const id = m.kind === "youtube" ? new URL(m.url).searchParams.get("v") : null;
  if (id && /^[\w-]{6,15}$/.test(id)) {
    const f = document.createElement("iframe");
    f.src = `https://www.youtube.com/embed/${id}?hl=en&cc_lang_pref=${S.pack.speech_locale.slice(0, 2)}&rel=0&origin=${encodeURIComponent(location.origin)}`;
    f.title = m.title; f.allow = "encrypted-media; picture-in-picture; fullscreen"; f.referrerPolicy = "strict-origin-when-cross-origin"; $("player").append(f);
  }
  const a = document.createElement("a"); a.href = m.url; a.target = "_blank"; a.rel = "noopener"; a.textContent = id ? "Open on YouTube" : `Open: ${m.title}`; a.className = "button"; $("player").append(a);
  $("clip-note").textContent = `${m.by}, ${m.level}. Transcript: ${m.transcript}.${m.reviewed_by_teacher ? "" : " Not yet reviewed by a teacher."}`;
}
$("module").onchange = loadModule; let shadowUrl = null;
toggleRecorder($("shadow"), (url) => { shadowUrl = url; $("shadow-play").disabled = false; });
$("shadow-play").onclick = () => playUrl(shadowUrl).catch(() => {});

/* ---- finish ---- */
function summary() {
  const sounds = Object.entries(S.stats).filter(([, s]) => s.listen_tries || s.say_tries).map(([sound_id, s]) => ({ sound_id, ...s }));
  const phrases = $("phrases").value.split("\n").map((x) => x.trim()).filter(Boolean).slice(0, 10).map((phrase) => ({ phrase, meaning: "" }));
  const isVideo = phrases.length > 0 && S.used;
  const tries = sounds.reduce((n, s) => n + s.listen_tries, 0), good = sounds.reduce((n, s) => n + s.listen_correct, 0);
  const out = { v: 1, id: S.id ||= "lab-" + Date.now().toString(36), kind: isVideo ? "video" : "sounds", date: new Date(Date.now() - new Date().getTimezoneOffset() * 6e4).toISOString().slice(0, 10), minutes: Math.max(1, Math.round((Date.now() - S.started) / 6e4)), turns: tries, clear_turns: good, sounds, phrases };
  if (isVideo) out.topic = S.used.topic;
  if (S.talks.length) out.note = "Talks: " + S.talks.map((t) => `${mmss(t.seconds)}, ${t.pauses ?? "?"} long pauses`).join("; ");
  return out;
}
function finish() {
  const s = summary(), empty = !s.sounds.length && !s.phrases.length && !S.talks.length;
  $("sum").textContent = empty ? "Nothing to save yet. Try Listen first." : `${s.clear_turns} of ${s.turns} heard correctly, ${s.sounds.reduce((n, x) => n + x.say_tries, 0)} phrases spoken, ${s.phrases.length} phrases collected.`;
  $("block").value = "```fluent-session\n" + JSON.stringify(s, null, 1) + "\n```";
  $("save").hidden = !KEY || empty || S.saved; $("copy-box").open = !KEY && !empty;
}
$("save").onclick = async () => {
  try {
    const r = await fetch("/api/result", { method: "POST", headers: { "Content-Type": "application/json", "X-Lab-Key": KEY }, body: JSON.stringify(summary()) });
    if (!r.ok) throw new Error(); S.saved = true; $("save").hidden = true; $("saved").textContent = "Saved. Go back to Claude and say you are done.";
  } catch { $("saved").textContent = "Could not save. Copy the summary below instead."; $("copy-box").open = true; }
};
$("copy").onclick = async () => { try { await navigator.clipboard.writeText($("block").value); $("copy").textContent = "Copied"; } catch { $("block").select(); } };

/* ---- start ---- */
(async () => {
  try {
    const [pack, sounds, videos] = await Promise.all(["pack", "sounds", "videos"].map(getJSON));
    S.pack = pack; S.modules = videos.modules;
    S.sounds = sounds.default_order.map((id) => sounds.contrasts.find((c) => c.id === id)).filter(Boolean);
  } catch { problem("Could not load the language pack."); return; }
  $("lang").textContent = `${S.pack.language} (${S.pack.country})`;
  const level = (q.get("level") || "A2").replace("+", ""); if (ORDER.includes(level)) $("level").value = level;
  for (const sel of ["sound", "sound2"]) $(sel).replaceChildren(...S.sounds.map((c) => new Option(c.title, c.id)));
  if (S.sounds.some((c) => c.id === q.get("sound"))) $("sound").value = q.get("sound");
  $("module").replaceChildren(...S.modules.map((m) => new Option(`${m.level}: ${m.title}`, m.id)));
  if (S.modules.some((m) => m.id === q.get("module"))) $("module").value = q.get("module");
  $("sound").onchange = newContrast; $("sound2").onchange = () => { $("sound").value = $("sound2").value; newContrast(); }; $("level").onchange = newPhrase;
  loadModule(); show(TABS.includes(q.get("tab")) ? q.get("tab") : "listen"); newContrast();
})();
