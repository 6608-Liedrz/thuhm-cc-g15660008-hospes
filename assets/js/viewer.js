(() => {
const MMPX = 3.7795;
const root = document.getElementById('vw'), stage = document.getElementById('vw-stage'), cam = document.getElementById('vw-cam');
const q = s => root.querySelector(s), qa = s => [...root.querySelectorAll(s)];
const reduce = matchMedia('(prefers-reduced-motion: reduce)');
const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), c01 = v => clamp(v, 0, 1);
const easeIO = t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;

/* ---------- models ---------- */
const pocketEl = q('.vw-model[data-model="pocket"]');
const part = (el, n) => el.querySelector(`[data-part="${n}"]`);
const POCKET = {
  el: pocketEl, name: '口布', p: 1, tear: 0, hang: 0, cur: 3,
  apply(p) {
    const p3r = c01(p * 3), fl = c01(p3r / .4), p3 = c01((p3r - .4) / .6), bill = c01(p * 3 - 1), p1 = c01(p * 3 - 2);
    part(pocketEl, 'flap').style.transform = `translateZ(.3mm) rotateX(${180 * fl}deg)`;
    part(pocketEl, 'p3').style.transform = `translateZ(.6mm) rotateY(${-180 * (1 - p3)}deg)`;
    part(pocketEl, 'p1').style.transform = `translateZ(1.2mm) rotateY(${180 * (1 - p1)}deg)`;
    const b = part(pocketEl, 'bills');
    b.style.transform = `translateZ(.3mm) translateY(${-90 * (1 - bill)}mm)`; b.style.opacity = c01(bill * 4);
  },
  extent(p) {
    const p3r = c01(p * 3), fl = c01(p3r / .4), p3 = c01((p3r - .4) / .6), p1 = c01(p * 3 - 2);
    return { x0: -118 * (1 - p3), x1: 120 + 118 * (1 - p1), y0: 0, y1: 220 + 14 * (1 - fl) };
  }
};
part(pocketEl, 'p3').style.transformOrigin = '0mm 110mm';
part(pocketEl, 'p1').style.transformOrigin = '120mm 110mm';

const heartEl = q('.vw-model[data-model="heart"]');
/* 心形款：和三摺口袋同一種三摺結構，但封面鉸鏈在左（心形跨在封面與背面之間的摺線上）、口袋鉸鏈在右 */
const HEARTM = {
  el: heartEl, name: '心形', p: 1, tear: 0, cut2: 0, hang: 0, cur: 3,
  apply(p) {
    const p3r = c01(p * 3), fl = c01(p3r / .4), p3 = c01((p3r - .4) / .6), bill = c01(p * 3 - 1), p1 = c01(p * 3 - 2);
    part(heartEl, 'flap').style.transform = `translateZ(.3mm) rotateX(${180 * fl}deg)`;
    part(heartEl, 'p3').style.transform = `translateZ(.6mm) rotateY(${180 * (1 - p3)}deg)`;
    part(heartEl, 'p1').style.transform = `translateZ(1.2mm) rotateY(${-180 * (1 - p1)}deg)`;
    const b = part(heartEl, 'bills');
    const out = c01(this.cut2 / .4);   // 剪掉明細頁之前，鈔票先被客人抽出來
    b.style.transform = `translateZ(.3mm) translateY(${-90 * (1 - bill) - 150 * out}mm)`; b.style.opacity = c01(bill * 4) * (1 - out);
    // 剪下心形：先把兩層心形往左滑出口袋（a），再往前移、把背面那半張攤開成一整顆心（b）
    const torn = this.tear > .001, a = easeIO(c01(this.tear / .45)), bb = easeIO(c01((this.tear - .45) / .55));
    if (torn !== this._torn) { this._torn = torn; setHole(torn); }
    HC.card.style.transform = `translate3d(${-TEAR_X * a}mm,${-4 * bb}mm,${18 * bb}mm)`;
    HC.left.style.transform = `translateZ(-.15mm) rotateY(${180 * bb}deg)`;
    // 剪掉明細：口袋面（第 5 面）上心形與明細框的聯集被剪掉，那一塊往下掉、淡出
    const c2 = easeIO(c01((this.cut2 - .3) / .7)), on2 = this.cut2 > .001;
    if (on2 !== this._cut2) { this._cut2 = on2; setHole2(on2); }
    HC.dcard.style.transform = `translate3d(0,${46 * c2}mm,${22 * c2}mm) rotateX(${-14 * c2}deg)`;
    HC.dcard.style.opacity = 1 - c01((c2 - .55) / .45);
    // 掛上衣櫃桿：桿子沿 z 軸穿過心形缺口，停在缺口最高點
    const h = easeIO(this.hang);
    HC.rod.style.transform = `translate3d(${ROD.x}mm,${ROD.y}mm,${160 * (1 - h)}mm)`;
    HC.rodParts.forEach(e => { e.style.opacity = c01(this.hang * 3); });
    HC.rod.style.visibility = this.hang > .001 ? 'visible' : 'hidden';
  },
  extent(p) {
    const p3r = c01(p * 3), p3 = c01((p3r - .4) / .6), fl = c01(p3r / .4), p1 = c01(p * 3 - 2);
    const a = easeIO(c01(this.tear / .45)), bb = easeIO(c01((this.tear - .45) / .55));
    const x0 = -120 * (1 - p1), cx = -TEAR_X * a + Math.min(0, 94 * Math.cos(Math.PI * bb));
    return { x0: this.tear > .001 ? Math.min(x0, cx - 4) : x0, x1: 120 + 120 * (1 - p3), y0: -52 * easeIO(this.hang), y1: 220 + 14 * (1 - fl) + 36 * easeIO(c01((this.cut2 - .3) / .7)) };
  }
};
part(heartEl, 'p3').style.transformOrigin = '120mm 110mm';
part(heartEl, 'p1').style.transformOrigin = '0mm 110mm';

/* ---------- 心形剪裁：剪下的卡片、封面與背面的缺口、衣櫃桿 ---------- */
const TEAR_X = 104;
const HPTS = (() => { const n = (document.getElementById('h3-heart').getAttribute('d').match(/-?\d+(?:\.\d+)?/g) || []).map(Number), o = [];
  for (let i = 0; i + 1 < n.length; i += 2) o.push([n[i], n[i + 1]]); return o; })();
// 衣櫃桿停在缺口最高點（右半邊心形的頂端）
const ROD = (() => { let t = [52, 23]; HPTS.forEach(([x, y]) => { if (x > 0 && y < t[1]) t = [x, y]; }); return { x: t[0], y: t[1] + 4 }; })();
const hpath = mirror => 'M' + HPTS.map(([x, y]) => `${((mirror ? 120 - x : x) * MMPX).toFixed(1)},${(y * MMPX).toFixed(1)}`).join('L') + 'Z';
const H_IN = hpath(false), H_MI = hpath(true), RECT = `M0,0H${(120 * MMPX).toFixed(1)}V${(220 * MMPX).toFixed(1)}H0Z`;
// 正面那一面用心形原座標；背面那一面是鏡射（面板背面在本地座標裡左右相反）
const faceOf = (el, side) => el.querySelector(`.face.${side}`);
const HOLES = [['p1', 'front', H_IN], ['p1', 'back', H_MI], ['p2', 'front', H_IN], ['p2', 'back', H_MI]].map(([pt, sd, d]) => [faceOf(part(heartEl, pt), sd), d]);
function setHole(on) {
  HOLES.forEach(([f, d]) => { f.style.clipPath = on ? `path(evenodd,'${RECT}${d}')` : ''; });
  HC.card.style.visibility = on ? 'visible' : 'hidden';
}
const P3 = part(heartEl, 'p3'), HOLE_F = P3.dataset.holeF, HOLE_B = P3.dataset.holeB, RECT3 = `M0,0H${(120 * MMPX).toFixed(1)}V${(220 * MMPX).toFixed(1)}H0Z`;
function setHole2(on) {
  [['front', HOLE_F], ['back', HOLE_B]].forEach(([sd, d]) => { faceOf(P3, sd).style.clipPath = on ? `path(evenodd,'${RECT3}${d}')` : ''; });
  HC.dcard.style.visibility = on ? 'visible' : 'hidden';
}
const HC = (() => {
  const card = document.createElement('div'); card.className = 'piece'; card.dataset.part = 'hcard';
  card.style.cssText = 'left:0;top:0;width:0;height:0;visibility:hidden';
  const clone = (pt, tag) => {
    const c = part(heartEl, pt).cloneNode(true); c.dataset.part = tag; c.style.left = '0mm'; c.style.top = '0mm';
    c.querySelectorAll('clipPath[id]').forEach(cp => { const id = cp.id, nid = id + '-' + tag; cp.id = nid;
      c.querySelectorAll(`[clip-path="url(#${id})"]`).forEach(g => g.setAttribute('clip-path', `url(#${nid})`)); });
    faceOf(c, 'front').style.clipPath = `path('${H_IN}')`; faceOf(c, 'back').style.clipPath = `path('${H_MI}')`;
    return c;
  };
  const right = clone('p1', 'hcard-r'), left = clone('p2', 'hcard-l');
  right.style.transformOrigin = '0mm 110mm'; right.style.transform = 'translateZ(1.35mm)';
  left.style.transformOrigin = '0mm 110mm';
  card.append(left, right); heartEl.appendChild(card);
  const rod = document.createElement('div'); rod.className = 'piece vw-rod'; rod.dataset.part = 'rod'; rod.setAttribute('aria-hidden', 'true');
  rod.style.cssText = 'left:0;top:0;width:0;height:0;visibility:hidden';
  rod.innerHTML = '<i class="r1"></i><i class="r2"></i><i class="cap"></i>';
  heartEl.appendChild(rod);
  const dcard = P3.cloneNode(true); dcard.dataset.part = 'dcard'; dcard.style.visibility = 'hidden'; dcard.style.transform = '';
  faceOf(dcard, 'front').style.clipPath = `path('${HOLE_F}')`; faceOf(dcard, 'back').style.clipPath = `path('${HOLE_B}')`;
  heartEl.appendChild(dcard);
  return { card, right, left, rod, rodParts: [...rod.children], dcard };
})();
const MODELS = { pocket: POCKET, heart: HEARTM };

/* ---------- 尺寸標示：在模型上放看不見的定位點，再把線和字畫在螢幕座標，
   字永遠是正的、不會跟著 3D 變糊 ---------- */
const DIMS = {
  pocket: { x: [-118, 0, 120, 238], total: '攤平寬 356', w: ['118', '120', '118'] },
  heart: { x: [-120, 0, 120, 240], total: '攤平寬 360', w: ['120', '120', '120'] }
};
Object.entries(DIMS).forEach(([k, d]) => {
  const el = MODELS[k].el, mk = (x, y) => { const i = document.createElement('i'); i.className = 'vw-mk'; i.style.left = x + 'mm'; i.style.top = y + 'mm'; el.appendChild(i); return i; };
  d.top = d.x.map(x => mk(x, 0)); d.side = [0, 220, 234].map(y => mk(d.x[3], y));
});
const dimSvg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
dimSvg.setAttribute('class', 'vw-dims'); dimSvg.setAttribute('aria-hidden', 'true'); stage.appendChild(dimSvg);
function drawDims() {
  const show = dimsOn && M.p < .02; dimSvg.style.display = show ? '' : 'none'; if (!show) return;
  const d = DIMS[M === POCKET ? 'pocket' : 'heart'], r0 = stage.getBoundingClientRect(), small = stage.clientWidth < 620;
  const at = i => { const r = i.getBoundingClientRect(); return [r.left - r0.left, r.top - r0.top]; };
  const top = d.top.map(at), side = d.side.map(at), mid = [(top[0][0] + top[3][0]) / 2, (side[0][1] + side[1][1]) / 2];
  let h = '';
  const rule = (a, b, off, label, below) => {
    let nx = b[1] - a[1], ny = a[0] - b[0]; const L = Math.hypot(nx, ny) || 1; nx /= L; ny /= L;
    const m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]; if ((m[0] - mid[0]) * nx + (m[1] - mid[1]) * ny < 0) { nx = -nx; ny = -ny; }
    const p = [a[0] + nx * off, a[1] + ny * off], q = [b[0] + nx * off, b[1] + ny * off], t = 5;
    h += `<path d="M${p}L${q}M${p[0] - nx * t},${p[1] - ny * t}L${p[0] + nx * t},${p[1] + ny * t}M${q[0] - nx * t},${q[1] - ny * t}L${q[0] + nx * t},${q[1] + ny * t}"/>`;
    const c = [(p[0] + q[0]) / 2 + nx * 6, (p[1] + q[1]) / 2 + ny * 6], vert = Math.abs(nx) > Math.abs(ny), rows = label.split('|');
    rows.forEach((s, i) => { h += vert ? `<text x="${c[0]}" y="${c[1] + 5 + (i - (rows.length - 1) / 2) * 18}" text-anchor="${nx > 0 ? 'start' : 'end'}">${s}</text>` : `<text x="${c[0]}" y="${c[1] + (ny > 0 ? 14 : 0)}" text-anchor="middle">${s}</text>`; });
  };
  d.w.forEach((w, i) => rule(top[i], top[i + 1], 12, w));
  rule(top[0], top[3], 40, d.total + ' mm');
  rule(side[0], side[1], 12, '220'); rule(side[0], side[2], small ? 44 : 52, small ? '234' : '234|含黏貼片');
  dimSvg.innerHTML = h;
}
let dimsOn = false;
const extOf = p => M.extent(p);
function setDims(on) { dimsOn = on; const n = q('#vw-dimnote'); n.hidden = !on; n.textContent = M === POCKET ? '闔起 120 × 220 mm，攤平 356 × 234 mm，四周出血 3 mm' : '闔起 120 × 220 mm，攤平 360 × 234 mm，四周出血 3 mm'; const b = q('#vw-dims'); if (b) b.setAttribute('aria-pressed', on); extT = extOf(M.p); kick(); }
let M = HEARTM;

