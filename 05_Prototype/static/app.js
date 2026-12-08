// VirtualProf — interface élève (prototype)
const $ = (id) => document.getElementById(id);
const MAX_RECORD_S = 30;
const state = {
  config: null, langue: "fr", niveau: "A1", theme: "",
  // echange : la séance telle qu'elle s'est affichée (questions, réponses et
  // corrections dans l'ordre), pour que l'enseignant·e puisse la relire.
  messages: [], corrections: [], echange: [], indices: 0, latencies: [], startedAt: 0, busy: false,
  jeton: "", user: null,
};
const SECTIONS = ["login", "dashboard", "setup", "session", "report"];
const show = (id) => {
  SECTIONS.forEach((s) => { $(s).hidden = s !== id; });
  $("login-bg").hidden = id !== "login";
};

// Stockage local (navigateur) : jeton de session et bilans de démonstration.
const store = {
  get(area, key, fallback) { try { return JSON.parse(window[area].getItem(key)) ?? fallback; } catch { return fallback; } },
  set(area, key, value) { try { window[area].setItem(key, JSON.stringify(value)); } catch { /* stockage bloqué */ } },
  del(area, key) { try { window[area].removeItem(key); } catch { /* stockage bloqué */ } },
};
const BILANS_KEY = "virtualprof.bilans";
const mic = { recorder: null, chunks: [], timer: null, seconds: 0, starting: false, stopWanted: false };

