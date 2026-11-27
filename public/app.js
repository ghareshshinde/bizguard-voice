// BizGuard: voice-first security guard for small Indian businesses.
// No API keys, no backend. Speech uses the browser's Web Speech API. Data stays in localStorage.
'use strict';

const STORE_KEY = 'bizguard:v1';
const ABORT = Symbol('abort');
const FAST = location.search.includes('fast'); // test mode: no real speech, typed or tapped replies only
const PACE = Number(new URLSearchParams(location.search).get('pace')) || 0; // demo recording: ms of pretend speech per character
const LOW_CONFIDENCE = 0.6;
const PROMPT_SILENCE_MS = 8000;
const PAUSE_SILENCE_MS = 20000;

let state = loadState();
let call = null;
let rec = null;
let tapResolver = null;

const $ = id => document.getElementById(id);
const tr = () => T[state.lang];
const pick = obj => obj[state.lang];

// ---------- storage ----------
function defaultState() {
  // Sample business so a judge sees a working product without setup: a small clinic in Pune.
  return {
    lang: 'hi', slow: false, code: 'neem',
    business: { type: 'clinic', city: 'Pune', has: { cctv: true, whatsapp: true, router: true, email: true } },
    issues: [newIssue('cctv')],
    log: [],
  };
}
function newIssue(type) {
  return { id: type + '-' + Date.now() + '-' + Math.floor(Math.random() * 1000), type, status: 'open', step: 0, created: Date.now(), stuck: 0, simple: false };
}
function loadState() {
  try {
    const raw = localStorage.getItem(STORE_KEY);
    if (raw) return JSON.parse(raw);
  } catch (e) { /* storage blocked: fall through to defaults */ }
  return defaultState();
}
function save() {
  try { localStorage.setItem(STORE_KEY, JSON.stringify(state)); } catch (e) { /* ignore */ }
}
function logEvent(msg) {
  state.log.unshift({ t: Date.now(), msg });
  state.log = state.log.slice(0, 60);
  save();
}

// ---------- speech ----------
const SR = window.SpeechRecognition || window.webkitSpeechRecognition;

function addLine(who, text) {
  const box = $('transcript');
  const p = document.createElement('p');
  p.className = who;
  p.textContent = text;
  box.appendChild(p);
  box.scrollTop = box.scrollHeight;
}

function speak(text) {
  if (call && call.aborted) return Promise.reject(ABORT);
  addLine('guide', text);
  return new Promise((resolve, reject) => {
    const check = () => (call && call.aborted ? reject(ABORT) : resolve());
    if (FAST || !('speechSynthesis' in window)) return setTimeout(check, FAST ? (PACE ? Math.max(1200, text.length * PACE) : 20) : Math.max(1200, text.length * 70));
    speechSynthesis.cancel();
    const u = new SpeechSynthesisUtterance(text);
    u.lang = LANG_CODES[state.lang];
    u.rate = state.slow ? 0.75 : 0.95;
    let finished = false;
    const done = () => { if (!finished) { finished = true; clearTimeout(guard); check(); } };
    // Some browsers never fire onend for missing voices; the guard keeps the call moving.
    const guard = setTimeout(done, Math.max(4000, text.length * 160));
    u.onend = done; u.onerror = done;
    speechSynthesis.speak(u);
  });
}

// Wait for speech, a typed reply, or a button tap. Resolves to one of:
// {text, conf} | {intent} (button) | {silence:true} | {denied:true} | {error}
function hear(ms) {
  return new Promise((resolve, reject) => {
    if (call && call.aborted) return reject(ABORT);
    let done = false;
    const finish = r => {
      if (done) return;
      done = true;
      clearTimeout(timer);
      try { if (rec) rec.abort(); } catch (e) { /* already stopped */ }
      tapResolver = null;
      if (r && r.abort) reject(ABORT); else resolve(r);
    };
    tapResolver = finish;
    const timer = setTimeout(() => finish({ silence: true }), ms);
    $('micState').textContent = SR && !FAST ? '🎙️' : 'Type or tap';
    if (!SR || FAST) return;
    try {
      rec = new SR();
      rec.lang = LANG_CODES[state.lang];
      rec.interimResults = false;
      rec.maxAlternatives = 3;
      rec.onresult = e => finish({ text: e.results[0][0].transcript, conf: e.results[0][0].confidence });
      rec.onerror = e => {
        if (e.error === 'not-allowed' || e.error === 'service-not-allowed') finish({ denied: true });
      };
      rec.onend = () => { if (!done) { try { rec.start(); } catch (err) { /* busy */ } } };
      rec.start();
    } catch (err) { /* recognition unavailable: taps and typing still work */ }
  });
}
function tap(intent) { if (tapResolver) tapResolver({ intent }); }
function typed(text) { if (tapResolver && text.trim()) tapResolver({ text: text.trim(), conf: 1 }); }