/* ---------- camera state: current (C) eases toward target (T) ---------- */
const HOME = { yaw: -22, pitch: 8, roll: 0, zoom: 1, px: 0, py: 0 };
const VIEWS = { front: { yaw: 0, pitch: 0, roll: 0 }, back: { yaw: 180, pitch: 0, roll: 0 }, angle: { yaw: -30, pitch: 18, roll: 0 }, hang: { yaw: -52, pitch: 10, roll: 0 } };
const C = { ...HOME }, T = { ...HOME };
let ext = M.extent(M.p), extT = { ...ext };
let spinning = false, inertia = null, fold = null, playing = false, raf = 0, last = 0, interacted = false;

const wrapTo = (cur, target) => cur + ((((target - cur) % 360) + 540) % 360 - 180);
function fitScale() {
  const W = stage.clientWidth, H = stage.clientHeight, w = (ext.x1 - ext.x0) * MMPX, h = (ext.y1 - ext.y0) * MMPX;
  if (dimsOn) return Math.min((W - (W < 620 ? 128 : 220)) / w, (H - 190) / h);
  return Math.min(W * .9 / w, H * .88 / h);
}
function draw() {
  const s = fitScale() * C.zoom, cx = (ext.x0 + ext.x1) / 2, cy = (ext.y0 + ext.y1) / 2;
  const ox = dimsOn ? (stage.clientWidth < 620 ? -34 : -40) : 0;
  cam.style.transform = `translate(${C.px + ox}px,${C.py}px) scale(${s}) rotateZ(${C.roll}deg) rotateX(${C.pitch}deg) rotateY(${C.yaw}deg) translate(${-cx}mm,${-cy}mm)`;
  const z = Math.round(C.zoom * 100) + '%', zv = q('#vw-zoomval');
  if (zv.textContent !== z) zv.textContent = z;
  const zoomed = T.zoom > 1.05; if (zoomed !== draw.zoomed) { draw.zoomed = zoomed; stage.classList.toggle('is-zoomed', zoomed); }
  if (CUT.on) CUT.place(s, cx, cy);
  drawDims();
}
function kick() { if (!raf) { last = performance.now(); raf = requestAnimationFrame(loop); } }
function loop(now) {
  const dt = Math.min(64, now - last); last = now; let busy = false;
  if (spinning) {
    if (reduce.matches) { spinning.acc = (spinning.acc || 0) + dt; if (spinning.acc > 1400) { spinning.acc = 0; T.yaw += 45; } }
    else T.yaw += dt * 360 / 16000;
    busy = true;
  }
  if (inertia) {
    T.yaw += inertia.vy * dt; T.pitch = clamp(T.pitch + inertia.vp * dt, -60, 60);
    const k = Math.exp(-dt / 240); inertia.vy *= k; inertia.vp *= k;
    if (Math.abs(inertia.vy) + Math.abs(inertia.vp) < .004) inertia = null; else busy = true;
  }
  if (fold) {
    const t = c01((now - fold.t0) / fold.dur); M[fold.key] = fold.from + (fold.to - fold.from) * (fold.key === 'p' ? easeIO(t) : t); M.apply(M.p); extT = extOf(M.p); syncRestore();
    if (t >= 1) { const done = fold.done; fold = null; done && done(); if (fold) busy = true; } else busy = true;
  }
  // ease current toward target (critically damped feel, no overshoot)
  const a = reduce.matches || dragging ? 1 : 1 - Math.exp(-dt / 110);
  for (const k in T) { const d = T[k] - C[k]; if (Math.abs(d) > 1e-3) { C[k] += d * a; busy = true; } else C[k] = T[k]; }
  for (const k in extT) { const d = extT[k] - ext[k]; if (Math.abs(d) > .01) { ext[k] += d * (reduce.matches ? 1 : 1 - Math.exp(-dt / 140)); busy = true; } else ext[k] = extT[k]; }
  draw(); updateViewPressed();
  raf = busy ? requestAnimationFrame(loop) : 0;
}
function updateViewPressed() {
  const n = v => ((v % 360) + 360) % 360;
  qa('[data-view]').forEach(b => { const v = VIEWS[b.dataset.view];
    b.setAttribute('aria-pressed', Math.abs(n(T.yaw) - n(v.yaw)) < .5 && Math.abs(n(T.pitch) - n(v.pitch)) < .5 && Math.abs(n(T.roll) - n(v.roll)) < .5 && !spinning); });
}

