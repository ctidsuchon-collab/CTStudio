# CTStudio 6.1 — video-style slots (tiles, tumbling reels, win popups, multiplier ladder, big-win celebration)
import sys
P = sys.argv[1]
s = open(P).read()
assert "VSI_ASSETS" not in s, "already patched"
o = s.find("function slotMachine(root, M, back)")
assert o > 0

def rep(old, new, start=o, count=1):
    global s
    i = s.find(old, start)
    assert i >= 0, ("anchor not found", old[:80])
    assert s.find(old, i + 1) < 0 or count == "first", ("anchor not unique", old[:80])
    s = s[:i] + new + s[i + len(old):]

# ---------- 1. shared asset loader (before slotMachine) ----------
rep("  function slotMachine(root, M, back) {", r'''  /* VSI_ASSETS: opengen art for the video-style slots */
  const VSI = (() => { let A = null; return () => { if (A) return A; const L = f => { const im = new Image(); im.decoding = "async"; im.src = "vs/" + f + ".webp"; return im; };
    A = { tiles: ["red", "blue", "green", "teal", "purple", "amber"].map(n => L("tile_" + n)), frame: L("frame"), plaque: L("plaque"), plaqueOn: L("plaque_on"), coin: L("coin"), spark: L("spark"), win: [null, L("win_big"), L("win_mega"), L("win_smega")] }; return A; }; })();
  const imOk = im => im && im.complete && im.naturalWidth > 0;
  function slotMachine(root, M, back) {''', start=o - 10)
o = s.find("function slotMachine(root, M, back)")

# ---------- 2. layout: room for the multiplier ladder above the reels ----------
rep("let topY = M.prog ? 230 : 140,", 'let topY = (M.prog ? 230 : 140) + (!isRetro(M) && !["holdwin", "sticky", "expand"].includes(M.feature) ? 52 : 0),')

# ---------- 3. state ----------
rep('jackpot = LS.get("cz_jp", 2500000), bonusUI = null;', r'''jackpot = LS.get("cz_jp", 2500000), bonusUI = null;
    const VSM = !isRetro(M), VA = VSM ? VSI() : null;   // video-style presentation (all non-cabinet machines)
    const TUMBLE = VSM && !["holdwin", "sticky", "expand"].includes(M.feature);   // winning symbols burst and new ones drop in
    let rigFn = null, mLad = null, ladI = 0, vAnim = {}, vLand = Array(M.cols).fill(0), popping = null, popT = 0, floats = [], sparks = [], coinsFx = [], bw = null;
    const ease = p => { const n = 7.5625, d = 2.75; if (p < 1 / d) return n * p * p; if (p < 2 / d) return n * (p -= 1.5 / d) * p + .75; if (p < 2.5 / d) return n * (p -= 2.25 / d) * p + .9375; return n * (p -= 2.625 / d) * p + .984375; };''')

