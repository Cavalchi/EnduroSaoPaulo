/*
 * EnduroMetrics — race replay on the Interlagos layout.
 *
 * Car positions come from official lap + sector times. Between timing lines the
 * car moves at constant speed. On an out-lap, the extra time in sector 1 is spent
 * standing in the pit box, then the car runs the sector at its normal pace.
 */
(function () {
  const TRACK_D = "m115.55 3.2011c-21.623 0.1455-61.465 15.194-75.52 29.486-14.394 14.637-36.83 95.503-36.83 132.75 0 10.019 13.414 70.116 21.922 98.211 1.0826 3.575 6.771 24.725 12.641 47 12.319 46.75 15.103 53.181 23.938 55.291 6.6785 1.5949 8.786 0.61431 16.568-7.7051 10.114-10.812 12.866-11.418 23.293-5.1309 28.646 17.272 68.787 2.2925 77.59-28.955 38.99-138.41 57.16-211.4 54.1-217.39-5.4-10.598-42.21-17.782-62.11-12.125-11.25 3.196-14.98 7.655-69.6 83.245-21.921 30.33-21.917 30.33-39.043 29.58-20.831-0.91-27.446-8.17-31.717-34.8-5.047-31.48-2.031-38.29 12.57-28.37 13.4 9.1001 21.659 9.5851 28.977 1.6992 9.1884-9.902 7.1776-15.864-12.088-35.832-15.614-16.187-24.939-40.431-18.351-47.711 3.9257-4.3378 8.4599-1.6946 19.979 11.643 22.376 25.909 37.664 30.74 57.035 18.023 11.142-7.3148 46.242-62.898 43.508-68.898-2.93-6.43-24.08-16.568-40.79-19.555-1.8-0.321-3.84-0.466-6.07-0.4509z";
  const ROT_C = [118.39, 184.87];      // path is drawn rotated 90° around this point
  const SF_OFFSET = 0.20;              // start/finish line position along the path
  const SECTOR_END = [0.30, 0.72];     // approx. share of the lap at the end of S1 and S2
  const CARS = ["35", "15"];
  const NAMES = { "35": "Alpine #35", "15": "BMW #15" };
  const COLORS = { "35": "#FF6B35", "15": "#3B82F6" };
  const SCENARIOS = [
    { id: "s1", laps: [146, 154] },
    { id: "s2", laps: [193, 210] },
    { id: "s3", laps: [209, 216] },
  ];
  const ns = "http://www.w3.org/2000/svg";

  const median = (xs) => { const s = [...xs].sort((a, b) => a - b); return s[Math.floor(s.length / 2)]; };
  const fmtClock = (t) => {
    const h = Math.floor(t / 3600), m = Math.floor((t % 3600) / 60), s = Math.floor(t % 60);
    return `${h}:${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")}`;
  };
  const fmtLap = (s) => `${Math.floor(s / 60)}:${(s % 60).toFixed(3).padStart(6, "0")}`;

  /* Piecewise-linear (time → progress) checkpoints for one car. progress = laps completed (float). */
  function buildTrack(car) {
    const c = car.data;
    const cleanS1 = median(c.s1.filter((v, i) => c.clean[i]));
    const pts = []; const pitWindows = [];
    c.lap.forEach((lap, i) => {
      const t0 = c.el[i] - c.t[i];
      const p0 = lap - 1;
      if (c.pout[i] && c.s1[i] > cleanS1) {
        const stand = c.s1[i] - cleanS1;
        pts.push([t0, p0], [t0 + stand, p0]);
        pitWindows.push([t0 - 8, t0 + stand]);
      } else {
        pts.push([t0, p0]);
      }
      pts.push([t0 + c.s1[i], p0 + SECTOR_END[0]], [t0 + c.s1[i] + c.s2[i], p0 + SECTOR_END[1]], [c.el[i], lap]);
    });
    return { pts, pitWindows };
  }

  function interp(pts, t, a = 0, b = 1) {
    if (t <= pts[0][a]) return pts[0][b];
    let lo = 0, hi = pts.length - 1;
    if (t >= pts[hi][a]) return pts[hi][b];
    while (hi - lo > 1) { const mid = (lo + hi) >> 1; if (pts[mid][a] <= t) lo = mid; else hi = mid; }
    const [p, q] = [pts[lo], pts[hi]];
    const span = q[a] - p[a];
    return span === 0 ? q[b] : p[b] + ((t - p[a]) / span) * (q[b] - p[b]);
  }

  const Replay = {
    init(D, T) {
      this.D = D; this.T = T;
      this.cars = {};
      CARS.forEach((car) => {
        const data = D.duel[car];
        this.cars[car] = { id: car, data, idx: new Map(data.lap.map((l, i) => [l, i])) };
        Object.assign(this.cars[car], buildTrack(this.cars[car]));
      });
      this.speed = 15; this.playing = false; this.scen = SCENARIOS[0];
      this.buildSvg();
      this.bindControls();
      this.render(T);
      requestAnimationFrame((ts) => this.loop(ts));
    },

    /* Re-render text for the current language, keeping the playback state. */
    render(T) {
      this.T = T;
      const F = this.D.facts;
      const box = document.getElementById("rp-scenarios");
      box.replaceChildren(...SCENARIOS.map((s) => {
        const b = document.createElement("button");
        b.type = "button"; b.className = "scenario" + (s === this.scen ? " active" : ""); b.setAttribute("role", "tab");
        b.innerHTML = `<span class="laps">${T("rp." + s.id + ".laps")}</span><b>${T("rp." + s.id)}</b><span class="desc">${T("rp." + s.id + ".desc", F)}</span>`;
        b.addEventListener("click", () => this.setScenario(s));
        return b;
      }));
      document.getElementById("rp-cars").innerHTML = CARS.map((car) => `
        <div class="rp-car" style="--c:${COLORS[car]}">
          <div class="rp-car-head"><b>${NAMES[car]}</b><span class="rp-car-pos" id="rp-pos-${car}">P–</span></div>
          <dl>
            <dt>${T("rp.lap")}</dt><dd id="rp-lap-${car}">–</dd>
            <dt>${T("rp.driver")}</dt><dd id="rp-drv-${car}">–</dd>
            <dt>${T("rp.last")}</dt><dd id="rp-last-${car}">–</dd>
            <dt>${T("rp.state")}</dt><dd id="rp-state-${car}">–</dd>
          </dl>
        </div>`).join("");
      this.sfLabel.textContent = T("rp.sf");
      this.setScenario(this.scen, true);
    },

    buildSvg() {
      const svg = document.getElementById("rp-svg");
      svg.replaceChildren();
      const el = (tag, attrs, parent = svg) => {
        const n = document.createElementNS(ns, tag);
        for (const k in attrs) n.setAttribute(k, attrs[k]);
        parent.appendChild(n); return n;
      };
      const g = el("g", { transform: `rotate(90 ${ROT_C[0]} ${ROT_C[1]})` });
      el("path", { d: TRACK_D, fill: "none", stroke: "#1E222C", "stroke-width": 11, "stroke-linejoin": "round" }, g);
      this.path = el("path", { d: TRACK_D, fill: "none", stroke: "#3A3F4B", "stroke-width": 5, "stroke-linejoin": "round" }, g);
      this.len = this.path.getTotalLength();

      // Fit the rotated track in the viewBox
      let minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity;
      for (let i = 0; i <= 200; i++) {
        const [x, y] = this.pointAt(i / 200);
        minX = Math.min(minX, x); maxX = Math.max(maxX, x); minY = Math.min(minY, y); maxY = Math.max(maxY, y);
      }
      const pad = 24;
      svg.setAttribute("viewBox", `${minX - pad} ${minY - pad} ${maxX - minX + 2 * pad} ${maxY - minY + 2 * pad + 14}`);

      // Sector boundaries and start/finish
      const tick = (frac, color, w) => {
        const [x, y] = this.pointAt(frac); const [x2, y2] = this.pointAt(frac + 0.002);
        const ang = Math.atan2(y2 - y, x2 - x) + Math.PI / 2;
        const dx = Math.cos(ang) * 9, dy = Math.sin(ang) * 9;
        el("line", { x1: x - dx, y1: y - dy, x2: x + dx, y2: y + dy, stroke: color, "stroke-width": w, "stroke-linecap": "round" });
        return [x + dx * 1.9, y + dy * 1.9];
      };
      const [sx, sy] = tick(0, "#ECEEF2", 3);
      this.sfLabel = el("text", { x: sx, y: sy, "text-anchor": "middle", "font-size": 9, "font-weight": 600, fill: "#A3A9B5", "font-family": "Inter, sans-serif" });
      SECTOR_END.forEach((f, i) => {
        const [lx, ly] = tick(f, "#6E7582", 1.5);
        const t = el("text", { x: lx, y: ly + 3, "text-anchor": "middle", "font-size": 8, fill: "#6E7582", "font-family": "JetBrains Mono, monospace" });
        t.textContent = "S" + (i + 2);
      });

      // Trails and cars (leader drawn on top later by re-appending)
      this.nodes = {};
      CARS.forEach((car) => {
        const trail = el("polyline", { fill: "none", stroke: COLORS[car], "stroke-width": 4, "stroke-linecap": "round", "stroke-linejoin": "round", opacity: 0.35 });
        const grp = el("g", {});
        el("circle", { r: 12, fill: COLORS[car], opacity: 0.18 }, grp);
        el("circle", { r: 8, fill: COLORS[car], stroke: "#0B0C10", "stroke-width": 1.5 }, grp);
        const txt = el("text", { "text-anchor": "middle", y: 2.8, "font-size": 7.5, "font-weight": 800, fill: "#0B0C10", "font-family": "JetBrains Mono, monospace" }, grp);
        txt.textContent = car;
        const badge = el("text", { "text-anchor": "middle", y: -15, "font-size": 8, "font-weight": 800, fill: "#FBBF24", "font-family": "JetBrains Mono, monospace", opacity: 0 }, grp);
        badge.textContent = "PIT";
        this.nodes[car] = { trail, grp, badge, hist: [] };
      });
    },

    pointAt(frac) {
      const f = ((frac + SF_OFFSET) % 1 + 1) % 1;
      const p = this.path.getPointAtLength(f * this.len);
      return [ROT_C[0] - (p.y - ROT_C[1]), ROT_C[1] + (p.x - ROT_C[0])];
    },

    setScenario(s, keepTime) {
      const changed = s !== this.scen;
      this.scen = s;
      document.querySelectorAll("#rp-scenarios .scenario").forEach((b, i) => b.classList.toggle("active", SCENARIOS[i] === s));
      const [a, b] = s.laps;
      const starts = CARS.map((c) => { const car = this.cars[c]; const i = car.idx.get(a); return car.data.el[i] - car.data.t[i]; });
      const ends = CARS.map((c) => { const car = this.cars[c]; return car.data.el[car.idx.get(b)]; });
      this.t0 = Math.min(...starts); this.t1 = Math.max(...ends);
      if (changed || !keepTime || this.t == null) { this.t = this.t0; CARS.forEach((c) => (this.nodes[c].hist = [])); }
      this.buildEvents();
      this.buildTicks();
      this.update();
    },

    buildTicks() {
      const box = document.getElementById("rp-ticks");
      const lead = this.cars["35"];
      const out = [];
      const [a, b] = this.scen.laps;
      const every = Math.max(1, Math.ceil(((b - a + 1) * 40) / Math.max(box.clientWidth, 1)));
      for (let lap = a; lap <= b; lap += every) {
        const i = lead.idx.get(lap); const t = lead.data.el[i] - lead.data.t[i];
        const pct = ((t - this.t0) / (this.t1 - this.t0)) * 100;
        if (pct >= 0 && pct <= 100) out.push(`<span style="left:${pct}%">${this.T("rp.lap").charAt(0)}${lap}</span>`);
      }
      box.innerHTML = out.join("");
    },

    buildEvents() {
      const T = this.T, D = this.D, ev = [];
      const [a, b] = this.scen.laps;
      CARS.forEach((c) => {
        const car = this.cars[c], d = car.data;
        for (let lap = a; lap <= b; lap++) {
          const i = car.idx.get(lap);
          if (d.pin[i]) ev.push({ t: d.el[i] - 6, text: T("rp.ev.pitin", { car: NAMES[c] }), car: c });
          if (d.pout[i]) {
            const stop = D.pits.find((p) => p.car === c && p.lap === lap - 1);
            const win = car.pitWindows.find((w) => w[1] >= d.el[i] - d.t[i]);
            ev.push({ t: win ? win[1] : d.el[i] - d.t[i], text: T("rp.ev.pitout", { car: NAMES[c], dur: stop ? stop.dur.toFixed(1) : "–" }), car: c });
            if (i > 0 && d.drv[i] !== d.drv[i - 1]) ev.push({ t: (win ? win[1] : d.el[i] - d.t[i]) + 0.1, text: T("rp.ev.driver", { car: NAMES[c], driver: d.drv[i] }), car: c });
          }
        }
      });
      for (let lap = a; lap <= b; lap++) {
        const now = D.leaders[lap - 1], prev = D.leaders[lap - 2];
        if (now !== prev && (now === "35" || now === "15")) {
          const car = this.cars[now];
          ev.push({ t: car.data.el[car.idx.get(lap)], text: T("rp.ev.lead", { car: NAMES[now] }), car: now });
        }
      }
      ev.sort((x, y) => x.t - y.t);
      this.events = ev.filter((e) => e.t >= this.t0 - 1 && e.t <= this.t1 + 1);
      const list = document.getElementById("rp-feed");
      list.replaceChildren(...this.events.map((e) => {
        const li = document.createElement("li");
        li.innerHTML = `<span class="t">${fmtClock(e.t)}</span><span style="color:${COLORS[e.car]}">●</span><span>${e.text}</span>`;
        li.addEventListener("click", () => { this.t = Math.max(this.t0, e.t - 4); this.update(); });
        return li;
      }));
    },

    bindControls() {
      const play = document.getElementById("rp-play");
      play.addEventListener("click", () => {
        if (!this.playing && this.t >= this.t1) this.t = this.t0;
        this.playing = !this.playing;
        play.classList.toggle("playing", this.playing);
        play.setAttribute("aria-label", this.playing ? this.T("rp.pause") : this.T("rp.play"));
      });
      document.getElementById("rp-scrub").addEventListener("input", (e) => {
        this.t = this.t0 + (e.target.value / 1000) * (this.t1 - this.t0);
        CARS.forEach((c) => (this.nodes[c].hist = []));
        this.update();
      });
      document.querySelectorAll("#rp-speeds button").forEach((b) => {
        b.classList.toggle("active", Number(b.dataset.speed) === this.speed);
        b.addEventListener("click", () => {
          this.speed = Number(b.dataset.speed);
          document.querySelectorAll("#rp-speeds button").forEach((x) => x.classList.toggle("active", x === b));
        });
      });
    },

    loop(ts) {
      const dt = this.last ? Math.min((ts - this.last) / 1000, 0.1) : 0;
      this.last = ts;
      if (this.playing) {
        this.t += dt * this.speed;
        if (this.t >= this.t1) {
          this.t = this.t1; this.playing = false;
          document.getElementById("rp-play").classList.remove("playing");
        }
        this.update();
      }
      requestAnimationFrame((t) => this.loop(t));
    },

    update() {
      const t = this.t, T = this.T;
      const prog = {};
      CARS.forEach((c) => {
        const car = this.cars[c], d = car.data, n = this.nodes[c];
        const p = interp(car.pts, t);
        prog[c] = p;
        const [x, y] = this.pointAt(p % 1);
        n.grp.setAttribute("transform", `translate(${x.toFixed(2)} ${y.toFixed(2)})`);
        n.hist.push([x, y]); if (n.hist.length > 26) n.hist.shift();
        n.trail.setAttribute("points", n.hist.map((q) => q.join(",")).join(" "));

        const lap = Math.min(Math.floor(p) + 1, d.lap[d.lap.length - 1]);
        const i = car.idx.get(lap);
        const inPit = car.pitWindows.some(([a, b]) => t >= a && t <= b);
        n.badge.setAttribute("opacity", inPit ? 1 : 0);
        const done = car.idx.get(lap - 1);
        document.getElementById("rp-lap-" + c).textContent = lap;
        document.getElementById("rp-drv-" + c).textContent = d.drv[i] || "–";
        document.getElementById("rp-last-" + c).textContent = done != null ? fmtLap(d.t[done]) : "–";
        document.getElementById("rp-pos-" + c).textContent = done != null ? "P" + d.pos[done] : "P–";
        const st = document.getElementById("rp-state-" + c);
        st.textContent = inPit ? T("rp.pit") : T("rp.track");
        st.className = inPit ? "state-pit" : "";
      });

      // Draw the car further ahead on top
      const [front, back] = prog["35"] >= prog["15"] ? ["35", "15"] : ["15", "35"];
      const svg = document.getElementById("rp-svg");
      svg.appendChild(this.nodes[front].grp);

      // Interval: time for the car behind to reach the front car's current spot
      const behindAt = interp(this.cars[back].pts.map(([tt, pp]) => [pp, tt]), prog[front]);
      const interval = behindAt - t;
      const iv = document.getElementById("rp-interval");
      iv.textContent = interval > 0 && isFinite(interval) ? `#${front} ${T("rp.ahead")} +${interval.toFixed(1)}s` : "—";
      iv.style.color = COLORS[front];

      document.getElementById("rp-clock").textContent = fmtClock(t);
      document.getElementById("rp-scrub").value = ((t - this.t0) / (this.t1 - this.t0)) * 1000;

      let current = -1;
      this.events.forEach((e, k) => { if (e.t <= t) current = k; });
      document.querySelectorAll("#rp-feed li").forEach((li, k) => {
        li.classList.toggle("past", k < current);
        li.classList.toggle("current", k === current);
      });
    },
  };

  window.Replay = Replay;
})();
