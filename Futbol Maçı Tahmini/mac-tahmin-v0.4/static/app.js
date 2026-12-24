/* MatchPulse AI – istemci */
const $ = (id) => document.getElementById(id);
const api = async (url, opt) => {
  const r = await fetch(url, {...opt, headers: {"X-CSRF-Token": document.querySelector("meta[name=csrf]").content}});
  if (r.status === 401 || r.status === 403) location.replace("/login");
  const j = await r.json();
  if (!r.ok) throw new Error(j.error || r.statusText);
  return j;
};
const num = (x, d = 1) => Number(x).toLocaleString("tr-TR", { minimumFractionDigits: d, maximumFractionDigits: d });
const pct = (x, d = 1) => "%" + num(x * 100, d);
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const initials = (n) => {
  const w = n.replace(/FK|SK/g, "").trim().split(/\s+/);
  return (w.length > 1 ? w[0][0] + w[1][0] : n.slice(0, 3)).toLocaleUpperCase("tr-TR");
};
const COLORS = { home: "#338ced", away: "#e76624", draw: "#6b6f78" };
const RES = { G: "Galibiyet", B: "Beraberlik", M: "Mağlubiyet" };

/* ---------- tooltip ---------- */
const tip = $("tip");
function showTip(e, html) {
  tip.innerHTML = html;
  tip.style.display = "block";
  const w = tip.offsetWidth, h = tip.offsetHeight;
  let x = e.clientX + 14, y = e.clientY + 14;
  if (x + w > innerWidth - 8) x = e.clientX - w - 14;
  if (y + h > innerHeight - 8) y = e.clientY - h - 14;
  tip.style.left = Math.max(6,x) + "px"; tip.style.top = Math.max(6,y) + "px";
}
const hideTip = () => (tip.style.display = "none");

/* ---------- sıralı mavi skala (koyu yüzey) ---------- */
const RAMP = ["#1c2129", "#0f4a96", "#1b64be", "#338ced", "#84b9f3", "#cce3fd"];
const hex2rgb = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
function ramp(t) {
  t = Math.max(0, Math.min(1, t));
  const p = t * (RAMP.length - 1), i = Math.min(Math.floor(p), RAMP.length - 2), f = p - i;
  const a = hex2rgb(RAMP[i]), b = hex2rgb(RAMP[i + 1]);
  return `rgb(${a.map((v, k) => Math.round(v + (b[k] - v) * f)).join(",")})`;
}

/* ---------- state ---------- */
let TEAMS = [];
let current = { home: null, away: null };

/* ---------- sekmeler ---------- */
const loaded = {};
document.querySelectorAll("#nav button").forEach((b) =>
  b.addEventListener("click", () => openTab(b.dataset.tab)));
function openTab(t) {
  if (!document.getElementById("tab-" + t)) t = "predict";
  history.replaceState(null, "", t === "dashboard" ? location.pathname : "#" + t);
  document.querySelectorAll("#nav button").forEach((x) => x.classList.toggle("active", x.dataset.tab === t));
  document.querySelectorAll(".tab").forEach((x) => x.classList.toggle("active", x.id === "tab-" + t));
  if (["dashboard","history"].includes(t)) return overview(t);
  if (t==="predict" && current.home) renderPrediction(current);
  if (!loaded[t]) {
    loaded[t] = true;
    ({ standings: loadStandings, elo: loadElo, team: () => loadTeam($("teamSel").value), model: loadModel }[t] || (() => {}))();
  }
}

/* ---------- başlangıç ---------- */
async function init() {
  const [info, teams] = await Promise.all([api("/api/info"), api("/api/teams")]);
  $("meta").innerHTML = `${esc(info.current_season)} · son maç ${esc(info.last_match_date)}<br>${info.matches.toLocaleString("tr-TR")} maç · son 10 sezon`;
  TEAMS = teams;
  fillSelects();
  const cur = TEAMS.filter((t) => t.current).sort((a, b) => b.elo - a.elo);
  $("home").value = cur[0].id; $("away").value = cur[1].id;
  $("teamSel").value = cur[0].id;
  predict();
  openTab(location.hash.slice(1) || "dashboard");
}
function fillSelects() {
  const all = $("allTeams").checked;
  const list = TEAMS.filter((t) => all || t.current);
  const opt = (t) => `<option value="${esc(t.id)}">${esc(t.name)} · ${Math.round(t.elo)}${t.current ? "" : " (" + esc(t.last_season) + ")"}</option>`;
  const cur = list.filter((t) => t.current).map(opt).join("");
  const old = list.filter((t) => !t.current).map(opt).join("");
  const html = `<optgroup label="Bu sezon">${cur}</optgroup>` + (old ? `<optgroup label="Geçmiş sezonlar">${old}</optgroup>` : "");
  for (const id of ["home", "away"]) {
    const v = $(id).value;
    $(id).innerHTML = html;
    if (v && list.some((t) => t.id === v)) $(id).value = v;
  }
  if (!$("teamSel").options.length || all) {
    const v = $("teamSel").value;
    $("teamSel").innerHTML = TEAMS.map((t) => `<option value="${esc(t.id)}">${esc(t.name)}${t.current ? "" : " (" + esc(t.last_season) + ")"}</option>`).join("");
    if (v) $("teamSel").value = v;
  }
}
$("allTeams").addEventListener("change", () => { fillSelects(); predict(); });
$("home").addEventListener("change", predict);
$("away").addEventListener("change", predict);
$("swap").addEventListener("click", () => {
  const h = $("home").value; $("home").value = $("away").value; $("away").value = h; predict();
});
$("teamSel").addEventListener("change", () => loadTeam($("teamSel").value));
$("refresh").addEventListener("click", async () => {
  const b = $("refresh");
  b.disabled = true; b.textContent = "Güncelleniyor… (1-2 dk)";
  try {
    const r = await api("/api/refresh", { method: "POST" });
    b.textContent = "✓ Güncellendi";
    Object.keys(loaded).forEach((k) => delete loaded[k]);
    TEAMS = await api("/api/teams"); fillSelects(); predict();
    $("meta").innerHTML = `${esc(r.current_season)} · son maç ${esc(r.last_match_date)}<br>${r.matches.toLocaleString("tr-TR")} maç · son 10 sezon`;
  } catch (e) { b.textContent = "Hata: " + e.message; }
  setTimeout(() => { b.disabled = false; b.textContent = "↻ Veriyi güncelle"; }, 4000);
});

/* =================================================================== TAHMİN */
let serial = 0;
async function predict() {
  const ticket = ++serial;
  $("savePick").disabled=true;
  $("saveMsg").textContent="";
  $("pred").hidden = true;
  const h = $("home").value, a = $("away").value;
  $("perr").innerHTML = "";
  if (h === a) { $("perr").innerHTML = `<div class="err">Ev sahibi ve deplasman aynı takım olamaz.</div>`; return; }
  $("pred").classList.add("loading");
  try {
    const d = await api(`/api/predict?home=${encodeURIComponent(h)}&away=${encodeURIComponent(a)}`);
    if(ticket!==serial) return;
    $("pred").hidden=false;
    current = d;
    renderPrediction(d);
    $("savePick").disabled=false;
  } catch (e) {
    if(ticket!==serial) return;
    $("perr").innerHTML = `<div class="err">${esc(e.message)}</div>`;
  } finally { $("pred").classList.remove("loading"); }
}