# ---------- 4. drawCell: framed jewel tile behind each symbol ----------
rep('''function drawCell(s, x, y, sz, glow, a = 1) {
      const im = imgs[s]; if (!im || !im.complete || !im.naturalWidth) return;
      g.save(); g.globalAlpha = a; if (glow) { g.shadowColor = "#ffe27a"; g.shadowBlur = 22; }
      const k = glow ? 1 + Math.sin(performance.now() / 120) * .05 : 1; const d = sz * .86 * k; g.drawImage(im, x + (sz - d) / 2, y + (sz - d) / 2, d, d); g.restore();
    }''', r'''function drawCell(s, x, y, sz, glow, a = 1, sc = 1) {
      const im = imgs[s]; if (!im || !im.complete || !im.naturalWidth) return;
      g.save(); g.globalAlpha = a;
      const k = (glow ? 1 + Math.sin(performance.now() / 120) * .05 : 1) * sc;
      if (VSM) { const t = VA.tiles[(s === M.wild ? 5 : s === M.scatter ? 4 : s) % 6];
        if (imOk(t)) { const td = sz * .97 * k; if (glow) { g.shadowColor = "#ffd84d"; g.shadowBlur = 20 + Math.sin(performance.now() / 90) * 8; } g.drawImage(t, x + (sz - td) / 2, y + (sz - td) / 2, td, td); g.shadowBlur = 0; }
        const d = sz * .72 * k; g.drawImage(im, x + (sz - d) / 2, y + (sz - d) / 2, d, d); g.restore(); return; }
      if (glow) { g.shadowColor = "#ffe27a"; g.shadowBlur = 22; }
      const d = sz * .86 * k; g.drawImage(im, x + (sz - d) / 2, y + (sz - d) / 2, d, d); g.restore();
    }
    function cellY(c, r, now) { let y = gy + r * cell; const a = vAnim[c + "," + r];
      if (a) { const p = (now - a.t0) / a.dur; if (p < 0) y += a.from; else if (p < 1) y += a.from * (1 - ease(p)); else delete vAnim[c + "," + r]; }
      if (VSM && vLand[c]) { const p = (now - vLand[c]) / 300; if (p < 1) y += Math.sin(p * Math.PI) * cell * .08 * (1 - p); }
      return y; }
    function nine(im, x, y, w, h, b, sb) { const W = im.naturalWidth, H = im.naturalHeight;
      const sx = [0, sb, W - sb, W], sy = [0, sb, H - sb, H], dx = [x, x + b, x + w - b, x + w], dy = [y, y + b, y + h - b, y + h];
      for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) { if (i === 1 && j === 1) continue; g.drawImage(im, sx[i], sy[j], sx[i + 1] - sx[i], sy[j + 1] - sy[j], dx[i], dy[j], dx[i + 1] - dx[i], dy[j + 1] - dy[j]); } }
    const FB = () => Math.max(14, Math.min(30, cell * .22));
    function popWins(m, kR) {   // "+amount" over each win, sparkles flying off the winning symbols
      const now = performance.now();
      const many = wins.length > 3; if (many) floats.push({ x: gx + GW / 2, y: gy + GH / 2, txt: "+" + money(wins.reduce((a, w) => a + w.amt, 0) * m * kR), t0: now, big: 1 });
      wins.forEach((w, i) => { const xs = w.cells.map(([c]) => colX(c) + cell / 2), ys = w.cells.map(([c, r]) => gy + r * cell + cell / 2);
        const cx = xs.reduce((a, b) => a + b, 0) / xs.length, cy = ys.reduce((a, b) => a + b, 0) / ys.length;
        if (!many) floats.push({ x: cx, y: cy, txt: "+" + money(w.amt * m * kR), t0: now + i * 120 });
        w.cells.forEach(([c, r]) => { for (let k = 0; k < 3; k++) sparks.push({ x: colX(c) + cell / 2, y: gy + r * cell + cell / 2, vx: (Math.random() - .5) * 7, vy: -Math.random() * 6 - 1, l: 40 + Math.random() * 20, s: cell * (.25 + Math.random() * .25) }); }); });
    }
    function bigWin(amt) {   // full-screen BIG / MEGA / SUPER MEGA WIN with a counting total and a coin shower
      const b = betNow(), lvl = amt >= b * 50 ? 3 : amt >= b * 25 ? 2 : amt >= b * 10 ? 1 : 0; if (!VSM || !lvl) return Promise.resolve();
      return new Promise(res => { const dur = (2600 + lvl * 1500) / Math.sqrt(SPD); bw = { amt, lvl, t0: performance.now(), dur, stage: 1, stageT: performance.now(), res, skip: 0 }; SND.win(); }); }
    function endBigWin() { if (!bw) return; const r = bw.res; bw = null; coinsFx = []; r(); }''')

# ---------- 5. frame & reels for video-style machines ----------
rep('''      } else {
      const fr = g.createLinearGradient(0, gy - pad, 0, gy + GH + pad);''', '''      } else if (VSM && imOk(VA.frame)) { const fb = FB();
        const gl = g.createLinearGradient(0, gy, 0, gy + GH); gl.addColorStop(0, "rgba(14,8,28,.94)"); gl.addColorStop(.5, "rgba(34,20,58,.9)"); gl.addColorStop(1, "rgba(14,8,28,.94)");
        g.fillStyle = gl; g.fillRect(gx - 2, gy - 2, GW + 4, GH + 4);
        g.save(); g.shadowColor = "rgba(0,0,0,.75)"; g.shadowBlur = 26; nine(VA.frame, gx - fb, gy - fb, GW + fb * 2, GH + fb * 2, fb * 1.25, 146); g.restore();
      } else {
      const fr = g.createLinearGradient(0, gy - pad, 0, gy + GH + pad);''')