// ---------- utilitaires ----------
async function api(path, body) {
  const isForm = body instanceof FormData;
  const headers = {};
  if (body && !isForm) headers["Content-Type"] = "application/json";
  if (state.jeton) headers.Authorization = `Bearer ${state.jeton}`;
  const res = await fetch(path, {
    method: body ? "POST" : "GET",
    headers,
    body: isForm ? body : body ? JSON.stringify(body) : undefined,
  });
  const data = await res.json().catch(() => ({}));
  if (res.status === 401 && state.user) { signOut(data.detail); }
  if (!res.ok) throw new Error(data.detail || `Erreur ${res.status}`);
  return data;
}
const setStatus = (t) => { $("status").textContent = t || ""; };
const payload = () => ({ langue: state.langue, niveau: state.niveau, theme: state.theme, messages: state.messages });
const secondes = (ms) => (ms / 1000).toFixed(1).replace(".", ",");
const mmss = (s) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, "0")}`;
// « s » quand il y en a plusieurs : « 1 prise », « 3 prises », pas « 3 prise(s) ».
// En français, zéro reste au singulier (« 0 erreur »).
const pluriel = (nb) => (nb > 1 ? "s" : "");

function setBusy(busy) {
  state.busy = busy;
  $("btn-mic").disabled = busy || !state.config.micro;
  document.querySelector("#form-text button").disabled = busy;
  $("btn-end").disabled = busy;
}

// ---------- synthèse vocale ----------
// Deux voix possibles, dans cet ordre :
//   1. la voix du serveur (Piper) : la même prononciation sur tous les postes ;
//   2. la voix du navigateur, si le serveur n'a pas de modèle pour cette langue.
// Le repli est automatique : si le serveur ne répond pas, la séance continue.
let audioServeur = null;
let voixSeq = 0;        // numéro de la demande en cours : la dernière gagne

function stopVoix() {
  speechSynthesis?.cancel();
  voixSeq += 1;
  if (audioServeur) {
    audioServeur.pause();
    URL.revokeObjectURL(audioServeur.src);
    audioServeur = null;
  }
}

async function voixServeur(text, seq) {
  const res = await fetch("/api/voix", {
    method: "POST",
    headers: { "Content-Type": "application/json", Authorization: `Bearer ${state.jeton}` },
    body: JSON.stringify({ texte: text, langue: state.langue, niveau: state.niveau }),
  });
  if (!res.ok) throw new Error(`voix du serveur indisponible (${res.status})`);
  const url = URL.createObjectURL(await res.blob());
  if (seq !== voixSeq) { URL.revokeObjectURL(url); return; }   // une autre lecture a commencé
  const audio = new Audio(url);
  audio.onended = () => { URL.revokeObjectURL(url); if (audioServeur === audio) audioServeur = null; };
  audioServeur = audio;
  await audio.play();
}

// Le navigateur renvoie les voix dans un ordre quelconque, et la première de la
// liste est souvent la plus ancienne (Microsoft Hortense date de Windows 8).
// On note donc les voix disponibles et on garde la meilleure.
const VOIX_RECENTES = /natural|neural|online|premium|enhanced|google/i;

function noterVoix(v, locale) {
  let note = 0;
  if (VOIX_RECENTES.test(v.name)) note += 100;            // voix de synthèse récente
  if (!v.localService) note += 20;                        // voix en ligne, souvent meilleure
  if (v.lang.replace("_", "-") === locale) note += 10;    // bonne variante régionale
  return note;
}

function meilleureVoix(langue, locale) {
  const dispo = speechSynthesis.getVoices().filter((v) => v.lang.startsWith(langue));
  if (!dispo.length) return null;
  return dispo.reduce((a, b) => (noterVoix(b, locale) > noterVoix(a, locale) ? b : a));
}

function voixNavigateur(text) {
  if (!("speechSynthesis" in window)) return;
  const u = new SpeechSynthesisUtterance(text);
  const locale = state.config.langues[state.langue].voix;
  u.lang = locale;
  const voice = meilleureVoix(state.langue, locale);
  if (voice) u.voice = voice;
  u.rate = state.niveau === "A1" ? 0.85 : 0.95;
  speechSynthesis.speak(u);
}

function speak(text, force = false) {
  if (!text) return;
  if (!force && !$("voice-on").checked) return;
  stopVoix();
  const seq = voixSeq;
  if ((state.config?.voix_serveur || []).includes(state.langue)) {
    voixServeur(text, seq).catch(() => { if (seq === voixSeq) voixNavigateur(text); });
  } else {
    voixNavigateur(text);
  }
}

// ---------- affichage ----------
function addBubble(role, text) {
  const li = document.createElement("li");
  li.className = `msg ${role === "user" ? "eleve" : "prof"}`;
  const who = document.createElement("span");
  who.className = "who";
  who.textContent = role === "user" ? "Toi" : "VirtualProf";
  li.append(who, document.createTextNode(text));
  if (role !== "user") {
    const b = document.createElement("button");
    b.className = "speak"; b.type = "button"; b.textContent = "🔊 Réécouter";
    b.setAttribute("aria-label", "Réécouter la réponse");
    b.onclick = () => speak(text, true);
    li.append(b);
  }
  $("chat").append(li);
  li.scrollIntoView({ behavior: "smooth", block: "end" });
}
function addCorrection(text) {
  const li = document.createElement("li");
  li.className = "correction";
  li.textContent = "✏️ " + text;
  $("chat").append(li);
}
function showTyping(on) {
  $("typing")?.remove();
  if (!on) return;
  const li = document.createElement("li");
  li.id = "typing"; li.className = "typing"; li.textContent = "VirtualProf réfléchit…";
  $("chat").append(li);
  li.scrollIntoView({ behavior: "smooth", block: "end" });
}

// ---------- conversation ----------
async function handleReply(promise, t0 = performance.now()) {
  showTyping(true);
  try {
    const r = await promise;
    const ms = performance.now() - t0;
    state.latencies.push(ms);
    showTyping(false);
    if (r.correction) {
      addCorrection(r.correction);
      state.corrections.push(r.correction);
      state.echange.push({ qui: "correction", texte: r.correction });
    }
    state.messages.push({ role: "assistant", content: r.reponse });
    state.echange.push({ qui: "prof", texte: r.reponse });
    addBubble("assistant", r.reponse);
    speak(r.reponse);
    setStatus(r.secours
      ? "⚠️ L'IA ne répond pas : réponse préécrite, la séance continue."
      : `Réponse en ${secondes(ms)} s`);
  } catch (e) {
    showTyping(false);
    setStatus("⚠️ " + e.message);
  }
}

// Coup de pouce : l'élève bloqué demande de l'aide plutôt que de rester muet.
// L'indice compte dans le bilan : l'enseignant·e voit où ça a coincé.
async function demanderIndice() {
  if (state.busy) return;
  setBusy(true);
  showTyping(true);
  try {
    const r = await api("/api/indice", payload());
    state.indices += 1;
    state.echange.push({ qui: "indice", texte: r.indice });
    const li = document.createElement("li");
    li.className = "indice";
    li.textContent = "💡 " + r.indice;
    $("chat").append(li);
    li.scrollIntoView({ behavior: "smooth", block: "end" });
  } catch (e) {
    setStatus("⚠️ " + e.message);
  }
  showTyping(false);
  setBusy(false);
  $("input-text").focus();
}

async function sendStudent(text, t0) {
  text = text.trim();
  if (!text || state.busy) return;
  setBusy(true);
  state.messages.push({ role: "user", content: text });
  state.echange.push({ qui: "eleve", texte: text });
  addBubble("user", text);
  await handleReply(api("/api/chat", payload()), t0);
  setBusy(false);
}

async function startSession() {
  state.langue = $("langue").value; state.niveau = $("niveau").value; state.theme = $("theme").value;
  state.messages = []; state.corrections = []; state.echange = []; state.indices = 0;
  state.latencies = []; state.startedAt = Date.now();
  $("chat").innerHTML = "";
  $("session-title").textContent =
    `Conversation en ${state.config.langues[state.langue].nom} · ${state.niveau} · ${state.theme}`;
  show("session");
  setBusy(true);
  await handleReply(api("/api/start", payload()));
  setBusy(false);
  $("input-text").focus();
}

function renderStats() {
  const tours = state.messages.filter((m) => m.role === "user").length;
  const lat = state.latencies.length ? state.latencies.reduce((a, b) => a + b, 0) / state.latencies.length : 0;
  const stats = [
    ["Prises de parole", String(tours)],
    ["Corrections", String(state.corrections.length)],
    ["Temps de réponse moyen", lat ? `${secondes(lat)} s` : "–"],
    ["Durée de la séance", mmss((Date.now() - state.startedAt) / 1000)],
  ];
  $("stats").innerHTML = "";
  for (const [label, value] of stats) {
    const div = document.createElement("div");
    div.className = "stat";
    const v = document.createElement("strong"); v.textContent = value;
    const l = document.createElement("span"); l.textContent = label;
    div.append(v, l);
    $("stats").append(div);
  }
  return stats.map(([l, v]) => `${l} : ${v}`).join("\n");
}

async function endSession() {
  stopRecording();
  stopVoix();
  setBusy(true);
  setStatus("Préparation du bilan…");
  try {
    const r = await api("/api/bilan", { ...payload(), corrections: state.corrections, indices: state.indices });
    const statsText = renderStats();
    const texte = r.secours ? `${r.bilan}\n\n(Bilan simplifié : l'IA ne répondait pas.)` : r.bilan;
    $("bilan").textContent = texte;
    $("report").dataset.copy = `${$("session-title").textContent}\n\n${statsText}\n\n${texte}`;
    const u = state.user;
    if (u.role === "eleve" && state.messages.some((m) => m.role === "user")) {
      saveBilan(statsText, texte);
      $("report-sent").textContent = `✓ Bilan envoyé à ton enseignant·e (classe ${u.classe}).`;
    } else {
      $("report-sent").textContent = "Séance d'essai : ce bilan n'est pas ajouté au tableau de bord.";
    }
    $("report-sent").hidden = false;
    show("report");
    setStatus("");
  } catch (e) {
    setStatus("⚠️ " + e.message);
  }
  setBusy(false);
}