function renderPrediction(d) {
  explainPick(d);
  const H = d.home, A = d.away, p = d.probs.ensemble;
  $("hName").textContent = H.name; $("aName").textContent = A.name;
  $("hCrest").innerHTML = badge(H.name); $("aCrest").innerHTML = badge(A.name);
  $("hElo").textContent = `Elo ${num(H.elo, 0)}`; $("aElo").textContent = `Elo ${num(A.elo, 0)}`;
  $("xg").textContent = `${num(d.xg.home, 2)} – ${num(d.xg.away, 2)}`;

  const bars = $("probbar").children;
  const labs = [`${H.name} kazanır`, "Beraberlik", `${A.name} kazanır`];
  p.forEach((v, i) => {
    bars[i].style.flex = `0 0 calc(${v * 100}% - 2px)`;
    bars[i].textContent = v > 0.08 ? pct(v, 0) : "";
    bars[i].onmousemove = (e) => showTip(e, `<b>${esc(labs[i])}</b><br>Olasılık: <b>${pct(v)}</b><br>Adil oran: <b>${num(d.fair_odds[i], 2)}</b>`);
    bars[i].onmouseleave = hideTip;
  });
  $("problegend").innerHTML = `<div>1 · ${esc(H.name)} <b>${pct(p[0])}</b></div><div>X · Beraberlik <b>${pct(p[1])}</b></div><div>2 · ${esc(A.name)} <b>${pct(p[2])}</b></div>`;

  const top = d.top_scores[0];
  const fav = p.indexOf(Math.max(...p));
  $("kpis").innerHTML = [
    ["En olası skor", `${top.score} <span style="font-size:12px;color:var(--text-secondary)">${pct(top.p)}</span>`],
    ["Model favorisi", ["1 · " + H.name, "X · Beraberlik", "2 · " + A.name][fav]],
    ["2,5 Üst", pct(d.markets["over_2.5"])],
    ["Karşılıklı gol", pct(d.markets.btts)],
  ].map(([k, v]) => `<div class="kpi"><div class="k">${k}</div><div class="v">${v}</div></div>`).join("");

  renderMatrix(d);
  $("topScores").innerHTML = d.top_scores.map((s) => `
    <div class="row"><div><span class="l">${esc(s.score)}</span><div class="minibar"><i style="width:${(s.p / d.top_scores[0].p) * 100}%"></i></div></div><div class="r">${pct(s.p)}</div></div>`).join("");

  const m = d.markets, dc = d.double_chance;
  const mk = [
    ["1,5 Üst / Alt", m["over_1.5"]], ["2,5 Üst / Alt", m["over_2.5"]], ["3,5 Üst / Alt", m["over_3.5"]],
    ["Karşılıklı gol var / yok", m.btts],
  ];
  $("markets").innerHTML = mk.map(([k, v]) => `<div class="row"><div class="l">${k}</div><div class="r">${pct(v)} <span style="color:var(--text-muted);font-weight:500">/ ${pct(1 - v)}</span></div></div>`).join("")
    + `<div class="row"><div class="l">Çifte şans 1X · 12 · X2</div><div class="r">${pct(dc["1X"], 0)} · ${pct(dc["12"], 0)} · ${pct(dc["X2"], 0)}</div></div>`
    + `<div class="row"><div class="l">Gol yemez: ${esc(H.name)} · ${esc(A.name)}</div><div class="r">${pct(m.home_clean_sheet, 0)} · ${pct(m.away_clean_sheet, 0)}</div></div>`;

  renderModels(d);
  matchComment(d);
  predictionDetails(d);
  renderEloChart($("eloChart"), [
    { name: H.name, color: COLORS.home, pts: H.elo_history },
    { name: A.name, color: COLORS.away, pts: A.elo_history },
  ], $("eloLegend"));

  $("l5hT").innerHTML = `<span style="color:var(--home)">●</span> ${esc(H.name)}`;
  $("l5aT").innerHTML = `<span style="color:var(--away)">●</span> ${esc(A.name)}`;
  $("l5h").innerHTML = matchList(H.last5);
  $("l5a").innerHTML = matchList(A.last5);
  renderCompare(d);
  renderSeason(d);
  renderH2H(d);
}

function renderMatrix(d) {
  const M = d.matrix, n = M.length;
  let mx = 0, bi = 0, bj = 0;
  M.forEach((r, i) => r.forEach((v, j) => { if (v > mx) { mx = v; bi = i; bj = j; } }));
  let html = `<table class="matrix"><tr><th></th>${M[0].map((_, j) => `<th class="axis-a">${j}</th>`).join("")}</tr>`;
  for (let i = 0; i < n; i++) {
    html += `<tr><th class="axis-h">${i}</th>`;
    for (let j = 0; j < n; j++) {
      const v = M[i][j], t = v / mx;
      const fg = t > 0.62 ? "#0e1117" : "#efefef";
      const res = i > j ? `${d.home.name} kazanır` : i === j ? "Beraberlik" : `${d.away.name} kazanır`;
      html += `<td class="${i === bi && j === bj ? "best" : ""}" style="background:${ramp(t)};color:${fg}" data-tip="<b>${esc(d.home.name)} ${i} – ${j} ${esc(d.away.name)}</b><br>Olasılık: <b>${pct(v, 2)}</b><br><span style='color:var(--text-secondary)'>${esc(res)}</span>">${v >= 0.005 ? num(v * 100, 1) : "·"}</td>`;
    }
    html += "</tr>";
  }
  html += `</table><p class="note">Değerler yüzde. 5'ten fazla gollü skorların toplam olasılığı: ${pct(d.matrix_other, 2)}</p>`;
  $("matrix").innerHTML = html;
  $("scaleMax").textContent = pct(mx, 1);
  $("matrix").querySelectorAll("td").forEach((td) => {
    td.onmousemove = (e) => showTip(e, td.dataset.tip);
    td.onmouseleave = hideTip;
  });
}

function renderModels(d) {
  const names = { ensemble: "MatchPulse Topluluk", poisson: "Poisson + Dixon-Coles", classifier: d.model.classifier, CatBoost:"CatBoost", XGBoost:"XGBoost", elo: "Yalnızca Elo" };
  $("models").innerHTML = `<div class="legend"><span><i class="sq" style="background:var(--home)"></i>1 · ${esc(d.home.name)}</span><span><i class="sq" style="background:var(--draw)"></i>X</span><span><i class="sq" style="background:var(--away)"></i>2 · ${esc(d.away.name)}</span></div>`
    + Object.entries(names).map(([k, nm]) => {
      const p = d.probs[k];
      return `<div style="margin:12px 0"><div style="display:flex;justify-content:space-between;font-size:12px;margin-bottom:5px"><span style="${k === "ensemble" ? "font-weight:700" : "color:var(--text-secondary)"}">${esc(nm)}</span>
        <span style="font-variant-numeric:tabular-nums;color:var(--text-secondary)">${pct(p[0], 0)} · ${pct(p[1], 0)} · ${pct(p[2], 0)}</span></div>
        <div class="probbar" data-model="${k}" style="height:${k === "ensemble" ? 16 : 10}px">${["h", "d", "a"].map((c, i) => `<div class="${c}" style="flex:0 0 calc(${p[i] * 100}% - 2px)"></div>`).join("")}</div></div>`;
    }).join("")
    + `<p class="note">Topluluk ağırlığı: Poisson ${pct(d.model.w_poisson, 0)}, ${esc(d.model.classifier)} ${pct(1 - d.model.w_poisson, 0)} · Dixon-Coles ρ = ${num(d.model.rho, 3)} · Elo beklenen skoru (ev avantajı dahil): ${pct(d.elo_expected)}</p>`;
}

