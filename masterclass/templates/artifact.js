// Masterclass artifact page behaviour: recording/study modes, reveals, font size,
// essay annotations, rewrite views, directory filters, chart tooltips.
(function () {
  const body = document.body;
  const LS = window.localStorage;
  const fsKey = "mc_fontsize";
  const modeKey = "mc_mode";
  function setFs(px) { document.documentElement.style.setProperty("--fs", px + "px"); LS.setItem(fsKey, px); }
  setFs(parseInt(LS.getItem(fsKey) || "18", 10));
  document.querySelectorAll("[data-fs]").forEach(b => b.addEventListener("click", () => {
    const cur = parseInt(LS.getItem(fsKey) || "18", 10);
    setFs(Math.max(13, Math.min(28, cur + parseInt(b.dataset.fs, 10))));
  }));

  function setMode(m) {
    body.classList.toggle("recording", m === "recording");
    document.querySelectorAll("[data-mode]").forEach(b => b.classList.toggle("on", b.dataset.mode === m));
    LS.setItem(modeKey, m);
  }
  const urlMode = new URLSearchParams(location.search).get("mode");
  setMode(urlMode || LS.getItem(modeKey) || "recording");
  document.querySelectorAll("[data-mode]").forEach(b => b.addEventListener("click", () => setMode(b.dataset.mode)));

  // section reveals
  document.querySelectorAll(".reveal-gate button").forEach(b => b.addEventListener("click", () => {
    b.closest(".sec").classList.add("shown");
  }));
  // per-item reveals (variants, critiques)
  document.querySelectorAll(".v-btn, .c-btn").forEach(b => b.addEventListener("click", () => {
    b.closest(".variant, .crit").classList.add("shown");
  }));
  const resetBtn = document.getElementById("reset-reveals");
  if (resetBtn) resetBtn.addEventListener("click", () => {
    document.querySelectorAll(".shown").forEach(e => e.classList.remove("shown"));
    document.querySelectorAll(".essay").forEach(e => e.classList.remove("annotating"));
    document.querySelectorAll(".para-row.open").forEach(e => e.classList.remove("open"));
    window.scrollTo({ top: 0 });
  });
  const allBtn = document.getElementById("reveal-all");
  if (allBtn) allBtn.addEventListener("click", () => {
    document.querySelectorAll(".sec.revealable, .variant, .crit").forEach(e => e.classList.add("shown"));
  });

  // essay annotations
  document.querySelectorAll(".essay").forEach(es => {
    const t = es.querySelector("[data-act=annotate]");
    const all = es.querySelector("[data-act=openall]");
    if (t) t.addEventListener("click", () => { es.classList.toggle("annotating"); t.classList.toggle("on"); });
    if (all) all.addEventListener("click", () => {
      es.classList.add("annotating"); if (t) t.classList.add("on");
      es.querySelectorAll(".para-row").forEach(r => r.classList.add("open"));
    });
    es.querySelectorAll(".para-row").forEach(r => {
      const open = () => { es.classList.add("annotating"); if (t) t.classList.add("on"); r.classList.toggle("open"); };
      const n = r.querySelector(".pnum.has"); if (n) n.addEventListener("click", open);
      const c = r.querySelector(".anno-closed"); if (c) c.addEventListener("click", open);
    });
  });

  // rewrite views
  document.querySelectorAll(".rw-wrap").forEach(w => {
    const tbl = w.querySelector("table.rw");
    w.querySelectorAll("[data-view]").forEach(b => b.addEventListener("click", () => {
      tbl.classList.remove("only-original", "only-revised");
      if (b.dataset.view !== "both") tbl.classList.add("only-" + b.dataset.view);
      w.querySelectorAll("[data-view]").forEach(x => x.classList.toggle("on", x === b));
    }));
    const nb = w.querySelector("[data-act=notes]");
    if (nb) nb.addEventListener("click", () => { tbl.classList.toggle("hide-notes"); nb.classList.toggle("on"); });
  });

  // directories
  document.querySelectorAll(".directory").forEach(d => {
    const q = d.querySelector("input.dq");
    const sels = d.querySelectorAll("select.df");
    const entries = d.querySelectorAll(".dir-entry");
    const cnt = d.querySelector(".dir-count");
    function apply() {
      const term = (q.value || "").toLowerCase();
      let shown = 0;
      entries.forEach(e => {
        let ok = !term || e.textContent.toLowerCase().includes(term);
        sels.forEach(s => { if (s.value && e.dataset[s.dataset.field] !== s.value) ok = false; });
        e.style.display = ok ? "" : "none"; if (ok) shown++;
      });
      cnt.textContent = shown + " of " + entries.length + " shown";
    }
    q.addEventListener("input", apply); sels.forEach(s => s.addEventListener("change", apply)); apply();
  });

  // chart tooltips
  const tip = document.createElement("div"); tip.className = "tip"; document.body.appendChild(tip);
  tip.parentElement.classList.add("chart");
  document.querySelectorAll("[data-tip]").forEach(el => {
    el.addEventListener("mousemove", ev => { tip.textContent = el.dataset.tip; tip.style.opacity = 1;
      tip.style.left = (ev.clientX + 12) + "px"; tip.style.top = (ev.clientY + 12) + "px"; });
    el.addEventListener("mouseleave", () => { tip.style.opacity = 0; });
  });
})();