/* ---------- actions ---------- */
function stopMotion() { inertia = null; if (spinning) setSpin(false); }
function setSpin(on) { spinning = on ? { acc: 0 } : false; q('[data-act="spin"]').setAttribute('aria-pressed', !!on); kick(); }
function zoomAt(f, sx, sy) {
  const r = stage.getBoundingClientRect(), ox = r.width / 2, oy = r.height * .5;
  const z1 = T.zoom, z2 = clamp(z1 * f, 1, 4);
  if (sx === undefined) { sx = ox; sy = oy; }
  T.px = (sx - ox) - z2 * ((sx - ox) - T.px) / z1; T.py = (sy - oy) - z2 * ((sy - oy) - T.py) / z1;
  if (z2 <= 1.001) { T.px = 0; T.py = 0; }
  T.zoom = z2; kick();
}
function view(name) { CUT.stop(); stopMotion(); const v = VIEWS[name]; T.yaw = wrapTo(C.yaw, v.yaw); T.pitch = wrapTo(C.pitch, v.pitch); T.roll = wrapTo(C.roll, v.roll); kick(); }
function reset() { CUT.stop(); stopMotion(); T.yaw = wrapTo(C.yaw, HOME.yaw); T.pitch = wrapTo(C.pitch, HOME.pitch); T.roll = wrapTo(C.roll, HOME.roll); T.zoom = 1; T.px = 0; T.py = 0; kick(); }
const ACT = {
  spin: () => setSpin(!spinning), zin: () => zoomAt(1.35), zout: () => zoomAt(1 / 1.35), reset
};
qa('[data-act]').forEach(b => b.addEventListener('click', () => { hideHint(); if (!/^z/.test(b.dataset.act)) CUT.stop(); ACT[b.dataset.act](); kick(); }));
qa('[data-view]').forEach(b => b.addEventListener('click', () => { hideHint(); view(b.dataset.view); }));

