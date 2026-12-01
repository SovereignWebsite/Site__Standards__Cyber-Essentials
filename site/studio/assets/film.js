// film.js, edition 1. Frozen once a film signed with it exists; a change makes film2.js.
// Draws a scenes.json film on a canvas, plays one voice file per scene with timed captions,
// and can record the canvas plus voice with MediaRecorder. No dependencies.
(function (g) {
  "use strict";
  var C = { bg: "#10151c", fg: "#eef1f4", muted: "#9aa6b2", accent: "#6ea8ff", met: "#4cc38a", partial: "#e0a536", notmet: "#ff6b5e", line: "#2b3440" };
  var CTL = ["Firewalls", "Secure configuration", "Security update management", "User access control", "Malware protection"];
  function ease(t) { t = Math.max(0, Math.min(1, t)); return t < .5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2; }
  function txt(x, s, X, Y, size, col, align, weight) {
    x.font = (weight || 600) + " " + size + "px system-ui, -apple-system, Segoe UI, Roboto, sans-serif";
    x.fillStyle = col; x.textAlign = align || "center"; x.textBaseline = "middle"; x.fillText(s, X, Y);
  }
  function box(x, X, Y, W, H, stroke, fill, dash) {
    x.save(); x.lineWidth = 4; x.strokeStyle = stroke; x.fillStyle = fill || "transparent"; if (dash) x.setLineDash([14, 10]);
    x.beginPath(); if (x.roundRect) x.roundRect(X, Y, W, H, 16); else x.rect(X, Y, W, H); x.fill(); x.stroke(); x.restore();
  }
  var DRAW = {
    title: function (x, s, t, W, H) {
      var a = ease(t / 1.2);
      x.globalAlpha = a; txt(x, s.on_screen[0], W / 2, H / 2 - 40, 84, C.fg, "center", 800);
      txt(x, s.on_screen[1], W / 2, H / 2 + 46, 44, C.accent, "center", 500); x.globalAlpha = 1;
      for (var i = 0; i < 5; i++) { var p = ease((t - 1 - i * .25) / .6); x.fillStyle = [C.met, C.met, C.partial, C.notmet, C.met][i]; x.globalAlpha = p; x.fillRect(W / 2 - 200 + i * 84, H / 2 + 110, 64, 18); }
      x.globalAlpha = 1;
    },
    controls: function (x, s, t, W, H) {
      txt(x, s.on_screen[0], W / 2, 90, 52, C.fg, "center", 800);
      CTL.forEach(function (c, i) {
        var p = ease((t - 1.6 - i * 1.7) / .7), y = 170 + i * 98;
        x.globalAlpha = p; box(x, 240 + (1 - p) * 60, y, 800, 76, C.accent, "#16202b");
        txt(x, String(i + 1), 290 + (1 - p) * 60, y + 38, 40, C.accent, "center", 800);
        txt(x, c, 340 + (1 - p) * 60, y + 38, 36, C.fg, "left", 600); x.globalAlpha = 1;
      });
    },
    levels: function (x, s, t, W, H) {
      var p1 = ease((t - .3) / .8), p2 = ease((t - 4.5) / .8), p3 = ease((t - 9) / .8);
      x.globalAlpha = p1; box(x, 120, 140, 480, 300, C.met, "#13241c"); txt(x, "Cyber Essentials", 360, 200, 40, C.fg, "center", 800);
      txt(x, "you answer the questions", 360, 270, 28, C.muted); txt(x, "a certification body", 360, 330, 28, C.muted); txt(x, "checks the answers", 360, 368, 28, C.muted);
      x.globalAlpha = p2; box(x, 680, 140, 480, 300, C.accent, "#142033"); txt(x, "Cyber Essentials Plus", 920, 200, 40, C.fg, "center", 800);
      txt(x, "the same, and an assessor", 920, 270, 28, C.muted); txt(x, "tests your systems", 920, 308, 28, C.muted);
      x.globalAlpha = p3; txt(x, "Renew every 12 months", W / 2, 540, 44, C.partial, "center", 800);
      for (var m = 0; m < 12; m++) { x.fillStyle = m < Math.floor((t - 9) * 4) ? C.partial : C.line; x.fillRect(W / 2 - 300 + m * 50, 590, 40, 16); }
      x.globalAlpha = 1;
    },
    units: function (x, s, t, W, H) {
      txt(x, s.on_screen[0], W / 2, 80, 48, C.fg, "center", 800);
      var names = ["Finance", "Sales", "Studio", "Warehouse", "Shared IT"], st = [C.met, C.notmet, C.partial, C.met, C.met];
      names.forEach(function (n, i) {
        var p = ease((t - 1 - i * .6) / .6), X = 90 + i * 226, Y = 470;
        x.globalAlpha = p; box(x, X, Y, 196, 110, i === 4 ? C.accent : C.line, "#161c24");
        txt(x, n, X + 98, Y + 40, 28, C.fg); x.fillStyle = st[i]; x.fillRect(X + 28, Y + 72, 140, 14);
        var q = ease((t - 6 - i * .3) / 1.2);
        if (q > 0) { x.strokeStyle = st[i]; x.lineWidth = 4; x.beginPath(); x.moveTo(X + 98, Y); x.lineTo(X + 98 + (W / 2 - X - 98) * q, Y - (Y - 250) * q); x.stroke(); }
        x.globalAlpha = 1;
      });
      var r = ease((t - 9) / .8); x.globalAlpha = r;
      box(x, W / 2 - 230, 170, 460, 80, C.fg, "#1a1f27"); txt(x, "Consolidated view", W / 2, 198, 32, C.fg, "center", 800);
      txt(x, "weakest unit: Sales", W / 2, 232, 24, C.notmet); x.globalAlpha = 1;
    },
    msp: function (x, s, t, W, H) {
      txt(x, "A managed service provider", 330, 80, 34, C.fg, "center", 700);
      var p = ease((t - .5) / .8); x.globalAlpha = p;
      box(x, 70, 130, 240, 400, C.met, "#13241c"); txt(x, "Corporate IT", 190, 170, 28, C.fg, "center", 800); txt(x, "staff laptops", 190, 230, 22, C.muted); txt(x, "office tenant", 190, 262, 22, C.muted);
      txt(x, "certificate", 190, 480, 24, C.met, "center", 800);
      var q = ease((t - 4.5) / .8); x.globalAlpha = q;
      box(x, 350, 130, 260, 400, C.notmet, "#2a1717", true); txt(x, "Delivery estate", 480, 170, 28, C.fg, "center", 800);
      ["remote management", "jump hosts", "backup platform", "technician accounts"].forEach(function (k, i) { txt(x, k, 480, 230 + i * 34, 22, C.muted); });
      txt(x, "in scope?", 480, 480, 26, C.notmet, "center", 800);
      ["Client A", "Client B", "Client C"].forEach(function (k, i) {
        var r = ease((t - 7 - i * .5) / .6), Y = 170 + i * 130; x.globalAlpha = r;
        x.strokeStyle = C.notmet; x.lineWidth = 3; x.beginPath(); x.moveTo(610, 330); x.lineTo(610 + 260 * r, Y + 40); x.stroke();
        box(x, 880, Y, 300, 80, C.line, "#161c24"); txt(x, k, 1030, Y + 40, 28, C.fg);
      });
      x.globalAlpha = ease((t - 11) / .6); txt(x, s.on_screen[0], W / 2, 640, 40, C.partial, "center", 800); x.globalAlpha = 1;
    },
    steps: function (x, s, t, W, H) {
      txt(x, "What to do", W / 2, 80, 52, C.fg, "center", 800);
      s.on_screen.forEach(function (k, i) {
        var p = ease((t - .8 - i * 2.6) / .6), Y = 150 + i * 104;
        x.globalAlpha = p; box(x, 230, Y, 820, 80, i === 3 ? C.accent : C.line, "#161c24");
        txt(x, k, 270, Y + 40, 36, C.fg, "left", 600); x.globalAlpha = 1;
      });
    },
    end: function (x, s, t, W, H) {
      var a = ease(t / 1); x.globalAlpha = a;
      txt(x, "Start your own", W / 2, H / 2 - 90, 64, C.fg, "center", 800);
      txt(x, s.on_screen[0], W / 2, H / 2, 32, C.accent, "center", 600);
      txt(x, s.on_screen[1], W / 2, H / 2 + 80, 30, C.partial, "center", 700); x.globalAlpha = 1;
    }
  };

  function Film(canvas, film, base, capEl) {
    this.c = canvas; this.x = canvas.getContext("2d"); this.f = film; this.base = base; this.cap = capEl;
    canvas.width = film.format.width; canvas.height = film.format.height;
    this.i = 0; this.t0 = 0; this.playing = false; this.audio = new Audio(); this.audio.crossOrigin = "anonymous";
    this.frame(0, 0);
  }
  Film.prototype.frame = function (i, t) {
    var x = this.x, W = this.c.width, H = this.c.height, s = this.f.scenes[i];
    x.fillStyle = C.bg; x.fillRect(0, 0, W, H);
    (DRAW[s.kind] || DRAW.title)(x, s, t, W, H);
    txt(x, this.f.ai_label.split(".")[0] + ".", 24, H - 22, 16, C.muted, "left", 500);
    txt(x, "Independent tool, not certification", W - 24, H - 22, 16, C.muted, "right", 500);
  };
  Film.prototype.play = function (onEnd) {
    var self = this; this.playing = true; this.i = 0; this.onEnd = onEnd; this.startScene();
    (function loop() {
      if (!self.playing) return;
      var s = self.f.scenes[self.i], t = (performance.now() - self.t0) / 1000;
      self.frame(self.i, t);
      if (t >= s.seconds) { self.i++; if (self.i >= self.f.scenes.length) { self.stop(); if (self.onEnd) self.onEnd(); return; } self.startScene(); }
      requestAnimationFrame(loop);
    })();
  };
  Film.prototype.startScene = function () {
    var s = this.f.scenes[this.i]; this.t0 = performance.now();
    if (this.cap) this.cap.textContent = s.narration;
    if (s.audio) { this.audio.src = this.base + s.audio; var a = this.audio; setTimeout(function () { a.play().catch(function () {}); }, (s.lead || 0) * 1000); }
  };
  // Deterministic: draw the frame at film time T (seconds). Used by tools/render_film.js.
  Film.prototype.at = function (T) {
    var acc = 0;
    for (var i = 0; i < this.f.scenes.length; i++) { var d = this.f.scenes[i].seconds; if (T < acc + d || i === this.f.scenes.length - 1) { this.frame(i, T - acc); return i; } acc += d; }
  };
  Film.prototype.stop = function () { this.playing = false; this.audio.pause(); };
  Film.prototype.record = function (done) {
    var stream = this.c.captureStream(30), ac = new (g.AudioContext || g.webkitAudioContext)();
    var dest = ac.createMediaStreamDestination(); ac.createMediaElementSource(this.audio).connect(dest); dest.stream.getAudioTracks().forEach(function (tr) { stream.addTrack(tr); });
    var rec = new MediaRecorder(stream, { mimeType: MediaRecorder.isTypeSupported("video/webm;codecs=vp9,opus") ? "video/webm;codecs=vp9,opus" : "video/webm" }), parts = [];
    rec.ondataavailable = function (e) { if (e.data.size) parts.push(e.data); };
    rec.onstop = function () { done(new Blob(parts, { type: "video/webm" })); };
    rec.start(); this.play(function () { setTimeout(function () { rec.stop(); }, 300); });
  };
  g.StudioFilm = Film;
})(window);