async function copyReport() {
  try {
    await navigator.clipboard.writeText($("report").dataset.copy || "");
    $("btn-copy").textContent = "Copié ✓";
  } catch {
    $("btn-copy").textContent = "Copie impossible";
  }
  setTimeout(() => { $("btn-copy").textContent = "Copier le bilan"; }, 2000);
}

// ---------- bilans et tableau de bord de l'enseignant ----------
function saveBilan(statsText, texte) {
  const bilans = store.get("localStorage", BILANS_KEY, []);
  bilans.unshift({
    date: new Date().toISOString(), classe: state.user.classe, eleve: state.user.nom,
    langue: state.langue, niveau: state.niveau, theme: state.theme,
    tours: state.messages.filter((m) => m.role === "user").length,
    corrections: state.corrections.filter((c) => !c.startsWith("Astuce")).length,
    stats: statsText, bilan: texte, echange: state.echange,
  });
  store.set("localStorage", BILANS_KEY, bilans.slice(0, 100));
}

// L'échange complet sous le bilan : l'enseignant·e voit les questions posées
// par VirtualProf, ce que l'élève a répondu et les corrections, dans l'ordre.
function echangeElement(b) {
  const bloc = document.createElement("div");
  bloc.className = "echange-bloc";
  const titre = document.createElement("h3");
  titre.textContent = "Déroulement de la séance";
  bloc.append(titre);
  if (!b.echange?.length) {
    const p = document.createElement("p");
    p.className = "hint";
    p.textContent = "Séance enregistrée avant cette version : seul le bilan est disponible.";
    bloc.append(p);
    return bloc;
  }
  const liste = document.createElement("ol");
  liste.className = "echange";
  const nom = { prof: "VirtualProf", eleve: b.eleve, correction: "Correction", indice: "Indice demandé" };
  for (const ligne of b.echange) {
    const li = document.createElement("li");
    // ech- : préfixe propre au tableau de bord, pour ne pas hériter du placement
    // des bulles de la conversation (alignées à droite pour l'élève).
    li.className = `msg-ech ech-${ligne.qui}`;
    const qui = document.createElement("span");
    qui.className = "who";
    qui.textContent = nom[ligne.qui] || ligne.qui;
    li.append(qui, document.createTextNode(ligne.texte));
    liste.append(li);
  }
  bloc.append(liste);
  return bloc;
}