/* ---------- 使用步驟：系辦準備（1–4）→ 貴賓收到後（5–6）；尺寸是另外的開關 ---------- */
const GROUPS = ['系辦準備', '貴賓收到後'];
function animTo(key, to, done, ms) {
  const from = M[key]; if (Math.abs(to - from) < 1e-4) { done && done(); return; }
  const dur = reduce.matches ? 1 : (ms || 420 + 900 * Math.abs(to - from));
  fold = { key, from, to, t0: performance.now(), dur, done }; kick();
}
// 復原：先拿掉衣櫃桿，再放回心形，最後放回明細頁
function restore(done) {
  if (M.hang > 1e-3) animTo('hang', 0, () => restore(done), 700);
  else if (M.tear > 1e-3) animTo('tear', 0, () => restore(done), 1300);
  else if (M.cut2 > 1e-3) animTo('cut2', 0, done, 1000);
  else done && done();
}
const foldTo = p => done => restore(() => animTo('p', p, done));
// 第一刀：打開封面、抽出鈔票，把整張明細頁剪掉（只剪口袋面）
function cutOut(done) {
  const go = () => animTo('p', 2 / 3, () => { view('front'); animTo('cut2', 1, done, 1500); });
  if (M.hang > 1e-3) animTo('hang', 0, () => cutOut(done), 700);
  else if (M.tear > 1e-3) animTo('tear', 0, () => cutOut(done), 1300);
  else go();
}
// 第二刀：闔上封面，沿心形剪下
function tearOut(done, byHand) {
  if (M.hang > 1e-3) { animTo('hang', 0, () => tearOut(done, byHand), 700); return; }
  const go = () => animTo('p', 1, () => { if (byHand && M.tear < 1e-3) CUT.start(done); else animTo('tear', 1, done, 1900); });
  if (M.cut2 < 1 - 1e-3) cutOut(go); else go();
}
function hangUp(done) { tearOut(() => { view('hang'); animTo('hang', 1, done, 1200); }); }
const PREP = [['攤平', foldTo(0)], ['摺成口袋', foldTo(1 / 3)], ['放入鈔票', foldTo(2 / 3)], ['蓋上封面', foldTo(1)]].map(([t, run]) => ({ t, g: 0, run }));
POCKET.steps = [...PREP, { t: '打開封面', g: 1, run: foldTo(2 / 3) }];
HEARTM.steps = [...PREP, { t: '剪掉明細頁', g: 1, run: cutOut }, { t: '剪下心形', g: 1, run: done => tearOut(done, !playing) }, { t: '掛上衣櫃桿', g: 1, run: hangUp }];