function matchList(ms) {
  if (!ms.length) return `<div class="empty">Maç yok</div>`;
  return ms.map((m) => `
    <div class="match" data-tip="${esc(`<b>${m.venue === "H" ? "İç saha" : "Deplasman"} · ${m.opp}</b><br>${m.season} · ${m.date}<br>Skor: <b>${m.gf}–${m.ga}</b> (${RES[m.res]})<br>Şut: ${m.sf ?? "–"} · İsabetli: ${m.stf ?? "–"}<br>Elo: ${num(m.elo, 0)} · Rakip Elo: ${num(m.opp_elo, 0)}`)}">
      <span class="dt">${m.date}</span>
      <span class="vn">${m.venue === "H" ? "E" : "D"}</span>
      <span>${badge(m.opp)}${esc(m.opp)} <span class="ex">· Elo ${num(m.opp_elo, 0)}</span></span>
      <span class="sc">${m.gf}–${m.ga}</span>
      <span class="pill ${m.res}" title="${RES[m.res]}">${m.res}</span>
    </div>`).join("") + `<div class="formrow" style="margin-top:10px;gap:6px;align-items:center;font-size:12px;color:var(--text-secondary)">Form: ${ms.slice().reverse().map((m) => `<span class="pill sm ${m.res}">${m.res}</span>`).join("")} <span style="margin-left:auto">${ms.reduce((s, m) => s + (m.res === "G" ? 3 : m.res === "B" ? 1 : 0), 0)} puan / ${ms.length * 3}</span></div>`;
}
document.addEventListener("mousemove", (e) => {
  const extra = e.target.closest("[data-detail]");
  if (extra) return showTip(e,esc(extra.dataset.detail).replaceAll("\n","<br>"));
  const el = e.target.closest(".match[data-tip]");
  if (el) showTip(e, el.dataset.tip);
  else if (!e.target.closest("td,.probbar div,.chart,.hov,.ct")) hideTip();
});

window.addEventListener("scroll",hideTip,true);
document.addEventListener("mouseleave",hideTip);
function renderCompare(d) {
  const keep = ["pts_lt", "pts5", "gf5", "ga5", "stf5", "sta5", "sf5", "gf_ewm", "ga_ewm", "vgf5", "vga5", "sos5"];
  const rows = d.comparison.filter((c) => keep.includes(c.key));
  rows.unshift({ key: "elo", label: "Elo derecesi", home: d.home.elo, away: d.away.elo, lower_better: false });
  $("compare").innerHTML = rows.map((c) => {
    const h = c.home ?? 0, a = c.away ?? 0;
    let base = 0;
    if (c.key === "elo" || c.key === "sos5") base = Math.min(h, a) - 80;  // Elo ölçeğinde farkı göster
    const mx = Math.max(h - base, a - base, 1e-9);
    const hb = c.home == null ? 0 : ((h - base) / mx) * 100, ab = c.away == null ? 0 : ((a - base) / mx) * 100;
    const hBetter = c.lower_better ? h < a : h > a, eq = h === a;
    const f = (v) => v == null ? "–" : (Math.abs(v) >= 100 ? num(v, 0) : num(v, v % 1 === 0 && Math.abs(v) < 100 ? 0 : 1));
    const hint = [c.label, d.home.name+" · "+(c.home==null?"—":num(h,2)), d.away.name+" · "+(c.away==null?"—":num(a,2)), c.lower_better?"Düşük değer daha iyi":""].filter(Boolean).join("\n");
    return `<div class="cmp" data-detail="${esc(hint)}">
      <span class="hv ${eq ? "" : hBetter ? "better" : "worse"}">${f(c.home)}</span>
      <div class="hb"><i style="width:${hb}%"></i></div>
      <span class="lab">${esc(c.label)}${c.lower_better ? " ↓" : ""}</span>
      <div class="ab"><i style="width:${ab}%"></i></div>
      <span class="av ${eq ? "" : !hBetter ? "better" : "worse"}">${f(c.away)}</span></div>`;
  }).join("") + `<p class="note">↓ işaretli istatistiklerde düşük değer daha iyidir. Elo ve rakip gücü satırlarında çubuklar farkı göstermek için kesik eksenle çizilir. "İç saha/deplasman" satırları ev sahibinin iç saha, konuğun deplasman maçlarıdır.</p>`;
}

function renderSeason(d) {
  const H = d.home.season, A = d.away.season;
  $("seasonSub").textContent = H.season === A.season ? `${H.season} sezonu` : `${d.home.name}: ${H.season} · ${d.away.name}: ${A.season}`;
  const f = (v, k) => v == null ? "–" : k.endsWith("rate") ? pct(v, 0) : typeof v === "number" && v % 1 ? num(v, 2) : v;
  const rows = [["Oynanan", "played"], ["G-B-M", null], ["Atılan / yenen", null], ["Maç başı puan", "ppg"], ["İç saha puan ort.", "home_ppg"], ["Deplasman puan ort.", "away_ppg"], ["Gol yemediği maç", "clean_sheets"], ["Karşılıklı gol oranı", "btts_rate"], ["2,5 üst oranı", "over25_rate"], ["Maç başı şut / isabetli", null]];
  const cell = (S, lab, k) => {
    if (lab === "G-B-M") return `${S.w}-${S.d}-${S.l}`;
    if (lab === "Atılan / yenen") return `${S.gf} / ${S.ga}`;
    if (lab.startsWith("Maç başı şut")) return `${S.shots_pg == null ? "–" : num(S.shots_pg, 1)} / ${S.sot_pg == null ? "–" : num(S.sot_pg, 1)}`;
    return f(S[k], k);
  };
  $("seasonTbl").innerHTML = `<tr><th></th><th class="num" style="color:var(--home)">${esc(d.home.name)}</th><th class="num" style="color:var(--away)">${esc(d.away.name)}</th></tr>`
    + rows.map(([lab, k]) => `<tr><td style="color:var(--text-secondary)">${lab}</td><td class="num">${cell(H, lab, k)}</td><td class="num">${cell(A, lab, k)}</td></tr>`).join("");
}