function renderDashboard() {
  const classe = state.user.classe;
  const bilans = store.get("localStorage", BILANS_KEY, []).filter((b) => b.classe === classe);
  $("dash-title").textContent = `Bilans de la classe ${classe}`;
  const tiles = [
    ["Séances", bilans.length],
    ["Élèves actifs", new Set(bilans.map((b) => b.eleve)).size],
    ["Prises de parole", bilans.reduce((n, b) => n + b.tours, 0)],
    ["Erreurs relevées", bilans.reduce((n, b) => n + b.corrections, 0)],
  ];
  $("dash-stats").innerHTML = "";
  for (const [label, value] of tiles) {
    const div = document.createElement("div");
    div.className = "stat";
    const v = document.createElement("strong"); v.textContent = String(value);
    const l = document.createElement("span"); l.textContent = label;
    div.append(v, l);
    $("dash-stats").append(div);
  }
  $("dash-list").innerHTML = "";
  if (!bilans.length) {
    const p = document.createElement("p");
    p.className = "empty";
    p.textContent = "Aucun bilan pour l'instant. Connecte-toi avec un compte élève de la classe, fais une séance, puis reviens ici.";
    $("dash-list").append(p);
  }
  for (const b of bilans) {
    const d = document.createElement("details");
    d.className = "dash-item";
    const s = document.createElement("summary");
    const quand = new Date(b.date).toLocaleString("fr-CH", { dateStyle: "short", timeStyle: "short" });
    s.textContent = `${b.eleve} · ${state.config.langues[b.langue].nom} ${b.niveau} · ${b.theme} `;
    const meta = document.createElement("span");
    meta.textContent = `— ${quand}, ${b.tours} prise${pluriel(b.tours)} de parole, `
      + `${b.corrections} erreur${pluriel(b.corrections)}`;
    s.append(meta);
    const pre = document.createElement("pre");
    pre.textContent = `${b.stats}\n\n${b.bilan}`;
    d.append(s, pre, echangeElement(b));
    $("dash-list").append(d);
  }
  show("dashboard");
}

// ---------- connexion simulée ----------
async function renderComptes() {
  const comptes = await api("/api/comptes");
  state.comptes = comptes;
  $("comptes").innerHTML = "";
  for (const c of comptes) {
    const b = document.createElement("button");
    b.type = "button";
    b.className = `compte ${c.role === "enseignant" ? "prof" : ""}`;
    const n = document.createElement("strong"); n.textContent = c.nom;
    const d = document.createElement("span");
    d.textContent = c.role === "enseignant"
      ? `Classe ${c.classe} · tableau de bord`
      : `Classe ${c.classe} · ${state.config.langues[c.langue].nom} ${c.niveau}`;
    b.append(n, d);
    b.onclick = () => signIn(c.id);
    $("comptes").append(b);
  }
}