rep('''        } else for (let r = 0; r < R; r++) { const hit = wins.some(w => w.cells.some(([cc, rr]) => cc === c && rr === r)); const isSticky = sticky.has(c + "," + r); const isHeld = held && held.has(c + "," + r);
          if (isSticky || isHeld) { g.fillStyle = isHeld ? "rgba(255,200,60,.22)" : "rgba(255,120,40,.22)"; g.fillRect(colX(c) + 3, gy + r * cell + 3, cell - 6, cell - 6); }
          drawCell(grid[c][r], colX(c), gy + r * cell, cell, hit);''', '''        } else for (let r = 0; r < R; r++) { const hit = wins.some(w => w.cells.some(([cc, rr]) => cc === c && rr === r)); const isSticky = sticky.has(c + "," + r); const isHeld = held && held.has(c + "," + r);
          if (isSticky || isHeld) { g.fillStyle = isHeld ? "rgba(255,200,60,.22)" : "rgba(255,120,40,.22)"; g.fillRect(colX(c) + 3, gy + r * cell + 3, cell - 6, cell - 6); }
          const nowT = performance.now(), yy = cellY(c, r, nowT), pk = popping && popping.has(c + "," + r) ? Math.min(1, (nowT - popT) / (300 / SPD)) : -1;
          if (pk >= 0) drawCell(grid[c][r], colX(c), yy, cell, true, 1 - pk, 1 + pk * .45);
          else drawCell(grid[c][r], colX(c), yy, cell, hit, VSM && wins.length && !hit && !spinning && !bw ? .32 : 1);''')

# ---------- 6. ladder + popups + sparks + big-win overlay ----------
rep('''      if (!CB) { const txt = winTxt || banner, big = !!winTxt, bh = big ? 34 : 26;''', '''      if (TUMBLE) { const lad = mLad || (freeSpins ? [2, 4, 6, 10] : [1, 2, 3, 5]), n = lad.length, fb = FB(), pw = Math.min(88, (GW + fb) / (n + .6)), ph = pw * .84, ly = gy - fb - 8 - ph, gap = (GW + fb * 2 - n * pw) / (n + 1), now = performance.now();
        lad.forEach((v, i) => { const x = gx - fb + gap + i * (pw + gap), on = i === ladI, k = on ? 1.1 + Math.sin(now / 160) * .04 : 1, w = pw * k, h = ph * k, cx = x + pw / 2, cy = ly + ph / 2;
          const im = on ? VA.plaqueOn : VA.plaque; if (imOk(im)) { g.save(); g.globalAlpha = on || i > ladI ? 1 : .6; g.drawImage(im, cx - w / 2 * (on ? 1.18 : 1), cy - h / 2 * (on ? 1.18 : 1), w * (on ? 1.18 : 1), h * (on ? 1.18 : 1)); g.restore(); }
          g.save(); g.textAlign = "center"; g.textBaseline = "middle"; g.font = `900 ${ph * .36 * k}px Georgia,serif`; g.lineWidth = Math.max(2, ph * .07); g.strokeStyle = on ? "#5a1a00" : "#2a0606";
          const tg = g.createLinearGradient(0, cy - ph * .2, 0, cy + ph * .2); tg.addColorStop(0, "#fffbe0"); tg.addColorStop(1, on ? "#ffc23a" : "#e8c27a"); g.fillStyle = tg; g.strokeText("×" + v, cx, cy + 1); g.fillText("×" + v, cx, cy + 1); g.restore(); }); }
      if (!CB) { const txt = winTxt || banner, big = !!winTxt, bh = big ? 34 : 26;''')

rep('''        const bw = Math.min(RW - 20, g.measureText(txt).width + 34), by = gy - pad - 10 - bh;''', '''        const bw = Math.min(RW - 20, g.measureText(txt).width + 34), by = gy - (VSM ? FB() : pad) - 10 - bh - (TUMBLE ? Math.min(88, (GW + FB()) / 4.6) * .84 + 10 : 0);''')

