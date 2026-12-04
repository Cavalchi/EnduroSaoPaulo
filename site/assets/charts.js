/*
 * EnduroMetrics — chart builders (ECharts + one hand-drawn SVG timeline).
 */
(function () {
  const C = {
    alpine: "#3D7BFF", bmw: "#5EB8FF", other: "#3A3F4B", otherLine: "#4B5160",
    good: "#2DD4BF", bad: "#F43F5E", gold: "#FACC15",
    text: "#ECEEF2", text2: "#A3A9B5", muted: "#6E7582", line: "rgba(255,255,255,0.07)",
    lineStrong: "rgba(255,255,255,0.14)", surface2: "#1A1D26",
    alpine2: "#2A5FD6", bmw2: "#3B97E3", onAlpine: "#FFFFFF", onBmw: "#0A1E3C",
    bg: "#0B0C10", dim: "#343945", wash: "rgba(255,255,255,0.035)", tipBg: "#1F2230", shadow: "0 10px 30px rgba(0,0,0,.4)",
  };
  /* Pull the palette from the CSS tokens so the charts follow the light/dark theme. */
  const VARS = { alpine: "--alpine", bmw: "--bmw", alpine2: "--alpine-2", bmw2: "--bmw-2", onAlpine: "--on-alpine", onBmw: "--on-bmw", other: "--other", otherLine: "--other-line", good: "--good", bad: "--bad", gold: "--gold",
    text: "--text", text2: "--text-2", muted: "--muted", line: "--line", lineStrong: "--line-strong", surface2: "--surface-2",
    bg: "--bg", dim: "--dim", wash: "--wash", tipBg: "--tip-bg", shadow: "--shadow" };
  function syncTheme() {
    const cs = getComputedStyle(document.documentElement);
    for (const k in VARS) { const v = cs.getPropertyValue(VARS[k]).trim(); if (v) C[k] = v; }
    axisCommon.axisLine.lineStyle.color = C.lineStrong;
    axisCommon.axisLabel.color = C.muted;
    axisCommon.splitLine.lineStyle.color = C.line;
    axisCommon.nameTextStyle.color = C.muted;
    Object.assign(tooltipBase, { backgroundColor: C.tipBg, borderColor: C.lineStrong, extraCssText: "border-radius:8px;box-shadow:" + C.shadow });
    tooltipBase.textStyle.color = C.text;
  }
  const MONO = "JetBrains Mono, ui-monospace, monospace";
  const FONT = "Inter, system-ui, sans-serif";
  /* "#RRGGBB" + opacity → rgba(), for ECharts gradients */
  const alpha = (hex, a) => { const n = parseInt(hex.slice(1), 16); return `rgba(${n >> 16},${(n >> 8) & 255},${n & 255},${a})`; };
  const carColor = (car) => car === "35" ? C.alpine : car === "15" ? C.bmw : C.otherLine;

  const registry = new Map();

  function mount(id, option) {
    const el = document.getElementById(id);
    if (!el) return null;
    let chart = registry.get(id);
    if (!chart) {
      chart = echarts.init(el, null, { renderer: "svg" });
      registry.set(id, chart);
    }
    chart.setOption(option, true);
    return chart;
  }
  window.addEventListener("resize", () => registry.forEach((c) => c.resize()));

  const axisCommon = {
    axisLine: { lineStyle: { color: C.lineStrong } },
    axisTick: { show: false },
    axisLabel: { color: C.muted, fontFamily: MONO, fontSize: 11 },
    splitLine: { lineStyle: { color: C.line } },
    nameTextStyle: { color: C.muted, fontFamily: FONT, fontSize: 11 },
  };
  const tooltipBase = {
    backgroundColor: C.tipBg, borderColor: C.lineStrong, borderWidth: 1,
    textStyle: { color: C.text, fontFamily: FONT, fontSize: 12 }, extraCssText: "border-radius:8px;box-shadow:0 10px 30px rgba(0,0,0,.4)",
  };
  const base = (extra) => Object.assign({
    backgroundColor: "transparent", animationDuration: 600,
    textStyle: { fontFamily: FONT, color: C.text2 },
    grid: { left: 48, right: 16, top: 16, bottom: 36, containLabel: false },
    tooltip: Object.assign({ trigger: "axis" }, tooltipBase),
  }, extra);

  /* Floating-bar waterfall via a custom series. steps: [{label, from, to, color, text}] */
  function waterfall(id, steps, yName, yMin, yMax) {
    return mount(id, base({
      grid: { left: 52, right: 12, top: 28, bottom: 56 },
      tooltip: Object.assign({ trigger: "item", formatter: (p) => `<b>${steps[p.dataIndex].label}</b><br>${steps[p.dataIndex].text}` }, tooltipBase),
      xAxis: Object.assign({}, axisCommon, {
        type: "category", data: steps.map((s) => s.label),
        axisLabel: { color: C.text2, fontFamily: FONT, fontSize: 11, interval: 0, width: 90, overflow: "break", lineHeight: 14 },
      }),
      yAxis: Object.assign({}, axisCommon, { type: "value", name: yName, min: yMin, max: yMax, nameGap: 12 }),
      series: [{
        type: "custom",
        data: steps.map((s, i) => [i, s.from, s.to]),
        renderItem: (params, api) => {
          const i = api.value(0);
          const a = api.coord([i, api.value(1)]);
          const b = api.coord([i, api.value(2)]);
          const w = api.size([1, 0])[0] * 0.56;
          const top = Math.min(a[1], b[1]);
          const h = Math.max(Math.abs(a[1] - b[1]), 2);
          const s = steps[i];
          const children = [{
            type: "rect", shape: { x: a[0] - w / 2, y: top, width: w, height: h, r: 3 },
            style: { fill: s.color },
          }, {
            type: "text", style: {
              text: s.text, x: a[0], y: top - 6, textAlign: "center", textVerticalAlign: "bottom",
              fill: C.text, font: `600 11px ${MONO}`,
            },
          }];
          if (i < steps.length - 1) {
            const n = api.coord([i + 1, s.to]);
            children.push({ type: "line", shape: { x1: a[0] + w / 2, y1: b[1], x2: n[0] - w / 2, y2: b[1] },
              style: { stroke: C.muted, lineDash: [3, 3] } });
          }
          return { type: "group", children };
        },
      }, {
        type: "line", data: [], markLine: { silent: true, symbol: "none", lineStyle: { color: C.lineStrong }, data: [{ yAxis: 0 }], label: { show: false } },
      }],
    }));
  }

  const Charts = {
    C, carColor,

    firstStints(D, T) {
      const hyper = new Set(D.classification.filter((c) => c.class === "HYPERCAR").map((c) => c.car));
      const rows = D.stints.filter((s) => s.n === 1 && hyper.has(s.car)).sort((a, b) => a.laps - b.laps);
      return mount("chart-first-stints", base({
        grid: { left: 56, right: 40, top: 8, bottom: 30 },
        tooltip: Object.assign({ trigger: "item", formatter: (p) => `<b>#${rows[p.dataIndex].car}</b> · ${rows[p.dataIndex].laps} ${T("race.laps").toLowerCase()}` }, tooltipBase),
        xAxis: Object.assign({}, axisCommon, { type: "value", min: 0, max: 50 }),
        yAxis: Object.assign({}, axisCommon, { type: "category", data: rows.map((r) => "#" + r.car),
          axisLabel: { color: C.text2, fontFamily: MONO, fontSize: 11 } }),
        series: [{
          type: "bar", barWidth: "62%",
          data: rows.map((r) => ({ value: r.laps, itemStyle: { color: r.car === "35" ? C.alpine : r.car === "15" ? C.bmw : C.other, borderRadius: [0, 3, 3, 0] } })),
          label: { show: true, position: "right", color: C.text2, fontFamily: MONO, fontSize: 11 },
        }],
      }));
    },

    hunt(D, T) {
      const laps = D.duel["35"].lap;
      const pts = [];
      laps.forEach((lap, i) => { if (lap >= 128 && lap <= 152) pts.push([lap, -D.duel.gap[i]]); });
      return mount("chart-hunt", base({
        grid: { left: 44, right: 20, top: 24, bottom: 36 },
        tooltip: Object.assign({ trigger: "axis", formatter: (p) => `${T("tl.tip.lap")} ${p[0].value[0]}<br><b style="font-family:${MONO}">${p[0].value[1].toFixed(2)}s</b>` }, tooltipBase),
        xAxis: Object.assign({}, axisCommon, { type: "value", min: 128, max: 152, interval: 4, splitLine: { show: false } }),
        yAxis: Object.assign({}, axisCommon, { type: "value", min: 0, max: 6 }),
        series: [{
          type: "line", data: pts, showSymbol: false, smooth: 0.2,
          lineStyle: { color: C.alpine, width: 3 },
          areaStyle: { color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [{ offset: 0, color: alpha(C.alpine, 0.35) }, { offset: 1, color: alpha(C.alpine, 0) }]) },
          markPoint: {
            symbol: "circle", symbolSize: 9, itemStyle: { color: C.alpine, borderColor: C.bg, borderWidth: 2 },
            label: { show: true, position: "top", color: C.text, fontFamily: MONO, fontSize: 12, fontWeight: 700, formatter: (p) => p.value.toFixed(2) + "s", distance: 8 },
            data: [{ coord: pts[2], value: pts[2][1] }, { coord: pts[pts.length - 1], value: pts[pts.length - 1][1] }],
          },
        }],
      }));
    },

    swing(F, T) {
      const lb = F.lead_before_stop5, a = F.stop5_alpine, b = F.stop5_bmw, tr = F.stop5_on_track, la = F.lead_210;
      const x1 = lb - a, x2 = x1 + b;
      return waterfall("chart-swing", [
        { label: T("c3.wf.before"), from: 0, to: lb, color: C.alpine, text: `+${lb.toFixed(1)}s` },
        { label: T("c3.wf.a"), from: lb, to: x1, color: C.bad, text: `−${a.toFixed(1)}s` },
        { label: T("c3.wf.b"), from: x1, to: x2, color: C.good, text: `+${b.toFixed(1)}s` },
        { label: T("c3.wf.track"), from: x2, to: x2 + tr, color: C.good, text: `${tr >= 0 ? "+" : "−"}${Math.abs(tr).toFixed(1)}s` },
        { label: T("c3.wf.after"), from: 0, to: la, color: C.alpine, text: `+${la.toFixed(1)}s` },
      ], "s", -80, 30);
    },

    gapWaterfall(F, T) {
      // Exact split of Alpine − BMW: pace + pit cycles + FCY + lap 1/other = final gap
      const s1 = F.gap_pace, s2 = F.gap_pits, s3 = F.gap_fcy + F.gap_rest, tot = F.final_gap;
      const fmt = (v) => `${v >= 0 ? "+" : "−"}${Math.abs(v).toFixed(1)}s`;
      return waterfall("chart-gap-waterfall", [
        { label: T("ev2.stops"), from: 0, to: s1, color: C.bad, text: fmt(s1) },
        { label: T("ev2.extra"), from: s1, to: s1 + s2, color: C.bad, text: fmt(s2) },
        { label: T("ev2.track"), from: s1 + s2, to: s1 + s2 + s3, color: C.good, text: fmt(s3) },
        { label: T("ev2.total"), from: 0, to: tot, color: C.alpine, text: fmt(tot) },
      ], "s", 0, 90);
    },

    stintHist(F, T) {
      const counts = {};
      F.mid_stint_lengths.forEach((l) => { counts[l] = (counts[l] || 0) + 1; });
      const xs = []; for (let l = 5; l <= 45; l++) xs.push(l);
      return mount("chart-stint-hist", base({
        grid: { left: 32, right: 12, top: 28, bottom: 28 },
        tooltip: Object.assign({ trigger: "item", formatter: (p) => `${p.name} ${T("race.laps").toLowerCase()} · <b>${p.value}</b>` }, tooltipBase),
        xAxis: Object.assign({}, axisCommon, { type: "category", data: xs, axisLabel: { color: C.muted, fontFamily: MONO, fontSize: 10, interval: 4 } }),
        yAxis: Object.assign({}, axisCommon, { type: "value", minInterval: 5 }),
        series: [{
          type: "bar", barWidth: "70%",
          data: xs.map((l) => ({
            value: counts[l] || 0,
            itemStyle: { color: l === F.max_stint ? C.gold : C.other, borderRadius: [2, 2, 0, 0] },
            label: { show: l === F.max_stint, position: "top", color: C.gold, fontFamily: MONO, fontSize: 11, fontWeight: 700, formatter: `max ${F.max_stint}` },
          })),
        }],
      }));
    },

    whatif(D, F, T, saved) {
      const lapsA = D.duel["35"].lap;
      const pts = []; const proj = [];
      lapsA.forEach((lap, i) => {
        if (lap < 210) return;
        const g = D.duel.gap[i];
        pts.push([lap, g]);
        // The in-lap already carries part of the stop: bridge 212 → 214 for the projection
        if (lap !== 213) proj.push([lap, lap > 213 ? g - saved : g]);
      });
      return mount("chart-whatif", base({
        grid: { left: 44, right: 16, top: 36, bottom: 36 },
        legend: { top: 0, right: 0, textStyle: { color: C.text2, fontSize: 12 }, itemWidth: 16, itemHeight: 3, icon: "rect" },
        tooltip: Object.assign({ trigger: "axis", valueFormatter: (v) => (v >= 0 ? "+" : "") + v.toFixed(1) + "s" }, tooltipBase),
        xAxis: Object.assign({}, axisCommon, { type: "value", min: 210, max: 242, interval: 4, splitLine: { show: false } }),
        yAxis: Object.assign({}, axisCommon, { type: "value", min: -60, max: 90 }),
        series: [
          { name: T("wi.actual"), type: "line", data: pts, showSymbol: false, lineStyle: { color: C.bad, width: 2.5 }, itemStyle: { color: C.bad },
            markLine: { silent: true, symbol: "none", lineStyle: { color: C.lineStrong }, label: { show: false }, data: [{ yAxis: 0 }] },
            markArea: { silent: true, itemStyle: { color: C.wash }, data: [[{ xAxis: 213 }, { xAxis: 214 }]] } },
          { name: T("wi.projected"), type: "line", data: proj, showSymbol: false, lineStyle: { color: C.good, width: 2.5, type: "dashed" }, itemStyle: { color: C.good } },
        ],
      }));
    },

    bump(D, T) {
      const hyper = D.classification.filter((c) => c.class === "HYPERCAR");
      const order = new Map(hyper.map((c) => [c.car, c.pos]));
      const hours = [1, 2, 3, 4, 5, 6];
      const series = hyper.map((car) => {
        const hi = car.car === "35" || car.car === "15";
        const data = hours.map((h) => {
          const row = D.hourly.find((r) => r.h === h && r.car === car.car);
          return row ? row.pos : null;
        });
        return {
          name: "#" + car.car, type: "line", data, z: hi ? 10 : 2, smooth: 0.25,
          symbol: "circle", symbolSize: hi ? 9 : 5,
          lineStyle: { width: hi ? 3.5 : 1.5, color: hi ? carColor(car.car) : C.dim },
          itemStyle: { color: hi ? carColor(car.car) : C.otherLine },
          emphasis: { focus: "series", lineStyle: { width: 3.5, color: C.text }, itemStyle: { color: C.text } },
          endLabel: { show: true, formatter: "#" + car.car, color: hi ? carColor(car.car) : C.muted, fontFamily: MONO, fontSize: 11, fontWeight: hi ? 700 : 400 },
        };
      });
      return mount("chart-bump", base({
        grid: { left: 36, right: 52, top: 16, bottom: 36 },
        tooltip: Object.assign({ trigger: "item", formatter: (p) => `<b>${p.seriesName}</b> · ${T("race.hour")} ${p.dataIndex + 1}: P${p.value}` }, tooltipBase),
        xAxis: Object.assign({}, axisCommon, { type: "category", data: hours.map((h) => h + "h"), boundaryGap: false, splitLine: { show: true, lineStyle: { color: C.line } } }),
        yAxis: Object.assign({}, axisCommon, { type: "value", inverse: true, min: 1, max: order.size, interval: 1, axisLabel: { color: C.muted, fontFamily: MONO, fontSize: 10, formatter: "P{value}" }, splitLine: { show: false } }),
        series,
      }));
    },

    pitMap(D, T) {
      const hyper = D.classification.filter((c) => c.class === "HYPERCAR").sort((a, b) => b.pos - a.pos);
      const cars = hyper.map((c) => c.car);
      const idx = new Map(cars.map((c, i) => [c, i]));
      const pits = D.pits.filter((p) => idx.has(p.car) && p.lap);
      const size = (d) => Math.max(6, Math.min(26, Math.sqrt(d) * 2.2));
      const mk = (car) => pits.filter((p) => p.car === car);
      const serie = (name, list, color) => ({
        name, type: "scatter", data: list.map((p) => ({ value: [p.lap, idx.get(p.car)], p })),
        symbolSize: (v, prm) => size(prm.data.p.dur),
        itemStyle: { color, opacity: 0.9, borderColor: C.bg, borderWidth: 1 },
      });
      const others = pits.filter((p) => p.car !== "35" && p.car !== "15");
      return mount("chart-pit-map", base({
        grid: { left: 60, right: 20, top: 16, bottom: 40 },
        tooltip: Object.assign({ trigger: "item", formatter: (prm) => {
          const p = prm.data.p;
          return `<b>#${p.car}</b> · ${T("st.tip.stop")} ${p.n}<br>${T("st.tip.lap")} ${p.lap}<br>${T("st.tip.dur")}: <b style="font-family:${MONO}">${p.dur.toFixed(1)}s</b>${p.change ? "<br>" + T("st.tip.change") + ": " + p.dout : ""}`;
        } }, tooltipBase),
        xAxis: Object.assign({}, axisCommon, { type: "value", min: 0, max: 242, interval: 20, name: T("tl.tip.lap"), nameLocation: "middle", nameGap: 26 }),
        yAxis: Object.assign({}, axisCommon, { type: "category", data: hyper.map((c) => `P${c.pos}  #${c.car}`), axisLabel: {
          color: C.text2, fontFamily: MONO, fontSize: 11,
          rich: {},
          formatter: (v) => v,
        }, splitLine: { show: true, lineStyle: { color: C.line } } }),
        series: [serie("other", others, C.otherLine), serie("#15", mk("15"), C.bmw), serie("#35", mk("35"), C.alpine)],
      }));
    },

    pitTotal(D, T) {
      const hyper = D.classification.filter((c) => c.class === "HYPERCAR").sort((a, b) => a.pit_time - b.pit_time);
      const cap = 520;
      return mount("chart-pit-total", base({
        grid: { left: 56, right: 72, top: 8, bottom: 30 },
        tooltip: Object.assign({ trigger: "item", formatter: (p) => {
          const c = hyper[p.dataIndex];
          return `<b>#${c.car}</b> ${c.team}<br>${c.stops} ${T("race.stops").toLowerCase()} · <b style="font-family:${MONO}">${c.pit_time.toFixed(1)}s</b>`;
        } }, tooltipBase),
        xAxis: Object.assign({}, axisCommon, { type: "value", min: 300, max: cap, axisLabel: { color: C.muted, fontFamily: MONO, fontSize: 11, formatter: "{value}s" } }),
        yAxis: Object.assign({}, axisCommon, { type: "category", inverse: true, data: hyper.map((c) => "#" + c.car), axisLabel: { color: C.text2, fontFamily: MONO, fontSize: 11 } }),
        series: [{
          type: "bar", barWidth: "64%",
          data: hyper.map((c) => ({ value: Math.min(c.pit_time, cap), itemStyle: { color: c.car === "35" ? C.alpine : c.car === "15" ? C.bmw : C.other, borderRadius: [0, 3, 3, 0] } })),
          label: { show: true, position: "right", color: C.text2, fontFamily: MONO, fontSize: 11,
            formatter: (p) => { const c = hyper[p.dataIndex]; return `${c.pit_time > cap ? "›" : ""}${c.pit_time.toFixed(0)}s · ${c.stops}`; } },
        }],
      }));
    },

    /* Hand-drawn race timeline: chapters, leader ribbon, stint bars for #35 and #15. */
    timeline(el, D, T, tip) {
      const F = D.facts;
      const W = Math.max(el.clientWidth, 320);
      const compact = W < 640;
      const L = compact ? 58 : 92, R = 8;
      const N = D.meta.race_laps;
      const x = (lap) => L + (lap / N) * (W - L - R);
      const rows = { ch: 4, lead: 44, a: 88, b: 128, axis: 178 };
      const rowH = { lead: 18, bar: 24 };
      const H = rows.axis + 30;
      const fs = compact ? 10 : 12;
      const ns = "http://www.w3.org/2000/svg";
      const svg = document.createElementNS(ns, "svg");
      svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
      svg.setAttribute("width", W); svg.setAttribute("height", H);
      const add = (tag, attrs, text) => {
        const n = document.createElementNS(ns, tag);
        for (const k in attrs) n.setAttribute(k, attrs[k]);
        if (text != null) n.textContent = text;
        svg.appendChild(n); return n;
      };

      // Chapter brackets
      const chapters = [[0, 130, 1], [130, 153, 2], [153, 210, 3], [210, 242, 4]];
      chapters.forEach(([a, b, n]) => {
        add("rect", { x: x(a) + 1, y: rows.ch, width: x(b) - x(a) - 2, height: 26, rx: 5, fill: C.wash, stroke: C.line });
        const label = compact && b - a < 70 ? String(n) : `${n} · ${T("ch." + n)}`;
        add("text", { x: (x(a) + x(b)) / 2, y: rows.ch + 17, "text-anchor": "middle", "font-size": fs, "font-weight": 600, fill: C.text2 }, label);
      });

      // Row labels
      const label = (y, t, color) => add("text", { x: 0, y, "font-size": fs, "font-weight": 600, fill: color || C.text2 }, t);
      label(rows.lead + 13, T("tl.leader"));
      label(rows.a + 16, compact ? "#35" : T("tl.alpine"), C.alpine);
      label(rows.b + 16, compact ? "#15" : T("tl.bmw"), C.bmw);

      // Leader ribbon (merge consecutive laps)
      let start = 0;
      for (let i = 1; i <= D.leaders.length; i++) {
        if (i === D.leaders.length || D.leaders[i] !== D.leaders[start]) {
          const car = D.leaders[start];
          add("rect", { x: x(start), y: rows.lead, width: Math.max(x(i) - x(start), 1), height: rowH.lead, fill: car === "35" ? C.alpine : car === "15" ? C.bmw : C.other });
          start = i;
        }
      }

      // Stint bars
      const stintRow = (car, y, fills, ink) => {
        D.stints.filter((s) => s.car === car).forEach((s, k) => {
          const x0 = x(s.from - 1), x1 = x(s.to);
          add("rect", { x: x0 + 1, y, width: Math.max(x1 - x0 - 2, 1), height: rowH.bar, rx: 3, fill: fills[k % 2] });
          if (x1 - x0 > 18) add("text", { x: (x0 + x1) / 2, y: y + 16, "text-anchor": "middle", "font-size": fs - 1, "font-family": MONO, "font-weight": 700, fill: ink }, s.laps);
        });
      };
      stintRow("35", rows.a, [C.alpine, C.alpine2], C.onAlpine);
      stintRow("15", rows.b, [C.bmw, C.bmw2], C.onBmw);

      // Callouts on the two stops that matter
      [[F.first_stop_lap, "L" + F.first_stop_lap], [F.alpine_stop_laps[5], "L" + F.alpine_stop_laps[5]]].forEach(([lap, t]) => {
        add("line", { x1: x(lap), x2: x(lap), y1: rows.a - 6, y2: rows.a + rowH.bar + 4, stroke: C.gold, "stroke-width": 2 });
        add("text", { x: x(lap), y: rows.a - 10, "text-anchor": "middle", "font-size": fs - 1, "font-family": MONO, "font-weight": 700, fill: C.gold }, t);
      });

      // Axis: laps and hours
      add("line", { x1: L, x2: W - R, y1: rows.axis, y2: rows.axis, stroke: C.lineStrong });
      const step = compact ? 60 : 20;
      for (let lap = 0; lap <= N; lap += step) {
        add("line", { x1: x(lap), x2: x(lap), y1: rows.axis, y2: rows.axis + 4, stroke: C.muted });
        add("text", { x: x(lap), y: rows.axis + 17, "text-anchor": "middle", "font-size": fs - 1, "font-family": MONO, fill: C.muted }, lap);
      }
      add("text", { x: 0, y: rows.axis + 17, "font-size": fs - 1, fill: C.muted }, T("tl.tip.lap"));
      // Hour marks from the leader's lap count at each hour
      for (let h = 1; h <= 5; h++) {
        const laps = Math.max(...D.hourly.filter((r) => r.h === h).map((r) => r.laps));
        add("line", { x1: x(laps), x2: x(laps), y1: rows.lead - 4, y2: rows.b + rowH.bar + 4, stroke: C.lineStrong, "stroke-dasharray": "2 3" });
        add("text", { x: x(laps) + 3, y: rows.b + rowH.bar + 13, "font-size": fs - 2, "font-family": MONO, fill: C.muted }, h + "h");
      }

      // Hover
      const cursor = add("line", { class: "tl-hover", x1: 0, x2: 0, y1: rows.lead - 4, y2: rows.b + rowH.bar + 4, stroke: C.text, "stroke-width": 1, opacity: 0 });
      const hit = add("rect", { x: L, y: 0, width: W - L - R, height: H, fill: "transparent", style: "cursor:crosshair" });
      const a = D.duel["35"];
      const move = (ev) => {
        const r = svg.getBoundingClientRect();
        const px = ((ev.touches ? ev.touches[0].clientX : ev.clientX) - r.left) * (W / r.width);
        const lap = Math.min(N, Math.max(1, Math.ceil(((px - L) / (W - L - R)) * N)));
        cursor.setAttribute("x1", x(lap - 0.5)); cursor.setAttribute("x2", x(lap - 0.5)); cursor.setAttribute("opacity", 0.8);
        const i = lap - 1;
        const leader = D.leaders[i];
        const g = D.duel.gap[i];
        const pit = a.pin[i] || a.pout[i];
        const gapTxt = pit ? `#35 ${T("tl.tip.pit")}` : `${Math.abs(g).toFixed(1)}s ${g <= 0 ? T("tl.tip.ahead") : T("tl.tip.behind")}`;
        tip.show(ev, `<div class="tt-title">${T("tl.tip.lap")} ${lap}</div>
          <div class="tt-row"><span>${T("tl.tip.leader")}</span><b style="color:${carColor(leader)}">#${leader}</b></div>
          <div class="tt-row"><span>${T("tl.tip.gap")}</span><b>${gapTxt}</b></div>`);
      };
      hit.addEventListener("mousemove", move);
      hit.addEventListener("touchstart", move, { passive: true });
      hit.addEventListener("touchmove", move, { passive: true });
      const leave = () => { cursor.setAttribute("opacity", 0); tip.hide(); };
      hit.addEventListener("mouseleave", leave);
      hit.addEventListener("touchend", leave);

      el.replaceChildren(svg);
    },
  };

  Charts.syncTheme = syncTheme;
  window.Charts = Charts;
})();
