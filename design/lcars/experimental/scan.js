/*
  EXPERIMENTAL. scan.js: draws the mesh scan view into .scan-map. Load after lcars.js.
  Not for user-facing pages until it has been tuned for usability.

  The map is made up: a field of angled traces (runs that go across, then up at a slant),
  white nodes on some of their corners, an orange route through the nodes, and a target
  that hops along the route. A mesh view would feed real nodes and paths in instead.

  It honors prefers-reduced-motion and data-motion="off": the map is drawn once, the
  target stays on the first node and the counter stops.
*/
(() => {
  const map = document.querySelector(".scan-map");
  if (!map) return;
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const frame = map.closest(".lcars");
  const moving = () => !still && frame.dataset.motion !== "off";
  const NS = "http://www.w3.org/2000/svg";
  const W = 1000, H = 560, SLANT = 0.55;   // a diagonal moves SLANT across for every 1 up
  const rand = (a, b) => a + Math.random() * (b - a);
  const pick = a => a[Math.floor(Math.random() * a.length)];
  const el = (name, attrs, parent) => {
    const e = document.createElementNS(NS, name);
    for (const k in attrs) e.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(e);
    return e;
  };

  const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, preserveAspectRatio: "xMidYMid slice", "aria-hidden": "true" }, map);
  const tones = ["african-violet", "lilac", "lilac", "dusty-mauve", "dirty-mauve", "true-mauve"];

  // Traces: alternate flat runs and slanted climbs, often in bundles of parallel lines.
  const corners = [];
  for (let i = 0; i < 26; i++) {
    let x = rand(-200, W), y = rand(H * .2, H + 60);
    const pts = [[x, y]];
    for (let k = 0; k < 5; k++) {
      if (k % 2 === 0) x += rand(60, 320); else { const up = rand(40, 220); x += up * SLANT; y -= up; }
      pts.push([x, y]);
    }
    const color = `var(--${pick(tones)})`, width = pick([2, 3, 4, 6, 9, 14]);
    const copies = Math.random() < .5 ? Math.floor(rand(2, 5)) : 1, step = width + rand(4, 10);
    for (let c = 0; c < copies; c++) {
      const d = pts.map(([px, py]) => `${(px + c * step * .35).toFixed(1)},${(py + c * step).toFixed(1)}`).join(" ");
      const t = el("polyline", { class: "trace", points: d, "stroke-width": width, opacity: c ? .8 : 1 }, svg);
      t.style.stroke = color;   // var() works in style, not in a presentation attribute
    }
    for (const p of pts.slice(1, -1)) if (p[0] > 60 && p[0] < W - 60 && p[1] > 50 && p[1] < H - 50) corners.push(p);
  }

  // Nodes on a few corners, spread out, then a route through them in order across the map.
  const nodes = [];
  for (const p of corners.sort(() => Math.random() - .5)) {
    if (nodes.length >= 9) break;
    if (nodes.every(n => Math.hypot(n[0] - p[0], n[1] - p[1]) > 120)) nodes.push(p);
  }
  nodes.sort((a, b) => a[0] - b[0]);
  // The route visits nodes left to right, keeping only the ones it can reach on the traces'
  // own slant; the rest stay on the map as unvisited nodes.
  const stops = [nodes[0]];
  for (const p of nodes.slice(1)) {
    const last = stops[stops.length - 1];
    if (p[0] - last[0] > Math.abs(p[1] - last[1]) * SLANT + 40) stops.push(p);
  }
  // Each leg climbs or drops on the slant first, then runs flat, as the traces do.
  let route = [stops[0]];
  for (let i = 1; i < stops.length; i++) {
    const [x1, y1] = stops[i - 1], [x2, y2] = stops[i];
    route.push([x1 + Math.abs(y2 - y1) * SLANT, y2], [x2, y2]);
  }
  el("polyline", { class: "route", points: route.map(p => p.join(",")).join(" ") }, svg);
  el("polyline", { class: "route alt", points: route.map(([x, y]) => `${x + 14},${y + 14}`).join(" ") }, svg);
  const dots = nodes.map(([x, y]) => el("ellipse", { class: "node", cx: x, cy: y, rx: 11, ry: 8 }, svg));

  // The target: crosshairs across the whole map and a [ ] bracket around the node.
  const target = el("g", { class: "target" }, svg);
  el("line", { class: "cross", x1: -W, y1: 0, x2: W * 2, y2: 0 }, target);
  el("line", { class: "cross", x1: 0, y1: -H, x2: 0, y2: H * 2 }, target);
  el("path", { class: "brk", d: "M -38 -26 L -54 -26 L -54 26 L -38 26 M 38 -26 L 54 -26 L 54 26 L 38 26" }, target);

  const readout = map.querySelector(".scan-node");
  let at = 0;
  const aim = i => {
    const [x, y] = stops[i];
    target.style.transform = `translate(${x}px, ${y}px)`;
    dots.forEach((d, n) => d.classList.toggle("hot", nodes[n] === stops[i]));
    if (readout) readout.innerHTML = `Node <b>${String(i + 1).padStart(2, "0")}</b> · hop <b>${i}</b><br>${(x * 7.3 + 1000).toFixed(0)} · ${(y * 11.1 + 2000).toFixed(0)}`;
  };
  aim(0);
  setInterval(() => { if (moving()) { at = (at + 1) % stops.length; aim(at); } }, 2400);

  // Counter bottom right, and rail blocks that swap colors now and then.
  const counter = map.querySelector("[data-scan-counter]");
  let n = 4077526;
  if (counter) setInterval(() => { if (moving()) { n += Math.floor(rand(-900, 1400)); counter.textContent = n; } }, 160);
  const blocks = [...frame.querySelectorAll(".rail > div, .stack > .cap")];
  const swap = ["red", "orange", "butterscotch", "bluey", "african-violet", "true-mauve", "almond"];
  setInterval(() => { if (moving() && blocks.length) pick(blocks).style.setProperty("--c", `var(--${pick(swap)})`); }, 1800);
})();
