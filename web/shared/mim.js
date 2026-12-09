/* Math in Motion: shared widget kit (no dependencies).
   Plot      high-DPI canvas plot with data coordinates
   slider    bind <input type=range> + <output>
   fft       in-place radix-2 FFT
   biquadMag magnitude response of an RBJ biquad (matches Web Audio's BiquadFilterNode)
   audio     one AudioContext, one sound at a time, a safety limiter
*/
(function () {
  "use strict";
  const TAU = Math.PI * 2;
  const css = (name) => getComputedStyle(document.documentElement).getPropertyValue(name).trim();
  const C = {};
  ["signal", "probe", "pos", "neg", "violet", "trace", "scope", "scope-ink", "scope-dim", "scope-grid"].forEach(
    (k) => Object.defineProperty(C, k.replace(/-(\w)/g, (_, c) => c.toUpperCase()), { get: () => css("--" + k) })
  );
  const reduceMotion = () => window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  // ------------------------------------------------------------------ Plot
  class Plot {
    constructor(canvas, opts = {}) {
      this.c = canvas;
      this.g = canvas.getContext("2d");
      this.x = opts.x || [0, 1];
      this.y = opts.y || [-1, 1];
      this.pad = Object.assign({ l: 8, r: 8, t: 8, b: 8 }, opts.pad || {});
      this.logX = !!opts.logX;
      this.resize();
    }
    resize() {
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      const w = this.c.clientWidth || 300, h = this.c.clientHeight || 150;
      if (this.c.width !== Math.round(w * dpr) || this.c.height !== Math.round(h * dpr)) {
        this.c.width = Math.round(w * dpr);
        this.c.height = Math.round(h * dpr);
      }
      this.w = w; this.h = h;
      this.g.setTransform(dpr, 0, 0, dpr, 0, 0);
    }
    X(v) {
      const [a, b] = this.x, p = this.pad;
      const t = this.logX ? (Math.log(v) - Math.log(a)) / (Math.log(b) - Math.log(a)) : (v - a) / (b - a);
      return p.l + t * (this.w - p.l - p.r);
    }
    Y(v) {
      const [a, b] = this.y, p = this.pad;
      return this.h - p.b - ((v - a) / (b - a)) * (this.h - p.t - p.b);
    }
    clear() { this.resize(); this.g.clearRect(0, 0, this.w, this.h); return this; }
    axes({ xTicks = [], zero = true, yAxis = true, color } = {}) {
      const g = this.g; g.save();
      g.strokeStyle = color || C.scopeGrid; g.lineWidth = 1;
      const y0 = this.Y(Math.max(this.y[0], Math.min(this.y[1], 0)));
      if (zero) { g.beginPath(); g.moveTo(this.pad.l, y0 + 0.5); g.lineTo(this.w - this.pad.r, y0 + 0.5); g.stroke(); }
      if (yAxis) { g.beginPath(); g.moveTo(this.pad.l + 0.5, this.pad.t); g.lineTo(this.pad.l + 0.5, this.h - this.pad.b); g.stroke(); }
      g.fillStyle = C.scopeDim; g.font = "500 11px Inter, system-ui, sans-serif"; g.textAlign = "center"; g.textBaseline = "top";
      for (const [v, lab] of xTicks) {
        const x = this.X(v);
        g.beginPath(); g.moveTo(x + 0.5, this.Y(this.y[0])); g.lineTo(x + 0.5, this.Y(this.y[0]) + 4); g.stroke();
        g.fillText(lab, x, this.Y(this.y[0]) + 6);
      }
      g.restore(); return this;
    }
    line(xs, ys, color, width = 2, alpha = 1) {
      const g = this.g; g.save(); g.globalAlpha = alpha; g.strokeStyle = color; g.lineWidth = width;
      g.lineJoin = "round"; g.beginPath();
      for (let i = 0; i < xs.length; i++) { const X = this.X(xs[i]), Y = this.Y(ys[i]); i ? g.lineTo(X, Y) : g.moveTo(X, Y); }
      g.stroke(); g.restore(); return this;
    }
    area(xs, ys, color, alpha = 0.3, base) {
      const g = this.g, b = this.Y(base === undefined ? this.y[0] : base);
      g.save(); g.globalAlpha = alpha; g.fillStyle = color; g.beginPath(); g.moveTo(this.X(xs[0]), b);
      for (let i = 0; i < xs.length; i++) g.lineTo(this.X(xs[i]), this.Y(ys[i]));
      g.lineTo(this.X(xs[xs.length - 1]), b); g.closePath(); g.fill(); g.restore(); return this;
    }
    bars(xs, hs, colors, widthPx = 4, alpha = 1) {
      const g = this.g, y0 = this.Y(0); g.save(); g.globalAlpha = alpha;
      for (let i = 0; i < xs.length; i++) {
        const x = this.X(xs[i]), y = this.Y(hs[i]);
        g.fillStyle = typeof colors === "function" ? colors(i, hs[i]) : Array.isArray(colors) ? colors[i] : colors;
        const top = Math.min(y, y0), hh = Math.max(Math.abs(y - y0), 0.5);
        roundRect(g, x - widthPx / 2, top, widthPx, hh, Math.min(2, widthPx / 2), hs[i] >= 0);
      }
      g.restore(); return this;
    }
    hline(y, color, dash = [], width = 1.5) {
      const g = this.g; g.save(); g.strokeStyle = color; g.lineWidth = width; g.setLineDash(dash);
      g.beginPath(); g.moveTo(this.pad.l, this.Y(y)); g.lineTo(this.w - this.pad.r, this.Y(y)); g.stroke(); g.restore(); return this;
    }
    vline(x, color, dash = [], width = 1.5, alpha = 1) {
      const g = this.g; g.save(); g.globalAlpha = alpha; g.strokeStyle = color; g.lineWidth = width; g.setLineDash(dash);
      g.beginPath(); g.moveTo(this.X(x), this.pad.t); g.lineTo(this.X(x), this.h - this.pad.b); g.stroke(); g.restore(); return this;
    }
    dot(x, y, r, color) {
      const g = this.g; g.save(); g.fillStyle = color; g.strokeStyle = C.scope; g.lineWidth = 2;
      g.beginPath(); g.arc(this.X(x), this.Y(y), r, 0, TAU); g.fill(); g.stroke(); g.restore(); return this;
    }
    text(s, x, y, { color, align = "left", base = "alphabetic", size = 12, weight = 500, px = false, dx = 0, dy = 0 } = {}) {
      const g = this.g; g.save(); g.fillStyle = color || C.scopeInk; g.font = `${weight} ${size}px Inter, system-ui, sans-serif`;
      g.textAlign = align; g.textBaseline = base;
      g.fillText(s, (px ? x : this.X(x)) + dx, (px ? y : this.Y(y)) + dy); g.restore(); return this;
    }
  }
  function roundRect(g, x, y, w, h, r, topRound) {
    g.beginPath();
    if (topRound) {
      g.moveTo(x, y + h); g.lineTo(x, y + r); g.quadraticCurveTo(x, y, x + r, y);
      g.lineTo(x + w - r, y); g.quadraticCurveTo(x + w, y, x + w, y + r); g.lineTo(x + w, y + h);
    } else {
      g.moveTo(x, y); g.lineTo(x + w, y); g.lineTo(x + w, y + h - r); g.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
      g.lineTo(x + r, y + h); g.quadraticCurveTo(x, y + h, x, y + h - r);
    }
    g.closePath(); g.fill();
  }

  // ---------------------------------------------------------------- sliders
  function slider(id, { fmt = (v) => v, map = (v) => +v, onInput } = {}) {
    const el = document.getElementById(id);
    const out = document.querySelector(`output[for="${id}"]`);
    const api = {
      el,
      get value() { return map(+el.value); },
      set(raw) { el.value = raw; update(); },
    };
    function update() { const v = api.value; if (out) out.textContent = fmt(v); if (onInput) onInput(v); }
    el.addEventListener("input", update);
    if (out) out.textContent = fmt(api.value);
    return api;
  }
  /** log-scale slider mapping: raw 0..1000 → [lo, hi] */
  const logMap = (lo, hi) => (raw) => lo * Math.pow(hi / lo, raw / 1000);
  const logInv = (lo, hi, v) => (1000 * Math.log(v / lo)) / Math.log(hi / lo);

  // -------------------------------------------------------------------- math
  function fft(re, im) {
    const n = re.length;
    for (let i = 1, j = 0; i < n; i++) {
      let bit = n >> 1;
      for (; j & bit; bit >>= 1) j ^= bit;
      j ^= bit;
      if (i < j) { [re[i], re[j]] = [re[j], re[i]]; [im[i], im[j]] = [im[j], im[i]]; }
    }
    for (let len = 2; len <= n; len <<= 1) {
      const ang = -TAU / len, wr = Math.cos(ang), wi = Math.sin(ang);
      for (let i = 0; i < n; i += len) {
        let cr = 1, ci = 0;
        for (let k = 0; k < len / 2; k++) {
          const a = i + k, b = a + len / 2;
          const tr = re[b] * cr - im[b] * ci, ti = re[b] * ci + im[b] * cr;
          re[b] = re[a] - tr; im[b] = im[a] - ti; re[a] += tr; im[a] += ti;
          const nr = cr * wr - ci * wi; ci = cr * wi + ci * wr; cr = nr;
        }
      }
    }
  }
  const hann = (n) => Float32Array.from({ length: n }, (_, i) => 0.5 - 0.5 * Math.cos((TAU * i) / (n - 1)));
  function rng(seed) { // mulberry32: reproducible "random" data
    return function () {
      seed |= 0; seed = (seed + 0x6d2b79f5) | 0;
      let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  /** |H(f)| of an RBJ biquad, the same design Web Audio's BiquadFilterNode uses. */
  function biquadMag(type, f0, Q, gainDb, f, sr = 48000) {
    const A = Math.pow(10, gainDb / 40), w0 = (TAU * f0) / sr, cw = Math.cos(w0), sw = Math.sin(w0);
    const alpha = sw / (2 * Q);
    let b0, b1, b2, a0, a1, a2;
    if (type === "lowpass") { b0 = (1 - cw) / 2; b1 = 1 - cw; b2 = b0; a0 = 1 + alpha; a1 = -2 * cw; a2 = 1 - alpha; }
    else if (type === "highpass") { b0 = (1 + cw) / 2; b1 = -(1 + cw); b2 = b0; a0 = 1 + alpha; a1 = -2 * cw; a2 = 1 - alpha; }
    else if (type === "peaking") { b0 = 1 + alpha * A; b1 = -2 * cw; b2 = 1 - alpha * A; a0 = 1 + alpha / A; a1 = -2 * cw; a2 = 1 - alpha / A; }
    else if (type === "lowshelf") {
      const s = 2 * Math.sqrt(A) * (sw / 2) * Math.SQRT2; // shelf slope 1
      b0 = A * ((A + 1) - (A - 1) * cw + s); b1 = 2 * A * ((A - 1) - (A + 1) * cw); b2 = A * ((A + 1) - (A - 1) * cw - s);
      a0 = (A + 1) + (A - 1) * cw + s; a1 = -2 * ((A - 1) + (A + 1) * cw); a2 = (A + 1) + (A - 1) * cw - s;
    } else if (type === "bandpass") { b0 = alpha; b1 = 0; b2 = -alpha; a0 = 1 + alpha; a1 = -2 * cw; a2 = 1 - alpha; }
    const w = (TAU * f) / sr, c1 = Math.cos(w), s1 = Math.sin(w), c2 = Math.cos(2 * w), s2 = Math.sin(2 * w);
    const nr = b0 + b1 * c1 + b2 * c2, ni = -(b1 * s1 + b2 * s2);
    const dr = a0 + a1 * c1 + a2 * c2, di = -(a1 * s1 + a2 * s2);
    return Math.sqrt((nr * nr + ni * ni) / (dr * dr + di * di));
  }
  /** run a biquad over samples (offline), for synthesising sounds in the page */
  function biquadRun(x, type, f0, Q, sr) {
    const w0 = (TAU * f0) / sr, cw = Math.cos(w0), alpha = Math.sin(w0) / (2 * Q);
    let b0, b1, b2, a0 = 1 + alpha, a1 = -2 * cw, a2 = 1 - alpha;
    if (type === "bandpass") { b0 = alpha; b1 = 0; b2 = -alpha; }
    else if (type === "lowpass") { b0 = (1 - cw) / 2; b1 = 1 - cw; b2 = b0; }
    else { b0 = (1 + cw) / 2; b1 = -(1 + cw); b2 = b0; }
    const y = new Float32Array(x.length); let x1 = 0, x2 = 0, y1 = 0, y2 = 0;
    for (let i = 0; i < x.length; i++) {
      const v = (b0 * x[i] + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2) / a0;
      x2 = x1; x1 = x[i]; y2 = y1; y1 = v; y[i] = v;
    }
    return y;
  }

  // ------------------------------------------------------------------- audio
  let ctx = null, master = null, current = null;
  function audio() {
    if (!ctx) {
      ctx = new (window.AudioContext || window.webkitAudioContext)();
      const limiter = ctx.createDynamicsCompressor();
      limiter.threshold.value = -6; limiter.knee.value = 6; limiter.ratio.value = 12;
      limiter.attack.value = 0.003; limiter.release.value = 0.2;
      master = ctx.createGain(); master.gain.value = 0.7;
      master.connect(limiter).connect(ctx.destination);
    }
    if (ctx.state === "suspended") ctx.resume();
    return ctx;
  }
  const out = () => { audio(); return master; };
  function bufferFrom(samples, sr, channels) {
    const a = audio();
    const chans = channels || [samples];
    const buf = a.createBuffer(chans.length, chans[0].length, sr);
    chans.forEach((ch, i) => buf.copyToChannel(Float32Array.from(ch), i));
    return buf;
  }
  const decoded = {};
  async function decodeDataURL(key, url) {
    if (decoded[key]) return decoded[key];
    const bin = atob(url.split(",")[1]); const bytes = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
    decoded[key] = await audio().decodeAudioData(bytes.buffer);
    return decoded[key];
  }
  /** Only one sound plays at a time: starting one stops the previous. */
  function claim(stopFn) {
    if (current && current.stop !== stopFn) current.stop();
    current = { stop: stopFn };
  }
  function release(stopFn) { if (current && current.stop === stopFn) current = null; }

  /**
   * A play/stop toggle button. start() returns a stop function (or a promise of one).
   * Optional autoStopAfter (seconds) resets the button when a finite sound ends.
   */
  function playButton(btn, start, { autoStopAfter } = {}) {
    let stopFn = null, timer = null;
    const label = btn.querySelector(".lbl");
    const idle = label ? label.textContent : "";
    function reset() {
      btn.setAttribute("aria-pressed", "false"); if (label) label.textContent = idle;
      clearTimeout(timer); stopFn = null;
    }
    btn.setAttribute("aria-pressed", "false");
    btn.addEventListener("click", async () => {
      if (stopFn) { const f = stopFn; reset(); f(); release(wrapped); return; }
      const raw = await start();
      const wrapped = () => { try { raw && raw(); } catch (e) { /* already stopped */ } reset(); };
      stopFn = wrapped; claim(wrapped);
      btn.setAttribute("aria-pressed", "true"); if (label) label.textContent = "Stop";
      if (autoStopAfter) timer = setTimeout(() => { if (stopFn === wrapped) { wrapped(); release(wrapped); } }, autoStopAfter * 1000);
    });
    return { stop: () => stopFn && stopFn() };
  }
  function makeCurve(fn, n = 2048) {
    const c = new Float32Array(n);
    for (let i = 0; i < n; i++) c[i] = fn((i / (n - 1)) * 2 - 1);
    return c;
  }

  // ------------------------------------------------------------------ helpers
  /** Run fn every animation frame while el is on screen (stops off screen). */
  function whileVisible(el, fn) {
    let raf = 0, on = false, last = performance.now();
    const loop = (t) => { const dt = Math.min(0.05, (t - last) / 1000); last = t; fn(dt, t / 1000); if (on) raf = requestAnimationFrame(loop); };
    new IntersectionObserver(([e]) => {
      if (e.isIntersecting && !on) { on = true; last = performance.now(); raf = requestAnimationFrame(loop); }
      else if (!e.isIntersecting) { on = false; cancelAnimationFrame(raf); }
    }).observe(el);
  }
  function onResize(fn) { let t; window.addEventListener("resize", () => { clearTimeout(t); t = setTimeout(fn, 60); }); }
  const linspace = (a, b, n) => Float32Array.from({ length: n }, (_, i) => a + ((b - a) * i) / (n - 1));

  /** Draw a live spectrum from an AnalyserNode on a log-frequency plot. */
  function drawAnalyser(plot, analyser, color, { fLo = 40, fHi = 12000, floor = -90, ceil = -10 } = {}) {
    const n = analyser.frequencyBinCount, data = new Float32Array(n);
    analyser.getFloatFrequencyData(data);
    const sr = analyser.context.sampleRate, xs = [], ys = [];
    for (let i = 1; i < n; i++) {
      const f = (i * sr) / (2 * n);
      if (f < fLo || f > fHi) continue;
      xs.push(f); ys.push(Math.max(floor, Math.min(ceil, data[i])));
    }
    plot.area(xs, ys, color, 0.28, floor).line(xs, ys, color, 1.5);
  }

  /** Show a friendly panel instead of a broken player when the video file is missing. */
  function guardVideo(video) {
    const show = () => {
      const box = document.createElement("div");
      box.className = "missing";
      const poster = video.getAttribute("poster");
      if (poster) box.style.backgroundImage = `url("${poster}")`;
      box.innerHTML = `<span>The video file isn't here yet. Put it at <code>${video.querySelector("source")?.getAttribute("src") || "the src path"}</code>, or swap this element for a YouTube embed.</span>`;
      video.replaceWith(box);
    };
    const src = video.querySelector("source");
    if (src) src.addEventListener("error", show);
    video.addEventListener("error", show);
    // the 404 may already have happened before this script ran
    if (video.networkState === HTMLMediaElement.NETWORK_NO_SOURCE || (video.error && video.error.code)) show();
  }

  window.MIM = { TAU, C, Plot, slider, logMap, logInv, fft, hann, rng, biquadMag, biquadRun, audio, out, bufferFrom,
    decodeDataURL, playButton, claim, release, makeCurve, whileVisible, onResize, linspace, drawAnalyser, guardVideo, reduceMotion };
})();
