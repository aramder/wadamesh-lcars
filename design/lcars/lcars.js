/*
  lcars.js: the moving parts of the wadamesh-lcars web system. Guide: design/lcars/README.md.
  Load with <script src="lcars.js" defer></script>. It wires up whatever it finds:

    .cascade             columns of numbers that rewrite themselves. Options:
                           data-cols="16"  data-rows="6"  data-widths="4 8 1 8 4"
                           data-row-colors="almond-creme orange african-violet"
    .rnd                 a numeric code that changes now and then (its length is kept)
    [data-stardate]      a year.day hh:mm:ss readout, updated every second
    svg[data-wave]       a waveform that scrolls from right to left
    .blip[data-drift]    a bracket meter blip that wanders up and down
    [data-alert-toggle]  a button that toggles red alert on the nearest .lcars
    [data-motion-toggle] a button that stops and starts all motion on the nearest .lcars

  With prefers-reduced-motion set, or data-motion="off" on the frame, everything is
  drawn once and nothing changes.

  wadamesh-lcars is an unofficial LCARS-style fan skin. LCARS and STAR TREK are
  trademarks of CBS Studios Inc.; this project is not affiliated with or endorsed by them.
*/
(() => {
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const moving = el => !still && (el.closest(".lcars") || document.body).dataset.motion !== "off";
  const digits = n => String(Math.floor(Math.random() * 10 ** n)).padStart(n, "0");
  const pick = a => a[Math.floor(Math.random() * a.length)];
  const list = s => (s || "").trim().split(/\s+/).filter(Boolean);

  // Data cascade. The narrow default is four columns of 2, 5, 3 and 6 digit numbers down the
  // window; a wide one (data-cols) gets a fixed number of rows and its own column widths.
  for (const cascade of document.querySelectorAll(".cascade")) {
    const cols = +cascade.dataset.cols || 0;
    const widths = list(cascade.dataset.widths).map(Number);
    if (!widths.length) for (let c = 0; c < (cols || 4); c++) widths.push(cols ? pick([1, 2, 2, 3, 4, 4, 4, 4, 5, 8]) : [2, 5, 3, 6][c]);
    const rows = +cascade.dataset.rows || Math.ceil(window.innerHeight / 18) + 4;
    const rowColors = list(cascade.dataset.rowColors);
    if (cols) cascade.style.setProperty("--cols", widths.length);
    const cells = [];
    for (let r = 0; r < rows; r++) for (let c = 0; c < widths.length; c++) {
      const s = document.createElement("span");
      const w = widths[c] + (r % 3 === 1 && widths[c] > 1 ? -1 : 0);
      s.textContent = digits(w);
      if (rowColors.length) s.style.setProperty("--rc", "var(--" + rowColors[r % rowColors.length] + ")");
      else if (Math.random() < .08) s.className = "cool"; else if (Math.random() < .12) s.className = "dim";
      cascade.appendChild(s); cells.push([s, w]);
    }
    setInterval(() => {
      if (!moving(cascade)) return;
      for (let i = 0; i < 9; i++) {
        const [s, w] = pick(cells);
        s.textContent = digits(w);
        s.classList.add("hot");
        setTimeout(() => s.classList.remove("hot"), 160 + Math.random() * 400);
      }
    }, 140);
  }

  // Codes that change now and then.
  const rnd = [...document.querySelectorAll(".rnd")];
  if (rnd.length) setInterval(() => {
    const e = pick(rnd);
    if (moving(e)) e.textContent = digits(e.textContent.length || 4);
  }, 900);

  // Stardate-ish clock: year, day of the year, local time. A clock is not motion: it always runs.
  const clocks = [...document.querySelectorAll("[data-stardate]")];
  const stamp = () => {
    const d = new Date();
    const day = Math.floor((d - new Date(d.getFullYear(), 0, 0)) / 864e5);
    const text = d.getFullYear() + "." + String(day).padStart(3, "0") + " " + d.toTimeString().slice(0, 8);
    for (const c of clocks) c.textContent = text;
  };
  if (clocks.length) { stamp(); setInterval(stamp, 1000); }

  // Waveforms: a sum of a few sines plus noise, in a 0..100 x 0..40 box, scrolled one step a tick.
  // data-wave="calm" keeps the amplitude low; data-wave="burst" adds spikes like a scan trace.
  for (const svg of document.querySelectorAll("svg[data-wave]")) {
    const kind = svg.dataset.wave, n = 120, ys = [];
    svg.setAttribute("viewBox", "0 0 100 40");
    svg.setAttribute("preserveAspectRatio", "none");
    svg.setAttribute("aria-hidden", "true");
    const line = document.createElementNS("http://www.w3.org/2000/svg", "polyline");
    svg.appendChild(line);
    let t = Math.random() * 100;
    const next = () => {
      t += .35;
      let y = Math.sin(t) * 5 + Math.sin(t * 2.7) * 3 + (Math.random() - .5) * 3;
      if (kind === "calm") y *= .5;
      if (kind === "burst" && Math.random() < .12) y += (Math.random() - .5) * 30;
      return 20 + Math.max(-18, Math.min(18, y));
    };
    for (let i = 0; i < n; i++) ys.push(next());
    const draw = () => line.setAttribute("points", ys.map((y, i) => (i * 100 / (n - 1)).toFixed(2) + "," + y.toFixed(2)).join(" "));
    draw();
    setInterval(() => { if (moving(svg)) { ys.shift(); ys.push(next()); draw(); } }, 90);
  }

  // Bracket meter blips that wander.
  for (const b of document.querySelectorAll(".blip[data-drift]")) {
    setInterval(() => {
      if (!moving(b)) return;
      const v = parseFloat(getComputedStyle(b).getPropertyValue("--v")) || .5;
      b.style.setProperty("--v", Math.max(.05, Math.min(.95, v + (Math.random() - .5) * .3)).toFixed(2));
    }, 1600);
  }

  // Red alert toggle.
  for (const b of document.querySelectorAll("[data-alert-toggle]")) {
    b.addEventListener("click", () => {
      const frame = b.closest(".lcars") || document.querySelector(".lcars");
      const on = frame.dataset.alert !== "red";
      if (on) frame.dataset.alert = "red"; else delete frame.dataset.alert;
      b.setAttribute("aria-pressed", String(on));
    });
  }

  // Motion toggle: data-motion="off" on the frame stops every animation, sweep and rewrite.
  for (const b of document.querySelectorAll("[data-motion-toggle]")) {
    const frame = b.closest(".lcars") || document.querySelector(".lcars");
    // The label says what a press does next: "Motion off" while things move, "Motion on"
    // once they are stopped. aria-pressed tells assistive tech that motion is off.
    const show = off => { b.setAttribute("aria-pressed", String(off)); b.textContent = off ? "Motion on" : "Motion off"; };
    show(frame.dataset.motion === "off");
    b.addEventListener("click", () => {
      const off = frame.dataset.motion !== "off";
      if (off) frame.dataset.motion = "off"; else delete frame.dataset.motion;
      show(off);
    });
  }
})();