rep('''      parts.forEach(p => { p.x += p.vx; p.y += p.vy; p.vy += .35; p.l--; g.globalAlpha = Math.max(0, p.l / 60); g.drawImage(imgs[0] && M.theme !== "sweet" ? chipIm : imgs[0], p.x - 9, p.y - 9, 18, 18); g.globalAlpha = 1; }); parts = parts.filter(p => p.l > 0 && p.y < RH);''', '''      const pIm = VSM && imOk(VA.coin) ? VA.coin : imgs[0] && M.theme !== "sweet" ? chipIm : imgs[0], pS = VSM ? 24 : 18;
      parts.forEach(p => { p.x += p.vx; p.y += p.vy; p.vy += .35; p.l--; g.globalAlpha = Math.max(0, p.l / 60); g.drawImage(pIm, p.x - pS / 2, p.y - pS / 2, pS, pS); g.globalAlpha = 1; }); parts = parts.filter(p => p.l > 0 && p.y < RH);
      if (VSM) { const now = performance.now();
        if (sparks.length && imOk(VA.spark)) { g.save(); g.globalCompositeOperation = "lighter"; sparks.forEach(p => { p.x += p.vx; p.y += p.vy; p.vy += .18; p.l--; g.globalAlpha = Math.max(0, Math.min(1, p.l / 30)); g.drawImage(VA.spark, p.x - p.s / 2, p.y - p.s / 2, p.s, p.s); }); g.restore(); sparks = sparks.filter(p => p.l > 0); }
        floats = floats.filter(f => now - f.t0 < 1500 / SPD + 200);
        floats.forEach(f => { const p = Math.max(0, (now - f.t0) / (1500 / SPD)); if (now < f.t0) return; const a = p < .15 ? p / .15 : p > .7 ? Math.max(0, 1 - (p - .7) / .3) : 1, sc = p < .15 ? .6 + p / .15 * .5 : 1.1 - Math.min(.1, (p - .15));
          const fs = Math.max(16, Math.min(f.big ? 44 : 30, cell * (f.big ? .46 : .3))) * sc, y = f.y - p * cell * .55; g.save(); g.globalAlpha = a; g.textAlign = "center"; g.textBaseline = "middle"; g.font = `900 ${fs}px Georgia,serif`;
          g.lineWidth = fs * .16; g.strokeStyle = "#3a1400"; g.lineJoin = "round"; g.shadowColor = "rgba(255,190,40,.9)"; g.shadowBlur = 14; g.strokeText(f.txt, f.x, y); g.shadowBlur = 0;
          const tg = g.createLinearGradient(0, y - fs / 2, 0, y + fs / 2); tg.addColorStop(0, "#fffbe0"); tg.addColorStop(.5, "#ffd84d"); tg.addColorStop(1, "#e88a10"); g.fillStyle = tg; g.fillText(f.txt, f.x, y); g.restore(); });
        if (bw) { const t = now - bw.t0, cnt = bw.skip ? 1 : Math.min(1, t / (bw.dur * .72)), val = bw.amt * (1 - Math.pow(1 - cnt, 2.2)), b = betNow(), st = val >= b * 50 ? 3 : val >= b * 25 ? 2 : 1;
          if (st > bw.stage) { bw.stage = Math.min(st, bw.lvl); bw.stageT = now; SND.win(); }
          const fade = Math.min(1, t / 250); g.save(); g.fillStyle = `rgba(4,2,12,${.78 * fade})`; g.fillRect(0, 0, RW, RH);
          const cx = RW / 2, ew = Math.min(RW * .9, RH * .52), cy = RH * .4;
          g.translate(cx, cy); g.rotate(now / 2600); g.globalCompositeOperation = "lighter"; for (let i = 0; i < 14; i++) { g.rotate(Math.PI * 2 / 14); const rg = g.createLinearGradient(0, 0, 0, -RH); rg.addColorStop(0, `rgba(255,200,80,${.32 * fade})`); rg.addColorStop(1, "rgba(255,200,80,0)"); g.fillStyle = rg; g.beginPath(); g.moveTo(0, 0); g.lineTo(-ew * .09, -RH); g.lineTo(ew * .09, -RH); g.closePath(); g.fill(); }
          g.restore();
          if (Math.random() < .55) coinsFx.push({ x: Math.random() * RW, y: -30, vx: (Math.random() - .5) * 2, vy: 2 + Math.random() * 3, r: Math.random() * 6, vr: .08 + Math.random() * .12, s: 22 + Math.random() * 22 });
          if (imOk(VA.coin)) coinsFx.forEach(c => { c.x += c.vx; c.y += c.vy; c.vy += .14; c.r += c.vr; const sx = Math.abs(Math.cos(c.r)) * .85 + .15; g.drawImage(VA.coin, c.x - c.s * sx / 2, c.y - c.s / 2, c.s * sx, c.s); }); coinsFx = coinsFx.filter(c => c.y < RH + 40);
          const em = VA.win[bw.stage], sp = Math.min(1, (now - bw.stageT) / 520), es = (sp < 1 ? .3 + ease(sp) * .7 : 1 + Math.sin(now / 240) * .025) * ew;
          if (imOk(em)) { const h = es * em.naturalHeight / em.naturalWidth; g.drawImage(em, cx - es / 2, cy - h / 2, es, h); }
          const ty = cy + ew * .55, fs = Math.min(RW / 8.5, 54); g.save(); g.textAlign = "center"; g.textBaseline = "middle"; g.font = `900 ${fs}px Georgia,serif`; let txt = money(val); while (g.measureText(txt).width > RW * .92 && fs > 14) { g.font = `900 ${fs * .9}px Georgia,serif`; txt = money(val); break; }
          g.lineWidth = fs * .14; g.lineJoin = "round"; g.strokeStyle = "#3a1000"; g.shadowColor = "#ffb020"; g.shadowBlur = 24; g.strokeText(txt, cx, ty); g.shadowBlur = 0;
          const tg = g.createLinearGradient(0, ty - fs / 2, 0, ty + fs / 2); tg.addColorStop(0, "#fffbe0"); tg.addColorStop(.45, "#ffe066"); tg.addColorStop(1, "#e07a00"); g.fillStyle = tg; g.fillText(txt, cx, ty);
          if (cnt >= 1) { g.font = "800 13px system-ui,sans-serif"; g.fillStyle = `rgba(255,240,200,${.55 + Math.sin(now / 300) * .3})`; g.fillText("TAP TO CONTINUE", cx, ty + fs * .9); }
          g.restore();
          if (t > bw.dur + (bw.skip ? 0 : 900)) endBigWin(); } }''')