function renderH2H(d) {
  const s = d.h2h_summary;
  $("h2hSub").textContent = s.played
    ? `Son 10 yılda ${s.played} maç · ${d.home.name} ${s.a_wins} G · ${s.draws} B · ${d.away.name} ${s.b_wins} G`
    : "Veri setinde aralarında maç yok";
  $("h2h").innerHTML = d.h2h.map((m) => {
    const w = m.hg > m.ag ? "h" : m.hg < m.ag ? "a" : "d";
    return `<div class="row" style="grid-template-columns:80px 1fr auto 1fr"><span class="dt" style="color:var(--text-muted);font-size:12px">${m.date}</span>
      <span style="text-align:right;${w === "h" ? "font-weight:700" : "color:var(--text-secondary)"}">${esc(m.home)}</span>
      <span class="r" style="padding:0 10px">${m.hg} – ${m.ag}</span>
      <span style="${w === "a" ? "font-weight:700" : "color:var(--text-secondary)"}">${esc(m.away)}</span></div>`;
  }).join("") || `<div class="empty">—</div>`;
}

/* ---------- Elo çizgi grafiği (crosshair + tooltip) ---------- */
function renderEloChart(el, series, legendEl, height = 260) {
  const W = Math.max(320, Math.round(el.clientWidth || 640)), Hh = height, m = { l: 44, r: 16, t: 10, b: 26 };
  const all = series.flatMap((s) => s.pts.map((p) => ({ t: +new Date(p.date), v: p.elo })));
  if (!all.length) { el.innerHTML = `<div class="empty">Veri yok</div>`; return; }
  series.forEach((s) => s.p = s.pts.map((p) => ({ t: +new Date(p.date), v: p.elo, d: p.date })));
  const t0 = Math.min(...all.map((p) => p.t)), t1 = Math.max(...all.map((p) => p.t));
  let v0 = Math.min(...all.map((p) => p.v)), v1 = Math.max(...all.map((p) => p.v));
  const step = (v1 - v0) > 300 ? 100 : 50;
  v0 = Math.floor((v0 - 10) / step) * step; v1 = Math.ceil((v1 + 10) / step) * step;
  const x = (t) => m.l + ((t - t0) / (t1 - t0 || 1)) * (W - m.l - m.r);
  const y = (v) => m.t + (1 - (v - v0) / (v1 - v0)) * (Hh - m.t - m.b);
  let g = "";
  for (let v = v0; v <= v1; v += step) g += `<line x1="${m.l}" x2="${W - m.r}" y1="${y(v)}" y2="${y(v)}" stroke="#2a2d33"/><text x="${m.l - 8}" y="${y(v) + 4}" text-anchor="end">${v}</text>`;
  const y0 = new Date(t0).getFullYear(), y1 = new Date(t1).getFullYear();
  const yStep = (y1 - y0) > 6 ? 2 : 1;
  for (let yr = y0 + 1; yr <= y1; yr += yStep) { const t = +new Date(yr, 0, 1); if (t > t0 && t < t1) g += `<line x1="${x(t)}" x2="${x(t)}" y1="${m.t}" y2="${Hh - m.b}" stroke="#22252b"/><text x="${x(t)}" y="${Hh - 8}" text-anchor="middle">${yr}</text>`; }
  if (v0 < 1500 && v1 > 1500) g += `<line x1="${m.l}" x2="${W - m.r}" y1="${y(1500)}" y2="${y(1500)}" stroke="#4a4e57" stroke-dasharray="3 4"/>`;
  const lines = series.map((s) => `<path d="${s.p.map((p, i) => (i ? "L" : "M") + x(p.t).toFixed(1) + "," + y(p.v).toFixed(1)).join("")}" fill="none" stroke="${s.color}" stroke-width="2" stroke-linejoin="round"/>`).join("");
  const dots = series.map((s, i) => `<circle class="cd${i}" r="4.5" fill="${s.color}" stroke="#191919" stroke-width="2" style="display:none"/>`).join("");
  el.innerHTML = `<svg viewBox="0 0 ${W} ${Hh}" role="img" aria-label="Elo gelişim grafiği">${g}${lines}<line class="cx" y1="${m.t}" y2="${Hh - m.b}" stroke="#777" stroke-width="1" style="display:none"/>${dots}<rect class="hit" x="${m.l}" y="0" width="${W - m.l - m.r}" height="${Hh}" fill="transparent"/></svg>`;
  if (legendEl) legendEl.innerHTML = series.map((s) => `<span><i style="background:${s.color}"></i>${esc(s.name)} · ${num(s.p.at(-1)?.v ?? 0, 0)}</span>`).join("") + `<span><i style="background:#4a4e57"></i>1500 = lig ortalaması</span>`;
  const svg = el.querySelector("svg"), hit = el.querySelector(".hit"), cx = el.querySelector(".cx");
  hit.addEventListener("mousemove", (e) => {
    const r = svg.getBoundingClientRect();
    const px = ((e.clientX - r.left) / r.width) * W;
    const t = t0 + ((px - m.l) / (W - m.l - m.r)) * (t1 - t0);
    let rows = "", tx = null;
    series.forEach((s, i) => {
      let best = null;
      for (const p of s.p) if (!best || Math.abs(p.t - t) < Math.abs(best.t - t)) best = p;
      const c = el.querySelector(".cd" + i);
      if (best && Math.abs(best.t - t) < 1000 * 86400 * 60) {
        c.style.display = ""; c.setAttribute("cx", x(best.t)); c.setAttribute("cy", y(best.v));
        rows += `<div class="tr"><span><span class="sw" style="background:${s.color}"></span>${esc(s.name)}</span><b>${num(best.v, 0)}</b></div>`;
        tx = tx ?? best.t;
      } else c.style.display = "none";
    });
    cx.style.display = ""; cx.setAttribute("x1", px); cx.setAttribute("x2", px);
    if (rows) showTip(e, `<div style="color:var(--text-secondary);margin-bottom:4px">${new Date(tx).toLocaleDateString("tr-TR")}</div>${rows}`);
  });
  hit.addEventListener("mouseleave", () => { hideTip(); cx.style.display = "none"; el.querySelectorAll("circle").forEach((c) => (c.style.display = "none")); });
}

/* =================================================================== PUAN DURUMU */
async function loadStandings() {
  const s = await api("/api/standings");
  $("stTitle").textContent = `Puan durumu · ${s.season}`;
  $("stTbl").innerHTML = `<tr><th>#</th><th>Takım</th><th class="num">O</th><th class="num">G</th><th class="num">B</th><th class="num">M</th><th class="num">AG</th><th class="num">YG</th><th class="num">AV</th><th class="num">P</th><th>Son 5</th><th class="num">Elo</th></tr>`
    + s.rows.map((r) => `<tr class="hov" style="cursor:pointer" data-id="${esc(r.id)}"><td>${r.pos}</td><td style="font-weight:600">${badge(r.name)}${esc(r.name)}</td><td class="num">${r.O}</td><td class="num">${r.G}</td><td class="num">${r.B}</td><td class="num">${r.M}</td><td class="num">${r.AG}</td><td class="num">${r.YG}</td><td class="num">${r.AV > 0 ? "+" : ""}${r.AV}</td><td class="num" style="font-weight:700">${r.P}</td><td><div class="formrow">${r.form.map((f) => `<span class="pill sm ${f}" title="${RES[f]}">${f}</span>`).join("")}</div></td><td class="num">${num(r.elo, 0)}</td></tr>`).join("");
  $("stTbl").querySelectorAll("tr[data-id]").forEach((tr) => tr.addEventListener("click", () => { $("teamSel").value = tr.dataset.id; loaded.team = true; openTab("team"); loadTeam(tr.dataset.id); }));
}