async function signIn(compteId) {
  try {
    const r = await api("/api/login", { compte: compteId });
    state.jeton = r.jeton;
    store.set("sessionStorage", "virtualprof.jeton", r.jeton);
    $("login-msg").textContent = "";
    enter(r.profil);
  } catch (e) {
    $("login-msg").textContent = "⚠️ " + e.message;
  }
}

function enter(user) {
  state.user = user;
  $("user-name").textContent = `${user.nom} · ${user.classe}`;
  $("user").hidden = false;
  $("langue").value = user.langue;
  $("niveau").value = user.niveau;
  const prof = user.role === "enseignant";
  $("setup-title").textContent = prof ? "Séance d'essai" : `Bonjour ${user.nom} ! Nouvelle séance`;
  $("btn-back-dash").hidden = !prof;
  if (prof) renderDashboard(); else show("setup");
}

async function signOut(message) {
  stopRecording();
  stopVoix();
  if (state.jeton && !message) await api("/api/logout", {}).catch(() => {});
  state.jeton = ""; state.user = null;
  store.del("sessionStorage", "virtualprof.jeton");
  $("user").hidden = true;
  $("btn-sso").hidden = false; $("comptes").hidden = true; $("comptes-hint").hidden = true;
  $("login-id").value = ""; $("login-pw").value = "";
  show("login");
  $("login-msg").textContent = message ? "⚠️ " + message : "";
}

// ---------- micro (appuyer pour parler, ou maintenir Espace) ----------
const isRecording = () => mic.recorder && mic.recorder.state === "recording";

async function startRecording() {
  if (isRecording() || mic.starting || state.busy || !state.config.micro) return;
  mic.starting = true; mic.stopWanted = false;
  try {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    mic.chunks = [];
    mic.recorder = new MediaRecorder(stream);
    mic.recorder.ondataavailable = (e) => e.data.size && mic.chunks.push(e.data);
    mic.recorder.onstop = () => { stream.getTracks().forEach((t) => t.stop()); onRecorded(); };
    mic.recorder.start();
    stopVoix();
    mic.seconds = 0;
    micUI(true);
    mic.timer = setInterval(() => {
      mic.seconds += 1;
      $("mic-label").textContent = `Envoyer ${mmss(mic.seconds)}`;
      if (mic.seconds >= MAX_RECORD_S) stopRecording();
    }, 1000);
    setStatus(`J'écoute… (${MAX_RECORD_S} s maximum)`);
    if (mic.stopWanted) stopRecording();          // Espace relâché pendant l'ouverture du micro
  } catch {
    setStatus("⚠️ Micro inaccessible : autorise le micro dans le navigateur.");
  }
  mic.starting = false;
}

function stopRecording() {
  if (mic.starting) { mic.stopWanted = true; return; }
  if (isRecording()) mic.recorder.stop();
}

async function onRecorded() {
  clearInterval(mic.timer);
  micUI(false);
  const blob = new Blob(mic.chunks, { type: mic.recorder.mimeType || "audio/webm" });
  if (blob.size < 2000) { setStatus("Enregistrement trop court, réessaie."); return; }
  const t0 = performance.now();
  setBusy(true);
  setStatus("Transcription de ta phrase…");
  try {
    const fd = new FormData();
    fd.append("audio", blob, "eleve.webm");
    fd.append("langue", state.langue);
    const { texte } = await api("/api/transcribe", fd);
    setBusy(false);
    if (!texte) { setStatus("Je n'ai rien entendu, réessaie."); return; }
    await sendStudent(texte, t0);
  } catch (e) {
    setBusy(false);
    setStatus("⚠️ " + e.message);
  }
}

function micUI(on) {
  $("btn-mic").classList.toggle("rec", on);
  $("btn-mic").setAttribute("aria-pressed", String(on));
  $("mic-label").textContent = on ? "Envoyer 0:00" : "Parler";
}

const typingInField = (e) => ["INPUT", "SELECT", "TEXTAREA"].includes(e.target.tagName);
document.addEventListener("keydown", (e) => {
  if (e.code !== "Space" || e.repeat || typingInField(e) || $("session").hidden) return;
  e.preventDefault();
  startRecording();
});
document.addEventListener("keyup", (e) => {
  if (e.code !== "Space" || typingInField(e) || $("session").hidden) return;
  e.preventDefault();
  stopRecording();
});