# ---------- 7. reel landing bounce ----------
rep('''if (now >= stopAt[c]) { reelSpeed[c] = 0; SND.reel(); }''', '''if (now >= stopAt[c]) { reelSpeed[c] = 0; vLand[c] = now; SND.reel(); }''')

# ---------- 8. tap to skip the celebration ----------
rep('''    if (CB) cv.addEventListener("pointerdown", e => {''', '''    cv.addEventListener("pointerdown", () => { if (!bw) return; const t = performance.now() - bw.t0; if (!bw.skip && t < bw.dur * .72) { bw.skip = 1; bw.t0 = performance.now() - bw.dur * .72; bw.stage = bw.lvl; bw.stageT = performance.now(); } else endBigWin(); });
    if (CB) cv.addEventListener("pointerdown", e => {''')

# ---------- 9. spin: tumbling reels with a climbing multiplier ----------
rep('''      if (spinning || bonusUI) return; if (CB && !CB.pulling) pullHandle();''', '''      if (spinning || bonusUI || bw) return; if (CB && !CB.pulling) pullHandle();''')
rep("godRig();", "godRig(); if (rigFn) rigFn(grid);")
rep('''      lastWin = 0; updBar();
      await spinReels(''', '''      lastWin = 0; updBar(); mLad = null; ladI = 0; floats = [];
      await spinReels(''')
rep('''      let total = evaluate() * (free ? fsMult : 1);
      // ---------- features ----------
      if (M.feature === "cascade" || M.feature === "tumble") {''', '''      const kR = !god() ? rtpK() : 1;
      let total;
      if (TUMBLE) total = await tumbleRun(free, kR);
      else { total = evaluate() * (free ? fsMult : 1); if (VSM && total) popWins(free ? fsMult : 1, kR); }
      // ---------- features ----------
      if (!TUMBLE && (M.feature === "cascade" || M.feature === "tumble")) {''')