/* =================================================================== ELO */
async function loadElo() {
  const rows = await api("/api/elo");
  const lo = Math.floor((Math.min(...rows.map((r) => r.elo)) - 40) / 50) * 50, hi = Math.max(...rows.map((r) => r.elo));
  $("eloRank").innerHTML = rows.map((r, i) => {
    const ch = r.change30;
    const chs = ch == null ? "" : `<span style="color:${ch >= 0 ? "var(--good)" : "var(--critical)"};font-size:12px">${ch >= 0 ? "▲" : "▼"} ${num(Math.abs(ch), 1)}</span>`;
    return `<div class="hov" style="display:grid;grid-template-columns:28px 160px 1fr 64px 64px;gap:10px;align-items:center;padding:5px 0" data-tip="<b>${esc(r.name)}</b><br>Elo: <b>${num(r.elo, 1)}</b>${ch == null ? "" : `<br>30 günlük değişim: ${ch >= 0 ? "+" : ""}${num(ch, 1)}`}">
      <span style="color:var(--text-muted)">${i + 1}</span><span style="font-weight:600">${badge(r.name)}${esc(r.name)}</span>
      <div style="height:14px;background:var(--surface-2);border-radius:4px"><div style="height:100%;width:${((r.elo - lo) / (hi - lo)) * 100}%;background:var(--home);border-radius:0 4px 4px 0"></div></div>
      <span style="text-align:right;font-weight:700;font-variant-numeric:tabular-nums">${num(r.elo, 0)}</span>${chs}</div>`;
  }).join("") + `<p class="note">Çubuklar ${lo} Elo'dan başlar (kesik eksen) ki takımlar arası farklar okunabilsin.</p>`;
  $("eloRank").querySelectorAll("[data-tip]").forEach((el) => { el.onmousemove = (e) => showTip(e, el.dataset.tip); el.onmouseleave = hideTip; });
}

/* =================================================================== TAKIM */
async function loadTeam(id) {
  if (!id) return;
  const t = await api(`/api/team/${encodeURIComponent(id)}`);
  $("tLast").innerHTML = matchList(t.last10);
  const S = t.season;
  $("tSeasonSub").innerHTML = `${badge(t.name)}${esc(t.name)} · ${S.season} · Elo ${num(t.elo, 0)}`;
  const rows = [["Oynanan", S.played], ["Galibiyet - beraberlik - mağlubiyet", `${S.w} - ${S.d} - ${S.l}`], ["Atılan / yenen gol", `${S.gf} / ${S.ga}`],
    ["Maç başı puan", num(S.ppg, 2)], ["İç saha / deplasman puan ort.", `${S.home_ppg == null ? "–" : num(S.home_ppg, 2)} / ${S.away_ppg == null ? "–" : num(S.away_ppg, 2)}`],
    ["Gol yemediği maç", S.clean_sheets], ["Karşılıklı gol oranı", pct(S.btts_rate, 0)], ["2,5 üst oranı", pct(S.over25_rate, 0)],
    ["Maç başı şut / isabetli şut", `${S.shots_pg == null ? "–" : num(S.shots_pg, 1)} / ${S.sot_pg == null ? "–" : num(S.sot_pg, 1)}`]];
  $("tSeason").innerHTML = rows.map(([k, v]) => `<div class="row"><div class="l">${k}</div><div class="r">${v}</div></div>`).join("");
  renderEloChart($("tElo"), [{ name: t.name, color: COLORS.home, pts: t.elo_history }], null, 240);
}