// ---------- understanding ----------
function norm(s) { return s.toLowerCase().replace(/[.,!?।"]/g, ' ').replace(/\s+/g, ' ').trim(); }
function hasWord(t, w) {
  if (/^[a-z' ]+$/.test(w)) return new RegExp('(^| )' + w + '( |$)').test(t);
  return t.includes(w);
}
function looksSecret(t) {
  const digits = (t.match(/\d/g) || []).length;
  return digits >= 4 || /(password|pin|otp) (is|hai|=)/.test(t);
}
function classify(raw) {
  const t = norm(raw);
  if (looksSecret(t)) return { secret: true };
  const words = t.split(' ').length;
  if (words <= 6) {
    for (const code of Object.keys(LANG_SWITCH)) {
      if (code !== state.lang && LANG_SWITCH[code].some(w => hasWord(t, w))) return { lang: code };
    }
  }
  for (const [intent, list] of INTENTS) {
    if (list.some(w => hasWord(t, w))) return { intent };
  }
  for (const [type, list] of Object.entries(BUSINESS_WORDS)) {
    if (list.some(w => hasWord(t, w))) return { business: type };
  }
  return {};
}

// Ask one question and return a clean answer, handling every way a real call goes wrong.
// opts.allowed: intents we accept. opts.free: accept any non-secret speech. opts.business: accept a business type.
async function ask(promptFn, opts = {}) {
  const allowed = opts.allowed || ['yes', 'no'];
  let misses = 0, silences = 0;
  await speak(promptFn());
  for (;;) {
    const r = await hear(silences ? PAUSE_SILENCE_MS : PROMPT_SILENCE_MS);
    if (r.denied) { addLine('system', 'Microphone blocked. Use the buttons or type.'); continue; }
    if (r.silence) {
      silences++;
      if (silences === 1) { await speak(tr().areYouThere); continue; }
      return 'pause';
    }
    if (r.intent) {
      if (r.intent === 'hangup') throw ABORT;
      return r.intent;
    }
    const heard = classify(r.text);
    if (heard.secret) {
      addLine('you', '••••');           // never show or store what might be a password, PIN or OTP
      await speak(tr().stopSecret);
      continue;
    }
    addLine('you', r.text);
    if (heard.lang) {
      state.lang = heard.lang; save(); renderHome();
      await speak(tr().switched);
      await speak(promptFn());
      continue;
    }
    const lowConf = typeof r.conf === 'number' && r.conf > 0 && r.conf < LOW_CONFIDENCE;
    if (opts.free && !lowConf) return { text: r.text };
    if (opts.business && heard.business && !lowConf) return { business: heard.business };
    if (heard.intent && allowed.includes(heard.intent) && !lowConf) return heard.intent;
    misses++;
    if (misses === 1) await speak(tr().reask);
    else if (misses === 2) await speak(tr().noise);
    else return 'unclear';
  }
}

// ---------- call card ----------
function openCall(titleText) {
  call = { aborted: false };
  $('callTitle').textContent = titleText;
  $('transcript').innerHTML = '';
  $('stepbar').textContent = '';
  $('call').hidden = false;
  setTapButtons();
}
function closeCall() {
  if (call) call.aborted = true;
  try { speechSynthesis.cancel(); } catch (e) { /* none */ }
  try { if (rec) rec.abort(); } catch (e) { /* none */ }
  tapResolver = null; call = null;
  $('call').hidden = true;
  $('incoming').hidden = true;
  renderHome();
}
function hangUp() {
  if (call) call.aborted = true;
  try { speechSynthesis.cancel(); } catch (e) { /* none */ }
  if (tapResolver) tapResolver({ abort: true });
  else closeCall();
}
function setTapButtons() {
  const t = tr();
  const defs = [['done', t.uiDone], ['yes', t.uiYes], ['no', t.uiNo], ['repeat', t.uiRepeat], ['slower', t.uiSlower], ['how', t.uiHow], ['stuck', t.uiStuck]];
  const bar = $('tapbar');
  bar.innerHTML = '';
  defs.forEach(([intent, label]) => {
    const b = document.createElement('button');
    b.textContent = label; b.dataset.intent = intent;
    b.addEventListener('click', () => tap(intent));
    bar.appendChild(b);
  });
  $('hangup').textContent = t.uiHangUp;
}

// ---------- fix session ----------
async function openingLines() {
  if (state.code) await speak(tr().codeSay(state.code));
}

async function runFix(issue) {
  const def = ISSUES[issue.type];
  openCall(pick(def.title));
  try {
    await openingLines();
    const resuming = issue.status === 'paused' && issue.step > 0;
    if (resuming) {
      const a = await ask(() => tr().resume(issue.step + 1));
      if (a === 'no' || a === 'later' || a === 'pause' || a === 'unclear') return endCallPaused(issue);
    } else {
      const a = await ask(() => pick(def.alert), { allowed: ['yes', 'no', 'later', 'how'] });
      if (a === 'no') {
        issue.status = 'dismissed'; logEvent(pick(def.title) + ': ' + tr().st.dismissed); save();
        await speak(tr().falseAlarm); return closeSoon();
      }
      if (a === 'later' || a === 'pause' || a === 'unclear') {
        issue.status = 'later'; logEvent(pick(def.title) + ': ' + tr().st.later); save();
        await speak(tr().later); return closeSoon();
      }
    }
    issue.status = 'in_progress'; save(); renderHome();
    await stepLoop(issue, def);
  } catch (e) {
    if (e !== ABORT) throw e;
    // Call dropped or hung up: keep the step so the next call resumes where we stopped.
    if (issue.status === 'in_progress') issue.status = 'paused';
    logEvent(pick(def.title) + ': call ended at step ' + (issue.step + 1));
    save();
    closeCall();
  }
}

async function stepLoop(issue, def) {
  const total = def.steps[state.lang].length;
  while (issue.step < total) {
    const set = issue.simple ? def.simple : def.steps;
    const text = set[state.lang][issue.step];
    $('stepbar').textContent = tr().stepOf(issue.step + 1, total);
    const a = await ask(() => set[state.lang][issue.step], { allowed: ['done', 'repeat', 'slower', 'simpler', 'stuck', 'later', 'how', 'yes'] });
    if (a === 'done' || a === 'yes') {
      const sure = await ask(() => tr().pakka);
      if (sure === 'yes' || sure === 'done') { issue.step++; issue.stuck = 0; issue.simple = false; save(); }
    } else if (a === 'slower') { state.slow = !state.slow; save(); }
    else if (a === 'simpler' || a === 'how') { issue.simple = true; save(); }
    else if (a === 'repeat') { /* loop speaks the step again */ }
    else if (a === 'stuck' || a === 'unclear') {
      issue.stuck++;
      if (issue.stuck === 1) issue.simple = true;
      else return needsHuman(issue, def);
      save();
    } else return endCallPaused(issue); // 'pause', 'later', 'no'
  }
  issue.status = 'fixed'; issue.fixedAt = Date.now();
  logEvent(pick(def.title) + ': ' + tr().st.fixed);
  save(); renderHome();
  await speak(pick(def.done));
  closeSoon();
}

async function needsHuman(issue, def) {
  issue.status = 'needs_help';
  logEvent(pick(def.title) + ': ' + tr().st.needs_help + ' (WhatsApp picture guide sent, simulated)');
  save(); renderHome();
  await speak(tr().stuckOffer);
  addLine('system', '📲 WhatsApp: picture guide (simulated)');
  closeSoon();
}

async function endCallPaused(issue) {
  issue.status = 'paused'; save();
  logEvent(pick(ISSUES[issue.type].title) + ': ' + tr().st.paused);
  try { await speak(tr().paused); } catch (e) { /* already closing */ }
  closeSoon();
}
function closeSoon() { setTimeout(closeCall, FAST && !PACE ? 50 : 1500); }

// ---------- business setup by voice ----------
async function runSetup() {
  openCall(tr().uiSetup);
  const qs = [['cctv', 'askCCTV'], ['whatsapp', 'askWA'], ['router', 'askRouter'], ['email', 'askEmail']];
  try {
    const b = await ask(() => tr().greet, { business: true, allowed: [] });
    if (!b || !b.business) return closeSoon();
    const has = {};
    for (const [key, line] of qs) {
      const a = await ask(() => tr()[line]);
      has[key] = a === 'yes';
    }
    const list = qs.map(([k]) => (has[k] ? tr().has : tr().hasNot) + ' ' + k.toUpperCase()).join(', ');
    const ok = await ask(() => tr().summary(pick(BUSINESS_LABELS[b.business]), list));
    if (ok !== 'yes') return closeSoon();
    state.business = { type: b.business, city: (state.business && state.business.city) || '', has };
    save();
    await speak(tr().saved);
    const w = await ask(() => tr().codeAsk, { free: true });
    if (w && w.text) { state.code = w.text.slice(0, 24); save(); await speak(tr().codeSay(state.code)); }
    closeSoon();
  } catch (e) {
    if (e !== ABORT) throw e;
    closeCall();
  }
}

// ---------- Monday report ----------
function summarise() {
  const week = Date.now() - 7 * 864e5;
  const fixed = state.issues.filter(i => i.status === 'fixed' && (i.fixedAt || 0) > week);
  const pending = state.issues.filter(i => ['open', 'later', 'paused', 'in_progress', 'needs_help'].includes(i.status));
  const flagged = state.issues.some(i => i.type === 'phishing' && i.created > week);
  return { fixed, pending, flagged };
}
async function runReport() {
  openCall(tr().uiLastWeek);
  try {
    const s = summarise();
    await speak(tr().reportIntro);
    if (!s.fixed.length && !s.pending.length) await speak(tr().reportClean);
    if (s.fixed.length) await speak(tr().reportFixed(s.fixed.length));
    if (s.flagged) await speak(tr().reportFlagged);
    const names = s.pending.map(i => pick(ISSUES[i.type].title)).join(', ');
    await speak(s.pending.length ? tr().reportPending(names) : tr().reportNone);
    for (let round = 0; round < 3; round++) {
      const a = await ask(() => tr().reportAsk, { allowed: ['pending', 'lastweek', 'no', 'done'] });
      if (a === 'pending') await speak(s.pending.length ? tr().reportPending(names) : tr().reportNone);
      else if (a === 'lastweek') {
        const recent = state.log.slice(0, 4).map(l => l.msg).join('. ');
        await speak(recent ? tr().lastWeek(recent) : tr().nothingLastWeek);
      } else break;
    }
    await speak(tr().bye);
    closeSoon();
  } catch (e) {
    if (e !== ABORT) throw e;
    closeCall();
  }
}

// ---------- events and incoming call ----------
const DEMO_EVENTS = ['cctv', 'whatsapp', 'phishing', 'router'];
function raiseEvent(type) {
  const existing = state.issues.find(i => i.type === type && !['fixed', 'dismissed'].includes(i.status));
  const issue = existing || newIssue(type);
  if (!existing) { state.issues.unshift(issue); logEvent('Detected: ' + pick(ISSUES[type].title)); }
  save(); renderHome();
  showIncoming(issue);
}
function showIncoming(issue) {
  const def = ISSUES[issue.type];
  $('incomingText').textContent = def.icon + ' ' + pick(def.title);
  $('incoming').hidden = false;
  $('answer').onclick = () => { $('incoming').hidden = true; runFix(issue); };
  $('decline').onclick = () => {
    $('incoming').hidden = true; issue.status = 'later'; logEvent(pick(def.title) + ': ' + tr().st.later); save(); renderHome();
  };
}

// ---------- rendering ----------
function ago(ts) {
  const m = Math.round((Date.now() - ts) / 60000);
  if (m < 1) return 'now';
  if (m < 60) return m + ' min';
  const h = Math.round(m / 60);
  return h < 24 ? h + ' h' : Math.round(h / 24) + ' d';
}
function renderHome() {
  const t = tr();
  document.documentElement.lang = LANG_CODES[state.lang];
  $('tagline').textContent = t.appTag;
  $('openTitle').textContent = t.uiOpenIssues;
  $('histTitle').textContent = t.uiHistory;
  $('setupBtn').textContent = t.uiSetup;
  $('reportBtn').textContent = t.uiLastWeek;
  document.querySelectorAll('#langs button').forEach(b => b.classList.toggle('on', b.dataset.lang === state.lang));
  const biz = state.business;
  $('bizBadge').textContent = biz ? pick(BUSINESS_LABELS[biz.type]) + (biz.city ? ', ' + biz.city : '') : '';

  const open = state.issues.filter(i => !['fixed', 'dismissed'].includes(i.status));
  const list = $('issues');
  list.innerHTML = '';
  if (!open.length) {
    const p = document.createElement('p');
    p.className = 'safebox'; p.textContent = '✅ ' + t.uiNoIssues;
    list.appendChild(p);
  }
  open.forEach(issue => {
    const def = ISSUES[issue.type];
    const card = document.createElement('div');
    card.className = 'issue ' + def.severity + ' s-' + issue.status;
    const ic = document.createElement('div'); ic.className = 'ic'; ic.textContent = def.icon;
    const h = document.createElement('div'); h.className = 'it';
    h.textContent = pick(def.title);
    const st = document.createElement('span'); st.className = 'chip'; st.textContent = t.st[issue.status];
    const b = document.createElement('button'); b.textContent = t.uiStartFix;
    b.addEventListener('click', () => showIncoming(issue));
    card.append(ic, h, b, st);
    list.appendChild(card);
  });

  const hist = $('history');
  hist.innerHTML = '';
  state.log.slice(0, 8).forEach(l => {
    const li = document.createElement('li');
    li.textContent = ago(l.t) + ': ' + l.msg;
    hist.appendChild(li);
  });
  const done = state.issues.filter(i => i.status === 'fixed');
  $('fixedCount').textContent = done.length ? '✔ ' + done.length : '';
  // status hero
  $('hero').classList.toggle('safe', !open.length);
  $('heroIcon').textContent = open.length ? '⚠️' : '🛡️';
  $('heroSub').textContent = t.uiSecStatus;
  $('heroTitle').textContent = open.length ? t.uiAtRisk(open.length) : t.uiNoIssues;
  $('statOpen').textContent = open.length;
  $('statOpenL').textContent = t.uiOpenIssues;
  $('statFixed').textContent = done.length;
  $('statFixedL').textContent = t.st.fixed;
}

function init() {
  document.querySelectorAll('#langs button').forEach(b => b.addEventListener('click', () => {
    state.lang = b.dataset.lang; save(); renderHome(); if (call) setTapButtons();
  }));
  $('setupBtn').addEventListener('click', runSetup);
  $('reportBtn').addEventListener('click', runReport);
  $('hangup').addEventListener('click', hangUp);
  $('typeForm').addEventListener('submit', e => {
    e.preventDefault();
    const v = $('typeBox').value; $('typeBox').value = ''; typed(v);
  });
  document.querySelectorAll('#demo [data-event]').forEach(b => b.addEventListener('click', () => raiseEvent(b.dataset.event)));
  $('dropCall').addEventListener('click', hangUp);
  $('resetBtn').addEventListener('click', () => {
    try { localStorage.removeItem(STORE_KEY); } catch (e) { /* ignore */ }
    state = defaultState(); save(); renderHome();
  });
  $('micNote').textContent = SR ? '' : 'Speech recognition needs Chrome. You can still use buttons or type.';
  renderHome();
}
document.addEventListener('DOMContentLoaded', init);