rep('''      if (total > 0) { setBal(CZ.bal + total); const x = total / betNow(); say(x >= 50 ? "MEGA WIN!" : x >= 15 ? "BIG WIN!" : `+${money(total)}`); SND.win(); burst(Math.min(80, 10 + x * 2)); }
      updBar();''', '''      if (total > 0) { setBal(CZ.bal + total); const x = total / betNow(); say(VSM ? `+${money(total)}` : x >= 50 ? "MEGA WIN!" : x >= 15 ? "BIG WIN!" : `+${money(total)}`); SND.win(); burst(Math.min(80, 10 + x * 2)); }
      updBar();
      if (VSM && total > 0) await bigWin(total);''')
rep('''    function pickBonus() {''', '''    const nonScatter = () => { wins = wins.filter(w => !w.scatter); return wins.reduce((a, w) => a + w.amt, 0); };
    function refill(gone, animate) { const now = performance.now();
      for (let c = 0; c < C; c++) { const keepR = []; for (let r = 0; r < R; r++) if (!gone.has(c + "," + r)) keepR.push(r); const k = R - keepR.length; if (!k) continue;
        const col = []; for (let i = 0; i < k; i++) col.push(pick()); keepR.forEach(r => col.push(grid[c][r])); grid[c] = col;
        if (animate) { const t0 = now + c * 45 / SPD, dur = 460 / SPD; for (let i = 0; i < k; i++) vAnim[c + "," + i] = { from: -k * cell - cell * .3, t0, dur }; keepR.forEach((r0, j) => { const nr = k + j; if (nr !== r0) vAnim[c + "," + nr] = { from: (r0 - nr) * cell, t0, dur }; }); } } }
    function goneOf() { const gone = new Set(); wins.forEach(w => { if (!w.scatter) w.cells.forEach(([c, r]) => { if (grid[c][r] !== M.scatter && grid[c][r] !== M.coin) gone.add(c + "," + r); }); }); return gone; }
    async function tumbleRun(free, kR) {
      const lad = free ? [2, 4, 6, 10] : [1, 2, 3, 5]; mLad = lad; ladI = 0; let total = 0, step = 0, bombs = 0, base = evaluate();
      while (wins.length && CZ.alive) {
        ladI = Math.min(step, lad.length - 1); const m = lad[ladI]; total += base * m;
        const gone = goneOf(); if (step) SND.win(); popWins(m, kR); await ws(step ? 800 : 950);
        if (!gone.size) break;
        popping = gone; popT = performance.now(); await ws(300); popping = null;
        refill(gone, true); SND.reel(); await ws(520 + C * 45);
        if (M.feature === "tumble") bombs += grid.flat().filter(x => x === M.bombSym).length;
        step++; evaluate(); base = nonScatter();
        if (step > 30) break;
      }
      if (step && wins.length === 0) ladI = Math.min(step, lad.length - 1);
      if (M.feature === "tumble" && bombs && total) { const bm = [2, 3, 5, 10][Math.min(3, bombs - 1)]; total *= bm; say(`Bomb ×${bm}!`); await ws(900); }
      return total;
    }
    function simTumble() { let t = 0, st = 0, b = evaluate(); const lad = [1, 2, 3, 5];
      while (wins.length && st < 30) { t += b * lad[Math.min(st, 3)]; const gone = goneOf(); if (!gone.size) break; refill(gone, false); st++; evaluate(); b = nonScatter(); }
      if (M.feature === "tumble" && st > 1) t *= 1.6; return t; }
    if (LS.get("ctdbg")) window.__sl = { bigWin, spin, popWins, rtpK, M, get wins() { return wins; }, set rig(f) { rigFn = f; } };
    function pickBonus() {''')

# RTP estimate must include the tumbles
rep('''pay += evaluate(); }''', '''pay += TUMBLE ? simTumble() : evaluate(); }''')
rep('''`FREE SPINS ${freeSpins}${fsMult > 1 ? " · ×" + fsMult : ""}`''', '''`FREE SPINS ${freeSpins}${fsMult > 1 && !TUMBLE ? " · ×" + fsMult : ""}`''')
# burst origin for video slots: from the reels, not above them
rep('''function burst(n) { const oy = CB ? CB.marq[1] + (CB.marq[3] - CB.marq[1]) * .16 : gy - 40;''', '''function burst(n) { const oy = CB ? CB.marq[1] + (CB.marq[3] - CB.marq[1]) * .16 : VSM ? gy + GH * .4 : gy - 40;''')

open(P, "w").write(s)
print("patched OK")