/* =================================================================== MODEL */
async function loadModel() {
  const M = await api("/api/metrics");
  $("mSub").textContent = `Test: ${M.data.split.test.join(", ")} (${M.data.test} maç) · Eğitim: ${M.data.split.train[0]} – ${M.data.split.train.at(-1)} (${M.data.train}) · Doğrulama: ${M.data.split.valid.join(", ")} (${M.data.valid})`;
  $("drawTest").innerHTML=drawSummary(M.draw);
  const ents = Object.entries(M.test);
  const cols = [["accuracy", "Doğruluk", 1], ["log_loss", "Log loss", -1], ["brier", "Brier", -1], ["rps", "RPS", -1]];
  const modelRows = ents.filter(([k]) => !k.startsWith("Bahis"));
  const best = Object.fromEntries(cols.map(([c, , s]) => [c, s > 0 ? Math.max(...modelRows.map(([, v]) => v[c])) : Math.min(...modelRows.map(([, v]) => v[c]))]));
  $("mTbl").innerHTML = `<tr><th>Model</th>${cols.map(([, l]) => `<th class="num">${l}</th>`).join("")}<th class="num">Maç</th></tr>`
    + ents.map(([k, v]) => `<tr class="${k.startsWith("MatchPulse") ? "hl" : ""}"><td style="${k.startsWith("MatchPulse") ? "font-weight:700" : k.startsWith("Bahis") ? "color:var(--text-secondary);font-style:italic" : ""}">${esc(k)}</td>${cols.map(([c, , s]) => `<td class="num ${!k.startsWith("Bahis") && v[c] === best[c] ? "best" : ""}">${c === "accuracy" ? pct(v[c]) : num(v[c], 4)}</td>`).join("")}<td class="num">${v.n}</td></tr>`).join("");

  // karışıklık matrisi
  const C = M.confusion, lab = ["1", "X", "2"], mx = Math.max(...C.flat()), tot = C.flat().reduce((a, b) => a + b, 0);
  $("conf").innerHTML = `<table class="matrix"><tr><th style="font-size:10px">Gerçek ↓ Tahmin →</th>${lab.map((l) => `<th>${l}</th>`).join("")}</tr>`
    + C.map((r, i) => `<tr><th>${lab[i]}</th>${r.map((v, j) => `<td style="background:${ramp(v / mx)};color:${v / mx > 0.62 ? "#0e1117" : "#efefef"};height:52px" data-tip="Gerçek <b>${lab[i]}</b>, tahmin <b>${lab[j]}</b><br>${v} maç (${pct(v / tot)})">${v}</td>`).join("")}</tr>`).join("")
    + `</table><p class="note">Beraberlik nadiren en yüksek olasılık olur; bu futbol tahmininde beklenen bir durumdur, olasılıklar yine de kalibre edilir. Test setinde dağılım: 1 ${pct(M.class_freq_test[0], 0)} · X ${pct(M.class_freq_test[1], 0)} · 2 ${pct(M.class_freq_test[2], 0)}</p>`;
  $("conf").querySelectorAll("td").forEach((td) => { td.onmousemove = (e) => showTip(e, td.dataset.tip); td.onmouseleave = hideTip; });

  // kalibrasyon
  const W = 300, Hc = 260, m = { l: 36, r: 10, t: 10, b: 30 };
  const sx = (v) => m.l + v * (W - m.l - m.r), sy = (v) => m.t + (1 - v) * (Hc - m.t - m.b);
  let g = "";
  for (let v = 0; v <= 1.001; v += 0.25) g += `<line x1="${sx(0)}" x2="${sx(1)}" y1="${sy(v)}" y2="${sy(v)}" stroke="#2a2d33"/><text x="${m.l - 6}" y="${sy(v) + 4}" text-anchor="end">${Math.round(v * 100)}</text><text x="${sx(v)}" y="${Hc - 10}" text-anchor="middle">${Math.round(v * 100)}</text>`;
  g += `<line x1="${sx(0)}" y1="${sy(0)}" x2="${sx(1)}" y2="${sy(1)}" stroke="#6b6f78" stroke-dasharray="4 4"/>`;
  const pts = M.calibration;
  g += `<path d="${pts.map((p, i) => (i ? "L" : "M") + sx(p.pred) + "," + sy(p.obs)).join("")}" fill="none" stroke="${COLORS.home}" stroke-width="2"/>`;
  g += pts.map((p) => `<circle cx="${sx(p.pred)}" cy="${sy(p.obs)}" r="5" fill="${COLORS.home}" stroke="#191919" stroke-width="2"/><circle class="ct" cx="${sx(p.pred)}" cy="${sy(p.obs)}" r="12" fill="transparent" data-tip="Aralık ${p.bin}<br>Ort. tahmin: <b>${pct(p.pred)}</b><br>Gerçekleşen: <b>${pct(p.obs)}</b><br>${p.n} olasılık"/>`).join("");
  $("calib").innerHTML = `<div class="legend"><span><i style="background:${COLORS.home}"></i>Topluluk modeli</span><span><i style="background:#6b6f78"></i>Mükemmel kalibrasyon</span></div><svg viewBox="0 0 ${W} ${Hc}">${g}<text x="${sx(0.5)}" y="${Hc + 4}" text-anchor="middle" style="font-size:10px">Tahmin (%)</text></svg>`;
  $("calib").querySelectorAll(".ct").forEach((c) => { c.onmousemove = (e) => showTip(e, c.dataset.tip); c.onmouseleave = hideTip; });

  // özellik önemi
  const imx = Math.max(...M.importance.map((r) => r.value));
  $("imp").innerHTML = M.importance.map((r) => `<div data-detail="${esc(featLabel(r.feature))}&#10;Özellik karıştırıldığında log loss değişimi ${num(r.value,5)}&#10;5 tekrarın ortalaması" style="margin:7px 0"><div style="display:flex;justify-content:space-between;font-size:12px"><span style="color:var(--text-secondary)">${esc(featLabel(r.feature))}</span><span style="font-variant-numeric:tabular-nums">${num(r.value * 1000, 1)}‰</span></div><div class="minibar" style="height:8px"><i style="width:${Math.max(0, r.value / imx) * 100}%"></i></div></div>`).join("");

  const e = M.elo, h = M.hyper;
  $("method").innerHTML = `<h3>Yöntem</h3>
    <p><b>Veri.</b> football-data.co.uk Süper Lig (T1) sonuçları, ${M.data.seasons[0]} – ${M.data.seasons.at(-1)} (son 10 sezon, ${M.data.matches.toLocaleString("tr-TR")} maç; 2016-17 yalnızca Elo ısınması için). Skor, şut, isabetli şut ve bahis oranları (yalnızca kıyas için).</p>
    <p><b>Elo.</b> Gol farkına duyarlı Elo. Parametreler yalnızca eğitim sezonlarında Brier skoru en aza indirilerek ızgara aramayla seçildi: K = <code>${e.k}</code>, ev avantajı = <code>${e.hfa}</code> puan, sezonlar arası taşıma = <code>${e.carry}</code> (sezon başında puanlar 1500'e doğru %${Math.round((1 - e.carry) * 100)} çekilir). Ligde yeni görülen takımlar mevcut puanların %${e.new_team_pct}'lik diliminden başlar.</p>
    <p><b>Özellikler (${M.data.n_features}).</b> Maç öncesi Elo'lar ve farkı; her iki takım için son 5 maçta puan, atılan/yenen gol, şut, isabetli şut; üssel ağırlıklı kısa vade (yarı ömür 6 maç) ve uzun vade (yarı ömür 20 maç) puan, gol ve isabetli şut ortalamaları; son 5 rakibin ortalama Elo'su (fikstür zorluğu); iç saha/deplasmana özel son 5 maç gol ortalamaları; hücum-savunma etkileşimleri. Tüm özellikler yalnızca maçtan önceki bilgiyle hesaplanır.</p>
    <p><b>Modeller.</b> (1) Ev ve deplasman golleri için iki Poisson GLM (α = <code>${h.poisson_alpha}</code>), düşük skorlar için Dixon-Coles düzeltmesi (ρ = <code>${num(h.dixon_coles_rho, 3)}</code>), sonra 0–7 gol skor matrisi, buradan 1X2, alt/üst ve karşılıklı gol. (2) Doğrudan 1X2 sınıflandırıcısı: ${esc(h.classifier)} (${esc(JSON.stringify(h.classifier_params))}), Gradient Boosting adaylarıyla birlikte doğrulama sezonunda seçildi. (3) Topluluk: Poisson ağırlığı <code>${h.ensemble_w_poisson}</code>, doğrulamada log loss en aza indirilerek seçildi.</p>
    <p><b>Doğrulama.</b> Zaman sıralı bölme (geleceği görmeden): eğitim ${M.data.split.train[0]}–${M.data.split.train.at(-1)}, doğrulama ${M.data.split.valid[0]}, test ${M.data.split.test.join(" + ")}. Test için model eğitim+doğrulama verisiyle yeniden eğitildi; sitede kullanılan son model tüm veriyle eğitildi. Test setinde gol tahmini ortalama mutlak hatası: <code>${num(M.goal_mae, 3)}</code> gol.</p>`;
}
const FL = { elo_h: "Ev Elo", elo_a: "Dep. Elo", elo_diff: "Elo farkı", att_h_vs_def_a: "Ev hücumu × dep. savunması", att_a_vs_def_h: "Dep. hücumu × ev savunması" };
const SL = { pts5: "puan (son 5)", gf5: "atılan gol (son 5)", ga5: "yenen gol (son 5)", sf5: "şut (son 5)", sa5: "rakip şutu (son 5)", stf5: "isabetli şut (son 5)", sta5: "rakip isabetli şut (son 5)", gf_ewm: "atılan gol (ağırlıklı)", ga_ewm: "yenen gol (ağırlıklı)", stf_ewm: "isabetli şut (ağırlıklı)", pts_ewm: "puan (ağırlıklı)", pts_lt: "puan (uzun vade)", gf_lt: "atılan gol (uzun vade)", ga_lt: "yenen gol (uzun vade)", stf_lt: "isabetli şut (uzun vade)", sta_lt: "rakip isabetli şut (uzun v.)", sta_ewm: "rakip isabetli şut (ağ.)", sos5: "rakip gücü (son 5)", vgf5: "iç saha/dep. gol (son 5)", vga5: "iç saha/dep. yenen (son 5)" };
const featLabel = (f) => FL[f] || (f.startsWith("h_") ? "Ev: " : "Dep.: ") + (SL[f.slice(2)] || f);

let rT;
addEventListener("resize", () => { clearTimeout(rT); rT = setTimeout(() => { if (current.home) renderEloChart($("eloChart"), [{ name: current.home.name, color: COLORS.home, pts: current.home.elo_history }, { name: current.away.name, color: COLORS.away, pts: current.away.elo_history }], $("eloLegend")); if (loaded.team) loadTeam($("teamSel").value); }, 200); });
init().catch((e) => { $("perr").innerHTML = `<div class="err">Başlatılamadı: ${esc(e.message)}</div>`; });



function drawSummary(s) {
  return `<h3>Beraberlik modeli · ${s.n} test maçı</h3>
    <p>${s.flagged} sinyalden ${s.hits} doğru · Kesinlik ${s.flagged?pct(s.hits/s.flagged):"—"} · ${s.actual} beraberliğin ${s.actual?pct(s.hits/s.actual):"—"} kadarı yakalandı.</p>
    <div class="sub">İkili lojistik regresyon · Doğrulama sezonunda makro F1 ile seçilen eşik ${pct(s.threshold)}. Ana tahmini değiştirmez.</div>`;
}

function explainPick(d) {
  const {changes,outcome}=d.why, s=d.draw;
  const top=Math.max(.01,...changes.map(x=>Math.abs(x.delta)));
  $("why").innerHTML=`<h3>Tahmini ne etkiliyor?</h3><p class="sub">${esc([d.home.name+" galibiyeti","Beraberlik",d.away.name+" galibiyeti"][outcome])} · Topluluk modeli</p>
    ${changes.map(x=>`<div class="factor"><span>${esc(x.label)}</span><div><i style="width:${50*Math.abs(x.delta)/top}%;${x.delta<0?"right:50%;background:var(--away)":"left:50%"}"></i></div><b>${x.delta>0?"+":""}${num(100*x.delta,1)} pp</b></div>`).join("")}
    <p class="note">Her grup tek başına veri medyanına getirildiğinde oluşan fark, yüzde puan (pp) olarak gösterilir. Artı değer gerçek verinin olasılığı yükselttiğini gösterir. Etkiler toplanmaz.</p>`;
  $("drawSignal").innerHTML=`<h3>Beraberlik olasılığı</h3><div class="bigStat">${pct(s.p)}</div>
    <b>${s.p>=s.threshold?"Beraberlik sinyali var":"Sinyal eşiğinin altında"}</b>
    <p class="sub">Elo farkı, gol ortalamaları ve son beş maçtaki puan farkına göre hesaplanır.</p>${drawSummary(s)}`;
}

$("savePick").onclick=async()=>{
  const d=current, button=$("savePick");
  button.disabled=true;
  try {
    await api("/api/history",{method:"POST",body:new URLSearchParams({home:d.home.id,away:d.away.id})});
    if(d===current) $("saveMsg").textContent="Kaydedildi · Tahmin Geçmişi bölümünde takip edebilirsin.";
  } catch(e) {
    if(d===current) { $("saveMsg").textContent=e.message; button.disabled=false; }
  }
};

function recordList(rows) {
  if(!rows.length) return '<p class="note">Henüz kayıt yok. Maç Tahmini ekranında oynanmamış bir eşleşme seçip kaydet.</p>';
  return rows.map(r=>`<div class="pickrow"><div><b>${badge(r.home)}${esc(r.home)} – ${badge(r.away)}${esc(r.away)}</b><small>${r.created.replace("T"," ")} · 1 / X / 2 &nbsp; ${r.models.ensemble.map(p=>pct(p)).join(" / ")}</small></div>
    <div><b>MS ${"1X2"[r.choice]}</b> · ${r.score||"—"}<small style="color:${r.score?(r.actual===r.choice?"#50cd85":"#ff9965"):"var(--text-secondary)"}">${r.score?(r.actual===r.choice?"Doğru":"Yanlış"):"Bekliyor"}</small></div></div>`).join("");
}

async function overview(tab) {
  const box=$("tab-"+tab);
  try {
    const {rows,fixtures}=await api("/api/history");
    const done=rows.filter(r=>r.score), hits=done.filter(r=>r.actual===r.choice).length;
    const stats=(a)=>`<div class="stats">${a.map(([k,v])=>`<div class="card"><small>${k}</small><strong>${v}</strong></div>`).join("")}</div>`;
    const title=(t,n)=>`<div class="lineup"><div><small>${n}</small><h1>${t}</h1></div><button class="btn accent" data-go="predict">Maç tahmini →</button></div>`;
    const success=done.length?pct(hits/done.length):"—";
    if(tab==="history") {
      box.innerHTML=title("Tahmin geçmişi","KAYDEDİLEN MAÇLAR")+stats([["Toplam",rows.length],["Bekleyen",rows.length-done.length],["Doğru",hits+" / "+done.length],["Başarı",success]])+
      `<div class="card space"><h3>Maç sonuçları</h3><p class="sub">Her eşleşmenin ilk kaydı saklanır. Bu sezon kayıt gününden sonra oynanan lig maçları veri güncellenince eşleşir. Aynı gün oynanan maçlar değerlendirilmez.</p>
      <div class="filters"><button class="btn" data-filter="all">Tümü</button><button class="btn" data-filter="pending">Bekleyen</button><button class="btn" data-filter="done">Sonuçlanan</button></div><div id="picks">${recordList(rows)}</div></div>
      <div class="card space"><h3>Kaydedilen maçlarda model başarısı</h3>${["ensemble","CatBoost","XGBoost"].map(k=>`<div class="pickrow">${k==="ensemble"?"MatchPulse":k}<b>${done.length?pct(done.filter(r=>k==="ensemble"?r.choice===r.actual:r.models[k].indexOf(Math.max(...r.models[k]))===r.actual).length/done.length):"—"}</b></div>`).join("")}</div>`;
      box.querySelectorAll("[data-filter]").forEach(b=>b.onclick=()=>{
        const f=b.dataset.filter;
        $("picks").innerHTML=recordList(f==="all"?rows:f==="done"?done:rows.filter(r=>!r.score));
      });
    } else {
      const [table,m]=await Promise.all([api("/api/standings"),api("/api/metrics")]);
      const points=t=>t.form.reduce((s,v)=>s+(v==="G"?3:v==="B"?1:0),0);
      const formTeams=table.rows.slice().sort((a,b)=>points(b)-points(a)).slice(0,5);
      const games=await Promise.all(fixtures.map(f=>api("/api/predict?"+new URLSearchParams({home:f.h,away:f.a}))));
      const top=Math.max(...games.map(g=>Math.max(...g.probs.ensemble)));
      const drawMax=Math.max(...games.map(g=>g.draw.p));
      function summary(g){
        const p=g.probs.ensemble, best=Math.max(...p);
        return `MS ${"1X2"[p.indexOf(best)]} · ${pct(best)} ${best===top?"· En yüksek olasılık":""} · X modeli ${pct(g.draw.p)} ${g.draw.p===drawMax?"· En yüksek X":""}`;
      }
      box.innerHTML=title("Lig özeti",esc(table.season)+" · SÜPER LİG")+stats([["Test doğruluğu",pct(m.test["MatchPulse Topluluk"].accuracy)],["Kayıt başarısı",success],["Bekleyen tahmin",rows.length-done.length],["Son maç",m.data.last_date.split("-").reverse().join(".")]])+
      `<div class="grid g-main space"><div class="grid"><div class="card"><h3>Yaklaşan maçlar</h3>
      ${fixtures.map((f,i)=>`<div class="pickrow"><div>${badge(f.home)}${esc(f.home)} – ${badge(f.away)}${esc(f.away)}<small>${f.day} · ${summary(games[i])}</small></div><button class="btn" data-match="${i}">İncele →</button></div>`).join("")||'<p class="note">Fikstür dosyasında yarından itibaren listelenen Süper Lig maçı yok. Veriyi güncelle ile yeniden kontrol edebilirsin.</p>'}</div>
      <div class="card"><h3>Son tahminler</h3>${recordList(rows.slice(0,4))}<button class="btn space" data-go="history">Tüm kayıtlar →</button></div></div>
      <div class="card"><label for="favorite"><b>Favori takımım</b></label>
      <select class="space" id="favorite"><option value="">Takım seç</option>${table.rows.map(t=>`<option value="${esc(t.id)}">${esc(t.name)}</option>`).join("")}</select>
      <p id="favInfo" class="note"></p><hr style="border:0;border-top:1px solid var(--border);margin:20px 0"><h3>Formda takımlar</h3><p class="sub">Son beş lig maçında alınan puan</p>${formTeams.map(t=>`<div class="pickrow"><div>${badge(t.name)}${esc(t.name)}<small>${t.form.join(" · ")}</small></div><b>${points(t)} / 15</b></div>`).join("")}<button class="btn space" data-go="standings">Puan durumu →</button></div></div>`;
      function showFavorite(){
        const t=table.rows.find(t=>t.id===$("favorite").value);
        $("favInfo").textContent=t?`${t.pos}. sıra · ${t.P} puan · ${Math.round(t.elo)} Elo · ${t.form.join(" ")}`:"Seçim bu tarayıcıda saklanır.";
      }
      $("favorite").value=localStorage.getItem("mp.favorite")||"";
      $("favorite").onchange=()=>{localStorage.setItem("mp.favorite",$("favorite").value);showFavorite()};
      showFavorite();
      box.querySelectorAll("[data-match]").forEach(b=>b.onclick=()=>{
        const f=fixtures[b.dataset.match];
        $("home").value=f.h; $("away").value=f.a; openTab("predict"); predict();
      });
    }
    box.querySelectorAll("[data-go]").forEach(b=>b.onclick=()=>openTab(b.dataset.go));
  } catch(e) {box.textContent="Yüklenemedi · "+e.message;}
}

function badge(name) {
  const club = TEAMS.find(t => t.name === name);
  if (!club) return "";
  return `<img class="club-logo" src="/static/logos/${encodeURIComponent(club.id)}.png" alt="">`;
}

document.addEventListener("error", e => {
  if (!e.target.matches?.(".club-logo")) return;
  const crest = e.target.closest(".crest");
  if (crest) crest.textContent = initials(crest.id === "hCrest" ? current.home.name : current.away.name);
  else e.target.remove();
}, true);

function matchComment(d) {
  if (!$("comment")) $("why").parentElement.insertAdjacentHTML("beforebegin", `<article id="comment" class="card space" aria-live="polite"></article>`);
  const {home:h, away:a, probs, xg, draw} = d;
  const p = probs.ensemble;
  const [first, second] = [0,1,2].sort((i,j) => p[j]-p[i]);
  const outcomes = [h.name+" galibiyeti", "beraberlik", a.name+" galibiyeti"];
  const gap = 100*(p[first]-p[second]);
  const lead = gap < 0.05
    ? `${outcomes[first]} ile ${outcomes[second]} aynı olasılığa sahip (${pct(p[first])}).`
    : `Modelin en olası gördüğü sonuç ${pct(p[first])} ile ${outcomes[first]}. İkinci sıradaki olasılıkla (${outcomes[second]}, ${pct(p[second])}) fark ${num(gap)} yüzde puan.`;
  const points = t => t.last5.reduce((total,g) => total + ({G:3,B:1,M:0}[g.res] ?? 0),0);
  const form = h.last5.length===5 && a.last5.length===5 ?
    `Son beş lig maçında ${h.name} ${points(h)}, ${a.name} ${points(a)} puan topladı.` : "";
  const goals = `Gol beklentisi ev sahibi için ${num(xg.home,2)}, deplasman için ${num(xg.away,2)}. Poisson modeline göre `+
    (d.markets["over_2.5"] >= .5 ? `en az üç gol olasılığı ${pct(d.markets["over_2.5"])}.` :
    `en fazla iki gol olasılığı ${pct(1-d.markets["over_2.5"])}.`);
  const votes = ["poisson","classifier","elo","CatBoost","XGBoost"].map(k=>probs[k].indexOf(Math.max(...probs[k])));
  const agree = votes.filter(v=>v===first).length;
  const split = new Set(votes).size===1 ? "Beş model de aynı sonucu öne çıkarıyor." :
    `Beş modelden ${agree} tanesi toplulukla aynı sonucu öne çıkarıyor.`;
  const signal = draw.p >= draw.threshold ? ` Ayrı beraberlik modeli ${pct(draw.p)} ile sinyal eşiğine ulaştı.` : "";
  $("comment").innerHTML = `<h3>Maç yorumu</h3><p>${esc(lead)} ${esc(form)}</p><p>${esc(goals)}</p><p>${esc(split+signal)}</p>`;
}

function detail(el, text) {
  el.dataset.detail = text;
}

function predictionDetails(d) {
  const sides = [d.home.name, "Beraberlik", d.away.name];
  $("models").querySelectorAll(".probbar").forEach((bar,i)=>{
    const key = bar.dataset.model;
    const name = bar.previousElementSibling.firstElementChild.textContent;
    [...bar.children].forEach((cell,j)=>{
      const value=d.probs[key][j], diff=100*(value-d.probs.ensemble[j]);
      detail(cell, name+" · "+sides[j]+"\nOlasılık "+pct(value,2)+
        (i ? "\nTopluluktan fark "+(diff>0?"+":"")+num(diff,2)+" yüzde puan" : ""));
    });
  });
  $("topScores").querySelectorAll(".row").forEach((el,i)=>{
    const s=d.top_scores[i];
    detail(el, d.home.name+" "+s.score+" "+d.away.name+"\nSkor olasılığı "+pct(s.p,2));
  });
  $("why").querySelectorAll(".factor").forEach((el,i)=>{
    const {label,delta}=d.why.changes[i], j=d.why.outcome, p=d.probs.ensemble[j];
    detail(el,label+" · "+sides[j]+"\nMevcut olasılık "+pct(p,2)+"\nTipik değerlerle "+pct(p-delta,2));
  });
}


