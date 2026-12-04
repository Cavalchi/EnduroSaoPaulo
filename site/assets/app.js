/*
 * EnduroMetrics — page controller: loads data/race.json, applies EN/PT text,
 * renders every section and keeps the what-if and navigation interactive.
 */
(function () {
  const store = {
    get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
    set(k, v) { try { localStorage.setItem(k, v); } catch (e) { /* private mode */ } },
  };

  let D = null;
  let lang = store.get("em-lang") || ((navigator.language || "").toLowerCase().startsWith("pt") ? "pt" : "en");

  /* Translate + fill {key} / {key|decimals} from facts, meta and optional extras. */
  function T(key, extra) {
    const dict = I18N[lang] || I18N.en;
    const s = dict[key] != null ? dict[key] : (I18N.en[key] != null ? I18N.en[key] : key);
    const vars = Object.assign({}, D ? D.meta : {}, D ? D.meta.weather : {}, D ? D.facts : {}, extra || {});
    return s.replace(/\{(\w+)(?:\|(\d))?\}/g, (m, k, dec) => {
      const v = vars[k];
      if (v == null) return m;
      return dec != null ? Number(v).toFixed(Number(dec)) : v;
    });
  }

  const tip = {
    el: document.getElementById("tooltip"),
    show(ev, html) {
      const p = ev.touches ? ev.touches[0] : ev;
      this.el.innerHTML = html;
      this.el.classList.add("show");
      const w = this.el.offsetWidth, h = this.el.offsetHeight;
      let x = p.clientX + 14, y = p.clientY - h - 12;
      if (x + w > window.innerWidth - 8) x = p.clientX - w - 14;
      if (y < 8) y = p.clientY + 16;
      this.el.style.left = x + "px"; this.el.style.top = y + "px";
    },
    hide() { this.el.classList.remove("show"); },
  };

  function applyText() {
    document.documentElement.lang = lang === "pt" ? "pt-BR" : "en";
    document.title = T("meta.title");
    document.querySelectorAll("[data-i18n]").forEach((n) => { n.innerHTML = T(n.dataset.i18n); });
    document.querySelectorAll(".lang button").forEach((b) => b.classList.toggle("active", b.dataset.lang === lang));
    document.getElementById("report-link").href = lang === "pt" ? "/relatorio/" : "/report/";
  }

  function renderStats() {
    const F = D.facts;
    const stats = [
      ["alpine", "stat.led", F.laps_led, "stat.led.sub"],
      ["bad", "stat.pos", "P" + F.final_position, "stat.pos.sub"],
      ["", "stat.stops", `${F.stops_alpine}`, "stat.stops.sub"],
      ["gold", "stat.proj", "P" + F.projected_position, "stat.proj.sub"],
    ];
    document.getElementById("hero-stats").innerHTML = stats.map(([cls, l, v, s]) =>
      `<div class="stat ${cls}"><div class="stat-label">${T(l)}</div><div class="stat-value">${v}</div><div class="stat-sub">${T(s)}</div></div>`).join("");
  }

  function renderLegend() {
    const C = Charts.C;
    document.getElementById("timeline-legend").innerHTML = [
      [`background:${C.alpine}`, "tl.leg.alpine"], [`background:${C.bmw}`, "tl.leg.bmw"],
      [`background:${C.other}`, "tl.leg.other"], [`background:${C.gold};width:3px;height:14px`, "tl.leg.stop"],
    ].map(([st, k]) => `<span><i style="${st}"></i>${T(k)}</span>`).join("");
  }

  const gapLabel = (c) => {
    if (c.gap_s === 0) return "—";
    if (c.gap_s != null) return (c.gap_s >= 60 ? `+${Math.floor(c.gap_s / 60)}:${(c.gap_s % 60).toFixed(3).padStart(6, "0")}` : `+${c.gap_s.toFixed(3)}`);
    const n = parseInt(c.gap, 10);
    return `+${n} ${n === 1 ? T("race.lapped") : T("race.lapped_pl")}`;
  };
  const rowClass = (car) => car === "35" ? "alpine" : car === "15" ? "bmw" : "";
  const esc = (s) => String(s).replace(/[&<>"]/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[ch]));

  let raceClass = "HYPERCAR";
  function renderClassification() {
    const rows = D.classification.filter((c) => c.class === raceClass);
    document.querySelectorAll("#class-tabs button").forEach((b) => {
      b.classList.toggle("active", b.dataset.class === raceClass);
      b.setAttribute("aria-selected", b.dataset.class === raceClass);
    });
    document.getElementById("table-classification").innerHTML =
      `<thead><tr><th class="num">${T("race.pos")}</th><th>${T("race.car")}</th><th>${T("race.team")}</th><th>${T("race.drivers")}</th>
        <th class="num">${T("race.laps")}</th><th class="num">${T("race.gap")}</th><th class="num">${T("race.stops")}</th><th class="num">${T("race.pit")}</th></tr></thead>
       <tbody>${rows.map((c, i) => `<tr class="${rowClass(c.car)}">
        <td class="num">${i + 1}</td><td><span class="car-badge">#${esc(c.car)}</span></td><td>${esc(c.team)}</td>
        <td class="drivers">${esc(c.drivers)}</td><td class="num">${c.laps}</td><td class="num">${gapLabel(c)}</td>
        <td class="num">${c.stops}</td><td class="num">${c.pit_time.toFixed(1)}s</td></tr>`).join("")}</tbody>`;
  }

  function renderConditions() {
    const w = D.meta.weather;
    const rows = [
      [T("race.air"), `${w.air[0].toFixed(1)}–${w.air[1].toFixed(1)} °C`],
      [T("race.track"), `${w.track[0].toFixed(1)}–${w.track[1].toFixed(1)} °C`],
      [T("race.hum"), `${w.humidity[0]}–${w.humidity[1]}%`],
      [T("race.rain"), w.rain_readings ? w.rain_readings : T("race.none")],
      ["Interlagos", `${D.meta.lap_km} km`],
      [T("race.laps"), D.meta.race_laps],
    ];
    document.getElementById("conditions").innerHTML = rows.map(([k, v]) => `<dt>${k}</dt><dd>${v}</dd>`).join("");
  }

  function renderBudget() {
    const F = D.facts;
    const body = F.alpine_stop_laps.map((lap, k) => {
      const left = D.meta.race_laps - lap;
      const more = Math.max(Math.ceil(left / F.max_stint) - 1, 0);
      const cls = k + 1 + more > F.stops_bmw ? ' class="hl"' : "";
      return `<tr${cls}><td class="num">${k + 1}</td><td class="num">${lap}</td><td class="num">${left}</td><td class="num">${more}</td><td class="num">${k + 1 + more}</td></tr>`;
    }).join("");
    document.getElementById("table-budget").innerHTML =
      `<thead><tr><th class="num">${T("ev1.stop")}</th><th class="num">${T("ev1.lap")}</th><th class="num">${T("ev1.left")}</th><th class="num">${T("ev1.min")}</th><th class="num">${T("ev1.total")}</th></tr></thead><tbody>${body}</tbody>`;
  }

  function renderPace() {
    const b = D.duel["15"];
    const rows = D.stints.filter((s) => s.car === "35").map((s) => {
      const bmw = [];
      for (let lap = s.from; lap <= s.to; lap++) if (b.clean[lap - 1]) bmw.push(b.t[lap - 1]);
      const bAvg = bmw.reduce((x, y) => x + y, 0) / bmw.length;
      const delta = bAvg - s.pace;
      return { s, bAvg, delta };
    });
    const f = (v) => `${Math.floor(v / 60)}:${(v % 60).toFixed(3).padStart(6, "0")}`;
    document.getElementById("table-pace").innerHTML =
      `<thead><tr><th>${T("ev3.stint")}</th><th>${T("ev3.driver")}</th><th>${T("ev3.laps")}</th><th class="num">${T("ev3.alpine")}</th><th class="num">${T("ev3.bmw")}</th><th class="num">${T("ev3.delta")}</th></tr></thead>
       <tbody>${rows.map(({ s, bAvg, delta }) => `<tr><td>S${s.n}</td><td>${esc(s.driver)}</td><td class="mono">${s.from}–${s.to}</td>
         <td class="num">${f(s.pace)}</td><td class="num">${f(bAvg)}</td>
         <td class="num"><span class="${delta >= 0 ? "pos-good" : "pos-bad"}">${delta >= 0 ? "+" : "−"}${Math.abs(delta).toFixed(3)}s</span></td></tr>`).join("")}</tbody>`;
  }

  /* ── What-if ── */
  let saved = null;
  function renderWhatIf() {
    const F = D.facts;
    if (saved == null) saved = F.extra_stop_fixed;
    const slider = document.getElementById("wi-slider");
    slider.value = saved;
    const projected = F.final_gap - saved;
    const pos = projected < 0 ? 1 : 1 + F.rival_gaps.filter((g) => g < projected).length;
    const state = projected < 0 ? "win" : pos <= 3 ? "podium" : "loss";
    document.getElementById("wi-value").textContent = saved.toFixed(1) + "s";
    document.getElementById("wi-pos").textContent = "P" + pos;
    document.getElementById("wi-gap").textContent = projected < 0
      ? `${(-projected).toFixed(1)}s ${T("wi.ahead")}` : `+${projected.toFixed(1)}s ${T("wi.behind")}`;
    document.getElementById("wi-verdict").textContent = T("wi." + state);
    document.querySelector(".wi-result").className = "wi-result " + state;

    // Finishing order around the projected slot
    const top = D.classification.filter((c) => c.class === "HYPERCAR" && c.car !== "35" && c.gap_s != null)
      .map((c) => ({ car: c.car, team: c.team, gap: c.gap_s }));
    top.push({ car: "35", team: "Alpine Endurance Team", gap: projected });
    top.sort((x, y) => x.gap - y.gap);
    const lead = top[0].gap;
    document.getElementById("wi-order").innerHTML = top.slice(0, 5).map((c, i) =>
      `<li class="${c.car === "35" ? "alpine" : ""}"><span class="p">P${i + 1}</span><span>#${c.car} ${esc(c.team.replace(/ Team| Racing/g, ""))}</span><span class="g">${i === 0 ? "—" : "+" + (c.gap - lead).toFixed(1)}</span></li>`).join("");
    Charts.whatif(D, F, T, saved);
  }

  /* ── Navigation ── */
  /* Highlight the nav link of the section crossing the upper third of the viewport. */
  function scrollSpy() {
    const links = [...document.querySelectorAll(".nav-links a")];
    const spots = [...document.querySelectorAll("main > section[id]")];
    const hrefFor = (id) => id === "evidence" ? "#story" : "#" + id;
    let ticking = false;
    const update = () => {
      ticking = false;
      const line = window.innerHeight * 0.33;
      let current = null;
      spots.forEach((s) => { if (s.getBoundingClientRect().top <= line) current = s.id; });
      links.forEach((a) => a.classList.toggle("active", current != null && a.getAttribute("href") === hrefFor(current)));
    };
    window.addEventListener("scroll", () => { if (!ticking) { ticking = true; requestAnimationFrame(update); } }, { passive: true });
    update();
  }

  function renderAll() {
    Charts.syncTheme();
    applyText();
    renderStats();
    renderLegend();
    Charts.timeline(document.getElementById("race-timeline"), D, T, tip);
    Charts.firstStints(D, T);
    Charts.hunt(D, T);
    Charts.swing(D.facts, T);
    renderWhatIf();
    Charts.stintHist(D.facts, T);
    renderBudget();
    Charts.gapWaterfall(D.facts, T);
    renderPace();
    renderClassification();
    renderConditions();
    Charts.bump(D, T);
    Charts.pitMap(D, T);
    Charts.pitTotal(D, T);
  }

  function bind() {
    document.querySelectorAll(".lang button").forEach((b) => b.addEventListener("click", () => {
      if (b.dataset.lang === lang) return;
      lang = b.dataset.lang; store.set("em-lang", lang);
      renderAll();
      Replay.render(T);
    }));
    document.getElementById("wi-slider").addEventListener("input", (e) => { saved = Number(e.target.value); renderWhatIf(); });
    document.getElementById("wi-reset").addEventListener("click", () => { saved = D.facts.extra_stop_fixed; renderWhatIf(); });
    document.querySelectorAll("#class-tabs button").forEach((b) => b.addEventListener("click", () => { raceClass = b.dataset.class; renderClassification(); }));
    document.addEventListener("em-theme", renderAll);
    let w = window.innerWidth;
    window.addEventListener("resize", () => {
      if (Math.abs(window.innerWidth - w) < 4) return;
      w = window.innerWidth;
      Charts.timeline(document.getElementById("race-timeline"), D, T, tip);
      Replay.buildTicks();
    });
  }

  fetch("data/race.json")
    .then((r) => r.json())
    .then((data) => {
      D = data;
      renderAll();
      bind();
      scrollSpy();
      Replay.init(D, T);
    });
})();