/* ---------- 沿線剪下心形：剪刀沿正面那半顆心的剪裁線走，剪過的線不會復原 ---------- */
const CUT = (() => {
  const svg = q('#vw-cut'), g = q('#vw-cut-g'), grip = q('#vw-grip'), bar = q('#vw-cutbar'), b1 = grip.querySelector('.b1'), b2 = grip.querySelector('.b2');
  // 正面看得到的是 x ≥ 0 的半顆心：從上緣的摺線剪到心尖
  const n = HPTS.length, first = HPTS.findIndex((p, i) => p[0] >= 0 && HPTS[(i + n - 1) % n][0] < 0);
  let pts = []; for (let i = 0; i < n; i++) { const p = HPTS[(Math.max(0, first) + i) % n]; if (p[0] >= 0) pts.push(p); }
  if (pts[0][1] > pts[pts.length - 1][1]) pts.reverse();
  const len = [0]; for (let i = 1; i < pts.length; i++) len.push(len[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
  const L = len[len.length - 1];
  const at = d => { let i = 1; while (i < len.length - 1 && len[i] < d) i++; const k = c01((d - len[i - 1]) / ((len[i] - len[i - 1]) || 1)), a = pts[i - 1], b = pts[i]; return { x: a[0] + (b[0] - a[0]) * k, y: a[1] + (b[1] - a[1]) * k }; };
  const upTo = d => 'M' + pts.filter((_, i) => len[i] < d).concat([[at(d).x, at(d).y]]).map(p => p.map(v => v.toFixed(2)).join(',')).join('L');
  g.querySelector('.todo').setAttribute('d', upTo(L));
  const self = { on: false }; let u = 0, m = null, done = null, held = false, auto = 0;
  const paint = () => {
    g.querySelector('.done').setAttribute('d', upTo(Math.max(.01, u)));
    if (m) {
      const p = at(u), a = at(Math.max(0, u - 1.5)), b = at(Math.min(L, u + 3)), ang = Math.atan2(b.y - a.y, b.x - a.x) * 180 / Math.PI, open = 13 + 11 * Math.cos(u * .42);
      grip.setAttribute('transform', `translate(${m.x + p.x * m.k} ${m.y + p.y * m.k})`);
      grip.querySelector('.sc').setAttribute('transform', `rotate(${ang})`);
      b1.setAttribute('transform', `rotate(${-open})`); b2.setAttribute('transform', `rotate(${open})`);
    }
    grip.setAttribute('aria-valuenow', Math.round(u / L * 100)); grip.setAttribute('aria-valuetext', `已剪開 ${Math.round(u / L * 100)}%`);
  };
  self.place = (s, cx, cy) => {
    const k = s * MMPX; m = { k, x: stage.clientWidth / 2 + C.px - cx * k, y: stage.clientHeight * .5 + C.py - cy * k };
    g.setAttribute('transform', `translate(${m.x} ${m.y}) scale(${k})`); paint();
  };
  const show = on => { self.on = on; svg.toggleAttribute('hidden', !on); bar.hidden = !on; stage.classList.toggle('is-cut', on); };
  self.stop = () => { if (!self.on) return; cancelAnimationFrame(auto); auto = 0; held = false; grip.classList.remove('on'); show(false); done = null; };
  self.start = cb => {
    stopMotion(); Object.entries({ ...VIEWS.front, zoom: 1, px: 0, py: 0 }).forEach(([k, v]) => { T[k] = k in VIEWS.front ? wrapTo(C[k], v) : v; });
    u = 0; done = cb; show(true); q('#vw-now').textContent = `${M.name}｜貴賓收到後：剪下心形`; kick();
  };
  const finish = () => { const cb = done; self.stop(); q('#vw-now').textContent = '剪好了，攤開是一整顆心'; animTo('tear', 1, cb, 1900); };
  const advance = d => { u = clamp(d, u, L); paint(); if (u >= L * .985) finish(); };
  const follow = e => {
    const r = stage.getBoundingClientRect(), x = (e.clientX - r.left - m.x) / m.k, y = (e.clientY - r.top - m.y) / m.k;
    let best = u, bd = 1e9;
    for (let d = u; d <= Math.min(L, u + L * .12); d += 1) { const p = at(d), q2 = Math.hypot(p.x - x, p.y - y); if (q2 < bd) { bd = q2; best = d; } }
    if (bd * m.k < 64) advance(best);   // 離線太遠就停著等，不會亂剪
  };
  grip.addEventListener('pointerdown', e => { e.preventDefault(); e.stopPropagation(); cancelAnimationFrame(auto); auto = 0; held = true; grip.setPointerCapture(e.pointerId); grip.classList.add('on'); });
  grip.addEventListener('pointermove', e => { if (!held) return; const list = e.getCoalescedEvents ? e.getCoalescedEvents() : []; for (const c of list.length ? list : [e]) { if (!self.on) break; follow(c); } });
  ['pointerup', 'pointercancel'].forEach(t => grip.addEventListener(t, () => { held = false; grip.classList.remove('on'); }));
  grip.addEventListener('keydown', e => { if (!['ArrowRight', 'ArrowDown', 'End'].includes(e.key)) return; e.preventDefault(); e.stopPropagation(); advance(e.key === 'End' ? L : u + L * .05); });
  q('#vw-autocut').addEventListener('click', () => {
    if (auto) return; if (reduce.matches) { finish(); return; }
    let t0 = performance.now(); const step = now => { const dt = Math.min(64, now - t0); t0 = now; auto = requestAnimationFrame(step); advance(u + L * dt / 2200); }; auto = requestAnimationFrame(step);
  });
  return self;
})();
{
  const go = document.getElementById('cut-start');
  if (go) go.addEventListener('click', () => {
    root.scrollIntoView({ behavior: reduce.matches ? 'auto' : 'smooth', block: 'start' });
    hideHint(); stopPlay(); setModel('heart'); setDims(false); fold = null;
    runStep(5); stage.focus({ preventScroll: true });
  });
}

function markStep(i) {
  M.cur = i;
  qa('.vw-step').forEach((b, j) => b.setAttribute('aria-pressed', j === i));
  if (i >= 0) { const st = M.steps[i]; q('#vw-now').textContent = `${M.name}｜${GROUPS[st.g]}：${st.t}`; }
}
function syncRestore() {
  const b = q('#vw-restore'); if (!b) return;
  const show = M === HEARTM && (HEARTM.tear > 1e-3 || HEARTM.cut2 > 1e-3);
  if (b.hidden === show) b.hidden = !show;
}
function runStep(i, done) { CUT.stop(); markStep(i); M.steps[i].run(done); }
function buildSteps() {
  const box = q('#vw-steps'); box.innerHTML = '';
  GROUPS.forEach((name, g) => {
    if (g) box.insertAdjacentHTML('beforeend', '<span class="vw-gsep" aria-hidden="true"><svg viewBox="0 0 16 16"><path d="M6 3.5 10.5 8 6 12.5"/></svg></span>');
    const grp = document.createElement('div'); grp.className = 'vw-group'; grp.setAttribute('role', 'group'); grp.setAttribute('aria-label', name);
    grp.innerHTML = `<span class="vw-gcap">${name}</span><div class="vw-grow"></div>`;
    const row = grp.lastChild;
    M.steps.forEach((st, i) => {
      if (st.g !== g) return;
      const b = document.createElement('button'); b.className = 'vw-step'; b.innerHTML = `<b>${i + 1}</b>${st.t}`;
      b.addEventListener('click', () => { stopPlay(); hideHint(); setDims(false); runStep(i); });
      row.appendChild(b);
    });
    box.appendChild(grp);
  });
  markStep(M.cur); syncRestore();
}
q('#vw-restore').addEventListener('click', () => { CUT.stop(); stopPlay(); hideHint(); setDims(false); markStep(3); restore(); });
q('#vw-dims').addEventListener('click', () => {
  stopPlay(); hideHint();
  if (dimsOn) { setDims(false); return; }
  setDims(true); stopMotion(); T.zoom = 1; T.px = 0; T.py = 0; view('front'); markStep(0); q('#vw-now').textContent = `${M.name}｜攤開看尺寸`;
  restore(() => animTo('p', 0));
});
function stopPlay() { playing = false; q('#vw-play span').textContent = '播放全程'; q('#vw-play svg').innerHTML = '<path d="M4 2.5v11l9-5.5z"/>'; }
q('#vw-play').addEventListener('click', () => {
  CUT.stop();
  hideHint();
  if (playing) { stopPlay(); fold = null; return; }
  playing = true; q('#vw-play span').textContent = '暫停'; q('#vw-play svg').innerHTML = '<path d="M4 3h3v10H4zM9 3h3v10H9z"/>';
  setDims(false);
  let i = 0;
  const pause = () => reduce.matches ? 1100 : 500;
  const next = () => {
    if (!playing) return;
    if (i >= M.steps.length) { stopPlay(); return; }
    runStep(i++, () => setTimeout(next, pause()));
  };
  markStep(0);
  restore(() => { if (M.p > 1e-3) animTo('p', 0, () => setTimeout(next, 350)); else next(); });
});

/* ---------- product switch ---------- */
function setModel(key, focusTab) {
  if (MODELS[key] === M) return; CUT.stop(); stopPlay(); fold = null;
  const old = M; M = MODELS[key];
  old.el.hidden = true; setTimeout(() => { if (old !== M) old.el.classList.add('is-gone'); }, reduce.matches ? 0 : 330);
  M.el.classList.remove('is-gone'); requestAnimationFrame(() => { M.el.hidden = false; });
  M.apply(M.p); setDims(false); extT = extOf(M.p);
  qa('.vw-tab').forEach(t => { const on = t.dataset.model === key; t.setAttribute('aria-selected', on); t.tabIndex = on ? 0 : -1; if (on && focusTab) t.focus(); });
  moveInd(); buildSteps(); kick();
}
function moveInd() {
  const t = q('.vw-tab[aria-selected="true"]'), ind = q('.vw-ind');
  ind.style.transform = `translateX(${t.offsetLeft}px) scaleX(${t.offsetWidth})`;
}
qa('.vw-tab').forEach(t => {
  t.addEventListener('click', () => setModel(t.dataset.model));
  t.addEventListener('keydown', e => { if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') { e.preventDefault(); setModel(t.dataset.model === 'pocket' ? 'heart' : 'pocket', true); } });
});
/* ---------- pointer gestures ---------- */
const pts = new Map(); let dragging = false, gesture = null, hist = [];
function hideHint() { if (!interacted) { interacted = true; q('#vw-hint').classList.add('off'); } }
function rotDelta(dx, dy, touch) { // 橫向拖過整個畫面約轉 200 度；手指上下滑留給頁面捲動
  const k = clamp(200 / stage.clientWidth, .2, .5);
  return [dx * k, touch ? 0 : -dy * k * .7];
}
stage.addEventListener('contextmenu', e => e.preventDefault());
stage.addEventListener('pointerdown', e => {
  if (CUT.on || e.target.closest('.vw-dock, .vw-restore, .vw-cutbar')) return;
  stage.setPointerCapture(e.pointerId); hideHint(); stopMotion();
  pts.set(e.pointerId, { x: e.clientX, y: e.clientY });
  dragging = true; hist = [];
  const pan = T.zoom > 1.05 ? !e.shiftKey : e.shiftKey || e.button === 2 || e.button === 1;
  gesture = pts.size === 1 ? { kind: pan ? 'pan' : 'orbit' } : twoStart();
  stage.classList.add(gesture.kind === 'pan' ? 'is-pan' : 'is-drag');
});
function twoStart() {
  const [a, b] = [...pts.values()];
  return { kind: 'pinch', d: Math.hypot(b.x - a.x, b.y - a.y), ang: Math.atan2(b.y - a.y, b.x - a.x), mx: (a.x + b.x) / 2, my: (a.y + b.y) / 2 };
}
stage.addEventListener('pointermove', e => {
  if (!pts.has(e.pointerId)) return;
  const p = pts.get(e.pointerId), dx = e.clientX - p.x, dy = e.clientY - p.y; p.x = e.clientX; p.y = e.clientY;
  if (gesture.kind === 'orbit') {
    const [dy_, dp] = rotDelta(dx, dy, e.pointerType === 'touch'); T.yaw += dy_; T.pitch = clamp(T.pitch + dp, -60, 60);
    hist.push({ t: performance.now(), y: T.yaw, p: T.pitch }); if (hist.length > 8) hist.shift();
  } else if (gesture.kind === 'pan') { T.px += dx; T.py += dy; }
  else if (pts.size === 2) {
    const [a, b] = [...pts.values()], d = Math.hypot(b.x - a.x, b.y - a.y), ang = Math.atan2(b.y - a.y, b.x - a.x), mx = (a.x + b.x) / 2, my = (a.y + b.y) / 2;
    const r = stage.getBoundingClientRect();
    zoomAt(d / gesture.d, mx - r.left, my - r.top);
    T.px += mx - gesture.mx; T.py += my - gesture.my;
    Object.assign(gesture, { d, ang, mx, my });
  }
  Object.assign(C, T); kick();
});
function endPointer(e) {
  if (!pts.has(e.pointerId)) return; pts.delete(e.pointerId);
  if (pts.size === 1) { gesture = { kind: 'orbit' }; hist = []; return; }
  if (pts.size) return;
  dragging = false; stage.classList.remove('is-drag', 'is-pan');
  if (gesture && gesture.kind === 'orbit' && hist.length > 2 && !reduce.matches) {
    const a = hist[0], b = hist[hist.length - 1], dt = b.t - a.t;
    if (dt > 0 && performance.now() - b.t < 90) { const vy = (b.y - a.y) / dt, vp = (b.p - a.p) / dt; if (Math.abs(vy) + Math.abs(vp) > .03) inertia = { vy: clamp(vy, -1.6, 1.6), vp: clamp(vp, -1.6, 1.6) }; }
  }
  gesture = null; kick();
}
stage.addEventListener('pointerup', endPointer); stage.addEventListener('pointercancel', endPointer);
stage.addEventListener('dblclick', e => {
  if (CUT.on || e.target.closest('.vw-dock')) return; hideHint();
  const r = stage.getBoundingClientRect();
  if (T.zoom < 1.3) zoomAt(2.4 / T.zoom, e.clientX - r.left, e.clientY - r.top); else { T.zoom = 1; T.px = 0; T.py = 0; kick(); }
});
let toast = 0;
stage.addEventListener('wheel', e => {
  if (!(e.ctrlKey || e.metaKey)) { // let the page scroll; explain how to zoom
    const h = q('#vw-hint'); if (!toast) { h.textContent = '按住 Ctrl（Mac：⌘）再滾動可縮放'; h.classList.remove('off'); }
    clearTimeout(toast); toast = setTimeout(() => { h.classList.add('off'); toast = 0; }, 1400); return;
  }
  e.preventDefault(); hideHint(); const r = stage.getBoundingClientRect();
  zoomAt(Math.exp(-e.deltaY * .0025), e.clientX - r.left, e.clientY - r.top);
}, { passive: false });

/* ---------- keyboard (instant, never animated) ---------- */
stage.addEventListener('keydown', e => {
  const k = e.key, map = { ArrowLeft: ['yaw', -15], ArrowRight: ['yaw', 15], ArrowUp: ['pitch', 15], ArrowDown: ['pitch', -15] };
  if (CUT.on && e.target !== stage) return;
  let hit = true; hideHint();
  if (CUT.on && (map[k] || k === '0' || k === ' ')) CUT.stop();
  if (map[k]) { stopMotion(); T[map[k][0]] += map[k][1]; T.pitch = clamp(T.pitch, -60, 60); }
  else if (k === '+' || k === '=') zoomAt(1.25); else if (k === '-' || k === '_') zoomAt(.8);
  else if (k === '0') reset(); else if (k === ' ') setSpin(!spinning);
  else hit = false;
  if (hit) { e.preventDefault(); Object.assign(C, T); kick(); }
});

/* 全螢幕看細節 */
{
  const b = q('#vw-full');
  if (!document.fullscreenEnabled) b.hidden = true;
  b.addEventListener('click', () => document.fullscreenElement ? document.exitFullscreen() : root.requestFullscreen());
  document.addEventListener('fullscreenchange', () => { const on = document.fullscreenElement === root; b.setAttribute('aria-pressed', on); b.lastChild.textContent = on ? '離開全螢幕' : '全螢幕'; kick(); });
}
/* 模型圖片：快捲到這裡、或按了相關按鈕才載入 */
const load = () => root.querySelectorAll('img[data-src]').forEach(i => { i.src = i.dataset.src; i.removeAttribute('data-src'); });
{ const o = new IntersectionObserver(es => { if (es.some(e => e.isIntersecting)) { load(); o.disconnect(); } }, { rootMargin: '1200px 0px' }); o.observe(stage); }
new ResizeObserver(kick).observe(stage);
addEventListener('resize', () => { moveInd(); kick(); });
reduce.addEventListener?.('change', kick);
if (matchMedia('(pointer: coarse)').matches) q('#vw-hint').textContent = '左右滑動旋轉・點兩下放大';
POCKET.apply(POCKET.p); HEARTM.apply(HEARTM.p); buildSteps(); moveInd(); draw(); kick();
// stop spinning when the viewer leaves the screen
new IntersectionObserver(es => es.forEach(en => { if (!en.isIntersecting && spinning) setSpin(false); })).observe(stage);
})();
