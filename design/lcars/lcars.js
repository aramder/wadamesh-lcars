/*
  lcars.js: the moving parts of the wadamesh-lcars web system. Guide: design/lcars/README.md.
  Load with <script src="lcars.js" defer></script>. It wires up whatever it finds:

    .cascade            fills with columns of numbers that rewrite themselves
    .rnd                a numeric code that changes now and then (its length is kept)
    [data-stardate]     a year.day hh:mm:ss readout, updated every second
    [data-alert-toggle] a button that toggles red alert on the nearest .lcars

  With prefers-reduced-motion set, everything is drawn once and nothing changes.

  wadamesh-lcars is an unofficial LCARS-style fan skin. LCARS and STAR TREK are
  trademarks of CBS Studios Inc.; this project is not affiliated with or endorsed by them.
*/
(() => {
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const digits = n => String(Math.floor(Math.random() * 10 ** n)).padStart(n, "0");

  // Data cascade: four columns of 2, 5, 3 and 6 digit numbers, every third row a digit shorter.
  for (const cascade of document.querySelectorAll(".cascade")) {
    const widths = [2, 5, 3, 6], cells = [];
    const rows = Math.ceil(window.innerHeight / 18) + 4;
    for (let r = 0; r < rows; r++) for (let c = 0; c < widths.length; c++) {
      const s = document.createElement("span");
      s.textContent = digits(widths[c] + (r % 3 === 1 ? -1 : 0));
      if (Math.random() < .08) s.className = "cool"; else if (Math.random() < .12) s.className = "dim";
      cascade.appendChild(s); cells.push([s, c]);
    }
    if (!still) setInterval(() => {
      for (let i = 0; i < 9; i++) {
        const [s, c] = cells[Math.floor(Math.random() * cells.length)];
        s.textContent = digits(widths[c]);
        s.classList.add("hot");
        setTimeout(() => s.classList.remove("hot"), 160 + Math.random() * 400);
      }
    }, 140);
  }

  // Codes that change now and then.
  const rnd = [...document.querySelectorAll(".rnd")];
  if (rnd.length && !still) setInterval(() => {
    const e = rnd[Math.floor(Math.random() * rnd.length)];
    e.textContent = digits(e.textContent.length || 4);
  }, 900);

  // Stardate-ish clock: year, day of the year, local time.
  const clocks = [...document.querySelectorAll("[data-stardate]")];
  const stamp = () => {
    const d = new Date();
    const day = Math.floor((d - new Date(d.getFullYear(), 0, 0)) / 864e5);
    const text = d.getFullYear() + "." + String(day).padStart(3, "0") + " " + d.toTimeString().slice(0, 8);
    for (const c of clocks) c.textContent = text;
  };
  if (clocks.length) { stamp(); setInterval(stamp, 1000); }

  // Red alert toggle.
  for (const b of document.querySelectorAll("[data-alert-toggle]")) {
    b.addEventListener("click", () => {
      const frame = b.closest(".lcars") || document.querySelector(".lcars");
      const on = frame.dataset.alert !== "red";
      if (on) frame.dataset.alert = "red"; else delete frame.dataset.alert;
      b.setAttribute("aria-pressed", String(on));
    });
  }
})();