// ---------- démarrage ----------
function fill(select, items) {
  select.innerHTML = "";
  for (const [value, label] of items) select.add(new Option(label, value));
}

(async function init() {
  state.config = await api("/api/config");
  const c = state.config;
  fill($("langue"), Object.entries(c.langues).map(([k, v]) => [k, v.nom[0].toUpperCase() + v.nom.slice(1)]));
  fill($("niveau"), c.niveaux.map((n) => [n, n]));
  fill($("theme"), c.themes.map((t) => [t, t[0].toUpperCase() + t.slice(1)]));
  if (c.demo) {
    $("mode").hidden = false;
    $("mode").textContent = "Mode démo — réponses préécrites par thème";
    $("mic-hint").textContent = "Mode démo : écris ta phrase. Essaie une erreur, par exemple « je suis 12 ans ».";
  } else if (c.mode === "api") {
    $("mode").hidden = false;
    $("mode").textContent = `Mode api — ${c.modele}`;
    if (!c.micro) $("mic-hint").textContent = "Cette API ne transcrit pas la voix : écris ta phrase.";
  }
  // Sans micro (démo et local), le bouton « Parler » reste visible mais désactivé :
  // l'élève voit que la fonction existe, et l'infobulle dit pourquoi elle dort.
  if (!c.micro) $("btn-mic").title = "Le micro nécessite une clé API Infomaniak (voir README).";
  if (!("MediaRecorder" in window)) $("btn-mic").hidden = true;
  // La case « Lire à voix haute » ne sert que si une voix existe quelque part.
  if (!("speechSynthesis" in window) && !c.voix_serveur.length) $("voice-toggle").hidden = true;
  if (c.voix_serveur.length) $("voice-toggle").title = "Voix hébergée sur le serveur de l'école.";
  speechSynthesis?.getVoices();

  $("btn-start").onclick = startSession;
  $("btn-end").onclick = endSession;
  $("btn-indice").onclick = demanderIndice;
  $("btn-copy").onclick = copyReport;
  $("btn-print").onclick = () => window.print();
  $("btn-restart").onclick = () => (state.user.role === "enseignant" ? renderDashboard() : show("setup"));
  $("btn-logout").onclick = () => signOut();
  // Maquette : n'importe quel identifiant / mot de passe connecte l'élève de démonstration.
  $("form-login").onsubmit = (e) => {
    e.preventDefault();
    const eleve = (state.comptes || []).find((c) => c.role === "eleve");
    if (eleve) signIn(eleve.id);
    else $("login-msg").textContent = "⚠️ Aucun compte de démonstration disponible.";
  };
  // Liens décoratifs du portail (maquette) : ils n'ouvrent rien de réel.
  for (const id of ["lnk-forgot", "lnk-activate", "lnk-aide"]) {
    $(id).onclick = (e) => {
      e.preventDefault();
      $("login-msg").textContent = "Maquette : ce lien ne fonctionne pas dans la démonstration.";
    };
  }
  $("btn-sso").onclick = () => { $("btn-sso").hidden = true; $("comptes").hidden = false; $("comptes-hint").hidden = false; };
  $("btn-dash-try").onclick = () => show("setup");
  $("btn-back-dash").onclick = renderDashboard;
  $("btn-dash-clear").onclick = () => {
    if (!confirm(`Effacer les bilans de la classe ${state.user.classe} sur cet appareil ?`)) return;
    store.set("localStorage", BILANS_KEY,
      store.get("localStorage", BILANS_KEY, []).filter((b) => b.classe !== state.user.classe));
    renderDashboard();
  };
  $("btn-mic").onclick = () => (isRecording() ? stopRecording() : startRecording());
  $("voice-on").onchange = () => { if (!$("voice-on").checked) stopVoix(); };
  $("form-text").onsubmit = (e) => {
    e.preventDefault();
    const v = $("input-text").value;
    $("input-text").value = "";
    sendStudent(v);
  };

  // Session déjà ouverte dans cet onglet ? Sinon, écran de connexion.
  await renderComptes();
  state.jeton = store.get("sessionStorage", "virtualprof.jeton", "");
  if (state.jeton) {
    try { enter(await api("/api/moi")); return; } catch { state.jeton = ""; }
  }
  show("login");
})();
