import { useEffect, useMemo, useRef, useState } from 'react';
import * as THREE from 'three';

// ---------- data (cm), from the verified one-board layout ----------
const BX = 30, BY = 8;
const BW = 244, BH = 122;
const FAN = 3.2;
const SH = '#a9743f', BD = '#e6d3ab';

const STRIPS = [
  { w: 32, y: 0.5 },
  { w: 29, y: 32.9 },
  { w: 35, y: 62.3 },
  { w: 19.4, y: 97.7 },
];
const RIP_LINES = [32.7, 62.1, 97.5];

const RAW = [
  [
    { code: 'SH-01', x: 0.5, w: 60, fin: '60 × 32', c: SH },
    { code: 'SH-01', x: 60.9, w: 60, fin: '60 × 32', c: SH },
    { code: 'SH-02', x: 121.3, w: 96.4, fin: '96.4 × 32', c: SH },
  ],
  [
    { code: 'SH-03', x: 0.5, w: 96.4, fin: '96.4 × 29', c: SH },
    { code: 'SH-03', x: 97.3, w: 96.4, fin: '96.4 × 29', c: SH },
  ],
  [
    { code: 'BD-01', x: 0.5, w: 50, h: 35, fin: '50 × 35', c: BD },
    { code: 'BD-01', x: 50.9, w: 50, h: 35, fin: '50 × 35', c: BD },
    { code: 'BD-02', x: 101.3, w: 36.4, h: 35, fin: '36.4 × 35', c: BD },
    { code: 'BD-03', x: 138.1, w: 36.4, h: 33, fin: '36.4 × 33', c: BD },
    { code: 'BD-03', x: 174.9, w: 36.4, h: 33, fin: '36.4 × 33', c: BD },
    { code: 'BD-08', x: 211.7, w: 30, h: 33.8, fin: '33.8 × 30', c: BD },
  ],
  [
    { code: 'BD-04', x: 0.5, w: 35.8, h: 19.4, fin: '35.8 × 19.4', c: BD },
    { code: 'BD-05', x: 36.7, w: 36.4, h: 6.6, fin: '36.4 × 6.6', c: BD },
    { code: 'BD-06', x: 73.5, w: 30, h: 15, fin: '30 × 15', c: BD },
    { code: 'BD-06', x: 103.9, w: 30, h: 15, fin: '30 × 15', c: BD },
    { code: 'BD-07', x: 134.3, w: 30.2, h: 15, fin: '30.2 × 15', c: BD },
    { code: 'BD-07', x: 164.9, w: 30.2, h: 15, fin: '30.2 × 15', c: BD },
  ],
];

const COLS = 9, TY = 150, ROWH = 22, COLW = 244 / COLS;
let flatIdx = 0;
const PIECES = [];
RAW.forEach((list, si) => {
  list.forEach((p) => {
    const h = p.h ?? STRIPS[si].w;
    const col = flatIdx % COLS, row = Math.floor(flatIdx / COLS);
    const sc = Math.min(24.5 / p.w, 16.5 / h);
    const sw = p.w * sc, sh = h * sc;
    const slot = {
      x: BX + col * COLW + (COLW - sw) / 2,
      y: TY + row * ROWH + (ROWH - 3 - sh) / 2,
      w: sw, h: sh,
    };
    PIECES.push({ ...p, h, strip: si, y: STRIPS[si].y, idx: flatIdx, slot });
    flatIdx++;
  });
});

// ---------- assembly step scripts ----------
const SHOE_STEPS = [
  ['Sides in', 'SH-01 ×2 upright — 60 cm tall, depth 32'],
  ['Bottom shelf', 'SH-03 — underside 12 cm, slipper gap below'],
  ['Middle shelf', 'SH-03 — underside 35.1 cm'],
  ['Top panel', 'SH-02 — between sides, top flush at 60 cm'],
  ['Fix + fill', 'glue bead each shelf end, then 3 screws per end (front · mid · back), pilot Ø 0.3 cm · shoes on'],
];
const BED_STEPS = [
  ['Sides in', 'BD-01 ×2 — full height to the floor'],
  ['Bottom board', 'BD-03 — drawer cavity above it'],
  ['Cubby floor', 'BD-03 — underside 21.8 cm'],
  ['Top shelf + guard', 'BD-02 shelf · BD-05 back rail (tray top)'],
  ['Drawer box', 'BD-08 bottom + BD-06 ×2 + BD-07 ×2 — glue corners, 2 pins/screws each, on 30 cm slides'],
  ['Drawer front', 'BD-04 inset · knob + lock · books in'],
];
const MATERIALS = [
  ['1×', 'MDF board', '244 × 122 × 1.8 cm — cut above'],
  ['≈80×', 'Wood screws', '0.4 × 3 cm — carcass + back'],
  ['1 pair', 'Drawer slides', '30 cm, side-mount'],
  ['1×', 'Knob + lock', 'for drawer front BD-04 (lock optional)'],
  ['≈7 m', 'Edge banding', '0.2 cm walnut, all front edges'],
  ['1×', 'Wood glue', 'every butt joint + drawer box'],
  ['1 set', 'Sandpaper', '120 + 180 grit'],
  ['1×', 'Stain + lacquer', 'walnut matte, 2 coats'],
  ['2×', 'Anti-tip straps', 'wall fixing — mandatory'],
];

const FIXING_STEPS = [
  ['Dry-fit first', 'Assemble without glue — check square, shadow gaps and drawer glide. Pencil-mark the 3 screw positions per shelf end on the inside face.'],
  ['Glue', 'Thin bead on shelf end grain + contact face, and on drawer-box corners. Wipe squeeze-out at once.'],
  ['Clamp & square', 'Clamp straight, check diagonals equal. Hold 20–30 min; full cure 24 h before loading.'],
  ['Pilot holes', 'Ø 0.3 cm through the side panel into the shelf end — prevents splitting.'],
  ['Screws 0.4 × 3 cm', '3 per shelf end — front · mid · back. Drive snug until the head seats; do not over-torque.'],
  ['Drawer & slides', 'Glue + 2 pins/screws per drawer corner. Slides: 4 screws per side, then test the glide.'],
];

const THREE_STEPS = [
  ['Lay out & dry-fit', 'Panels fly in and are checked square before any glue.'],
  ['Glue the shoe joints', 'Amber glue strips along each shelf contact face, then the shelves drop in.'],
  ['Clamp, drill & screw', 'Clamps hold each joint while pilot holes are drilled and screws driven — close-up.'],
  ['Shoes in', 'Ten pairs — sneakers, boots, heels and sandals — slippers below and a bonus pair on top.'],
  ['Bedside carcass', 'Same glue-first sequence: boards land on glued strips, guard rail on top.'],
  ['Bedside fixings', 'Pilot holes drilled, then screws at every shelf end — close-up again.'],
  ['Drawer box build', 'Bottom, sides and front/back assemble in front of the bedside; corners glued and screwed.'],
  ['Slides & glide test', 'Drawer slides into the cavity on its runners — then glides open.'],
];

// ---------- timeline ----------
function buildSegments() {
  const segs = [];
  let t = 0;
  const push = (s) => { s.start = t; s.end = t + s.dur; segs.push(s); t = s.end; };
  push({ type: 'intro', dur: 1.4 });
  for (let j = 0; j < 3; j++) push({ type: 'rip', j, dur: 1.7 });
  PIECES.forEach((p) => push({ type: 'cross', strip: p.strip, piece: p.idx, dur: 1.15 }));
  push({ type: 'cutEnd', dur: 1.4 });
  SHOE_STEPS.forEach((_, i) => push({ type: 'shoe', step: i, dur: i === 4 ? 2.4 : 1.7 }));
  BED_STEPS.forEach((_, i) => push({ type: 'bed', step: i, dur: i === 4 ? 2.4 : 1.8 }));
  push({ type: 'materials', dur: 7 });
  push({ type: 'fixings', dur: 12 });
  push({ type: 'three', dur: 36 });
  return { segs, total: t };
}

const clamp01 = (v) => Math.max(0, Math.min(1, v));
const ease = (p) => (p < 0.5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2);
const lerp = (a, b, p) => a + (b - a) * p;
const fmt = (v) => { const s = v.toFixed(1); return s.endsWith('.0') ? s.slice(0, -2) : s; };

const BLADE = Array.from({ length: 24 }, (_, i) => {
  const a = (i / 24) * Math.PI * 2;
  const r = i % 2 === 0 ? 2.7 : 2.05;
  return `${(Math.cos(a) * r).toFixed(2)},${(Math.sin(a) * r).toFixed(2)}`;
}).join(' ');

// progress (0..1 eased) of a named segment at time t
function segProg(segs, t, pred) {
  const s = segs.find(pred);
  if (!s) return 0;
  if (t >= s.end) return 1;
  if (t < s.start) return 0;
  return ease(clamp01((t - s.start) / s.dur));
}

// ---------------------------------------------------------------- scenes
function ShoeScene({ segs, t }) {
  const X0 = 44, Y0 = 16, S = 2, W = 200, H = 120, floor = Y0 + H;
  const e = SHOE_STEPS.map((_, i) => segProg(segs, t, (s) => s.type === 'shoe' && s.step === i));
  const shelfY = (zUnder) => floor - (zUnder + 1.8) * S;
  const shoePair = (cxcm, baseY, key) => [160, 390, 620, 850].includes(Math.round(cxcm * 10)) ? null : null;
  const oneShoe2D = (cx, topY, col, kind) => {
    const Wd = 9.2 * S;
    const x0 = X0 + cx * S - Wd / 2;
    if (kind === 'boot') {
      const Hb = 18 * S, Wb = 6.4 * S, sx = x0 + (Wd - Wb) / 2, Hf = 9 * S;
      return (
        <g>
          <rect x={sx} y={topY - Hb} width={Wb} height={Hb - Hf * 0.55} fill={col} stroke="#3c3428" strokeWidth="0.5" />
          <rect x={sx - 0.6} y={topY - Hb} width={Wb + 1.2} height={1.4 * S} fill="#2e2015" stroke="#3c3428" strokeWidth="0.4" />
          <line x1={x0 + Wd / 2} y1={topY - Hb + 1} x2={x0 + Wd / 2} y2={topY - Hf} stroke="#3c3428" strokeWidth="0.5" strokeOpacity="0.55" />
          <path d={`M ${x0} ${topY} L ${x0} ${topY - Hf * 0.5} Q ${x0} ${topY - Hf * 0.95} ${x0 + Wd / 2} ${topY - Hf} Q ${x0 + Wd} ${topY - Hf * 0.95} ${x0 + Wd} ${topY - Hf * 0.5} L ${x0 + Wd} ${topY} Z`} fill={col} stroke="#3c3428" strokeWidth="0.5" />
          <rect x={x0 - 0.5} y={topY - 1.5 * S} width={Wd + 1} height={1.5 * S} rx={1} fill="#3a2a1a" stroke="#3c3428" strokeWidth="0.4" />
        </g>
      );
    }
    if (kind === 'sandal') {
      return (
        <g>
          <path d={`M ${x0 + 1.5} ${topY - 2.2 * S} Q ${x0 + Wd / 2} ${topY - 6.8 * S} ${x0 + Wd - 1.5} ${topY - 2.2 * S}`} fill="none" stroke={col} strokeWidth="2.4" strokeLinecap="round" />
          <path d={`M ${x0 + 3} ${topY - 2.2 * S} Q ${x0 + Wd / 2} ${topY - 5.2 * S} ${x0 + Wd - 3} ${topY - 2.2 * S}`} fill="none" stroke={col} strokeWidth="1.8" strokeLinecap="round" />
          <line x1={x0 + Wd / 2} y1={topY - 2 * S} x2={x0 + Wd / 2} y2={topY - 4.6 * S} stroke={col} strokeWidth="1.6" />
          <rect x={x0 - 0.8} y={topY - 2.2 * S} width={Wd + 1.6} height={1 * S} rx={0.8} fill={col} stroke="#3c3428" strokeWidth="0.4" />
          <rect x={x0 - 1} y={topY - 1.4 * S} width={Wd + 2} height={1.4 * S} rx={1} fill="#b08954" stroke="#3c3428" strokeWidth="0.4" />
        </g>
      );
    }
    const H = 9.5 * S;
    return (
      <g>
        <path d={`M ${x0} ${topY} L ${x0} ${topY - H * 0.52} Q ${x0} ${topY - H * 0.94} ${x0 + Wd / 2} ${topY - H * 0.98} Q ${x0 + Wd} ${topY - H * 0.94} ${x0 + Wd} ${topY - H * 0.52} L ${x0 + Wd} ${topY} Z`} fill={col} stroke="#3c3428" strokeWidth="0.5" />
        <rect x={x0 - 0.5} y={topY - 1.7 * S} width={Wd + 1} height={1.7 * S} rx={1.2} fill="#f6f1e6" stroke="#3c3428" strokeWidth="0.4" />
        <path d={`M ${x0 + 2.2} ${topY - 5.4} Q ${x0 + Wd / 2} ${topY - 8.4} ${x0 + Wd - 2.2} ${topY - 5.4}`} fill="none" stroke="#ffffff" strokeOpacity="0.45" strokeWidth="0.8" />
        {[0.74, 0.64, 0.54].map((f) => (
          <line key={f} x1={x0 + Wd / 2 - 2.7} x2={x0 + Wd / 2 + 2.7} y1={topY - H * f} y2={topY - H * f} stroke="#f6f1e6" strokeWidth="1.1" strokeLinecap="round" />
        ))}
        <rect x={x0 + Wd / 2 - 1.4} y={topY - H * 1.0} width={2.8} height={H * 0.16} rx={1.2} fill={col} stroke="#3c3428" strokeWidth="0.4" />
      </g>
    );
  };
  const shoeAt = (cxcm, topY, col, key, kind) => (
    <g key={key}>
      {[-5.2, 5.2].map((dx) => (
        <g key={dx}>{oneShoe2D(cxcm + dx, topY, col, kind)}</g>
      ))}
    </g>
  );
  const colsB = ['#c0392b', '#7a4a28', '#16a6a0', '#e67e22'];
  const colsM = ['#e67e22', '#e91e7a', '#3a3a40', '#5c8a3c'];
  const kindsB = ['sneaker', 'boot', 'sneaker', 'sandal'];
  const kindsM = ['sandal', 'sneaker', 'boot', 'sneaker'];
  const dots = [];
  [12, 35.1, 58.2].forEach((z, si) => {
    [X0 + 1.8, X0 + W - 1.8].forEach((dx) => dots.push({ x: dx, y: shelfY(z) + 1.8, si }));
  });
  const shoeAlpha = clamp01((e[4] - 0.72) / 0.28);
  return (
    <svg viewBox="0 0 288 198" role="img" aria-label="Shoe rack assembly animation">
      <rect x={X0} y={Y0} width={W} height={H} fill="#faf6ec" stroke="#cbb98d" strokeDasharray="2 1.4" />
      <ellipse cx={X0 + W / 2} cy={floor + 6} rx={W * 0.62} ry={5} fill="#000" opacity="0.07" />
      {e[0] > 0 && <rect x={X0 + 3.6} y={Y0 + 3.6} width={W - 7.2} height={H - 7.2} fill="#ead9bd" opacity={e[0] * 0.85} />}
      {/* sides */}
      <g transform={`translate(${-64 * (1 - e[0])} 0)`}>
        <rect x={X0} y={Y0} width={3.6} height={H} fill="#8f5c36" stroke="#5f3d22" strokeWidth="0.6" />
      </g>
      <g transform={`translate(${64 * (1 - e[0])} 0)`}>
        <rect x={X0 + W - 3.6} y={Y0} width={3.6} height={H} fill="#8f5c36" stroke="#5f3d22" strokeWidth="0.6" />
      </g>
      {/* bottom shelf */}
      {e[1] > 0 && <rect x={X0 + 3.6} y={shelfY(12) + 36 * (1 - e[1])} width={W - 7.2} height={3.6} fill="#a06a42" stroke="#5f3d22" strokeWidth="0.6" />}
      {/* middle shelf */}
      {e[2] > 0 && <rect x={X0 + 3.6} y={shelfY(35.1) + 36 * (1 - e[2])} width={W - 7.2} height={3.6} fill="#a06a42" stroke="#5f3d22" strokeWidth="0.6" />}
      {/* top panel */}
      {e[3] > 0 && <rect x={X0 + 3.6} y={shelfY(58.2) - 30 * (1 - e[3])} width={W - 7.2} height={3.6} fill="#a06a42" stroke="#5f3d22" strokeWidth="0.6" />}
      {/* glue beads on shelf ends — appear as each shelf lands */}
      {[[1, 12], [2, 35.1], [3, 58.2]].map(([step, z]) => {
        const g = clamp01((e[step] - 0.6) / 0.4);
        if (g <= 0) return null;
        const off = step === 3 ? -30 * (1 - e[step]) : 36 * (1 - e[step]);
        return (
          <g key={z} fill="#e39a2d">
            {[0, 1, 2].map((k) => (
              <g key={k} opacity={clamp01(g * 3 - k)}>
                <circle cx={X0 + 4.1} cy={shelfY(z) + off + 0.9 + k * 0.9} r="0.55" />
                <circle cx={X0 + W - 4.1} cy={shelfY(z) + off + 0.9 + k * 0.9} r="0.55" />
              </g>
            ))}
          </g>
        );
      })}
      {/* shoes + slippers */}
      {shoeAlpha > 0 && (
        <g opacity={shoeAlpha}>
          {[16, 39, 62, 85].map((cx, i) => shoeAt(cx, shelfY(12), colsB[i], `b${i}`, kindsB[i]))}
          {[16, 39, 62, 85].map((cx, i) => shoeAt(cx, shelfY(35.1), colsM[i], `m${i}`, kindsM[i]))}
          {[30, 70].map((cx) => {
            const sw = 17;
            return (
              <g key={cx}>
                <path d={`M ${X0 + cx * S - sw / 2} ${floor} L ${X0 + cx * S - sw / 2} ${floor - 3} Q ${X0 + cx * S} ${floor - 7.5} ${X0 + cx * S + sw / 2} ${floor - 3} L ${X0 + cx * S + sw / 2} ${floor} Z`} fill="#d9c6a8" stroke="#8a7350" strokeWidth="0.5" />
                <rect x={X0 + cx * S - sw / 2 - 0.5} y={floor - 1.6} width={sw + 1} height={1.6} rx={0.8} fill="#efe6d4" stroke="#8a7350" strokeWidth="0.4" />
              </g>
            );
          })}
        </g>
      )}
      {/* pilot holes first, then screws driven in */}
      {dots.map((d, i) => {
        const hp = clamp01(e[4] * 7 - i * 0.55);
        const sp = clamp01(e[4] * 7 - 2.4 - i * 0.55);
        if (hp <= 0) return null;
        return (
          <g key={i}>
            {sp <= 0 && <circle cx={d.x} cy={d.y} r={0.9 * hp} fill="#33241a" />}
            {hp > 0 && hp < 1 && sp <= 0 && (
              <g transform={`translate(${d.x} ${d.y}) rotate(${(t * 900) % 360})`}>
                <circle r="2.6" fill="none" stroke="#6b6b6b" strokeWidth="0.6" strokeDasharray="2.2 1.6" />
                <path d="M -2.6 0 H 2.6 M 0 -2.6 V 2.6" stroke="#6b6b6b" strokeWidth="0.5" />
              </g>
            )}
            {sp > 0 && (
              <g transform={`translate(${d.x} ${d.y}) rotate(${(1 - sp) * 720})`}>
                <circle r={1.7 * sp} fill="#9c3d2c" stroke="#fff" strokeWidth="0.35" />
                {sp > 0.4 && <path d={`M ${-1.7 * sp * 0.62} 0 H ${1.7 * sp * 0.62} M 0 ${-1.7 * sp * 0.62} V ${1.7 * sp * 0.62}`} stroke="#fff" strokeWidth="0.45" />}
              </g>
            )}
          </g>
        );
      })}
      {/* dims */}
      <line x1={X0} y1={floor + 12} x2={X0 + W} y2={floor + 12} stroke="#333" strokeWidth="0.5" />
      <line x1={X0} y1={floor + 9} x2={X0} y2={floor + 15} stroke="#333" strokeWidth="0.5" />
      <line x1={X0 + W} y1={floor + 9} x2={X0 + W} y2={floor + 15} stroke="#333" strokeWidth="0.5" />
      <text x={X0 + W / 2} y={floor + 21} textAnchor="middle" fontSize="4" fontWeight="bold" fill="#222">100 cm</text>
      <line x1={X0 + W + 12} y1={Y0} x2={X0 + W + 12} y2={floor} stroke="#333" strokeWidth="0.5" />
      <line x1={X0 + W + 9} y1={Y0} x2={X0 + W + 15} y2={Y0} stroke="#333" strokeWidth="0.5" />
      <line x1={X0 + W + 9} y1={floor} x2={X0 + W + 15} y2={floor} stroke="#333" strokeWidth="0.5" />
      <text x={X0 + W + 19} y={(Y0 + floor) / 2} textAnchor="middle" fontSize="4" fontWeight="bold" fill="#222"
        transform={`rotate(-90 ${X0 + W + 19} ${(Y0 + floor) / 2})`}>60 cm</text>
      {e[2] > 0.4 && (
        <text x={X0 + 8} y={shelfY(35.1) - 8} fontSize="3.4" fontWeight="bold" fill="#5f3d22" opacity={e[2]}>
          shelf 96.4 × 29
        </text>
      )}
      {e[1] > 0.6 && (
        <g fontSize="3.3" fill="#4a3a26">
          <circle cx={X0 + 2} cy={167} r="1" fill="#e39a2d" />
          <text x={X0 + 5} y={168.2}>Wood glue — bead on shelf end + side face, clamp, wipe squeeze-out</text>
        </g>
      )}
      {e[4] > 0.05 && (
        <g fontSize="3.3" fill="#4a3a26">
          <g transform={`translate(${X0 + 2} 176)`}>
            <circle r="1.3" fill="#9c3d2c" stroke="#fff" strokeWidth="0.3" />
            <path d="M -0.8 0 H 0.8 M 0 -0.8 V 0.8" stroke="#fff" strokeWidth="0.35" />
          </g>
          <text x={X0 + 5} y={177.2}>Screws 0.4 × 3 cm — 3 per end (front · mid · back), pilot Ø 0.3 cm first</text>
        </g>
      )}
      {e[4] > 0.02 && e[4] < 0.6 && (
        <g fontSize="3.3" fill="#4a3a26">
          <circle cx={X0 + 2} cy={185} r="0.9" fill="#33241a" />
          <text x={X0 + 5} y={186.2}>Dark dots = pilot holes Ø 0.3 cm, drilled before screwing</text>
        </g>
      )}
    </svg>
  );
}

function BedScene({ segs, t }) {
  const X0 = 92, Y0 = 20, S = 2.6, W = 104, H = 130, floor = Y0 + H;
  const e = BED_STEPS.map((_, i) => segProg(segs, t, (s) => s.type === 'bed' && s.step === i));
  const raw4 = (() => {
    const s = segs.find((x) => x.type === 'bed' && x.step === 4);
    if (!s || t < s.start) return 0;
    return clamp01((t - s.start) / s.dur);
  })();
  const topShelfE = ease(clamp01(e[3] * 2));
  const guardE = ease(clamp01(e[3] * 2 - 0.7));
  const frontE = ease(clamp01(e[5] * 1.8));
  const knobE = clamp01(e[5] * 2 - 0.9);
  const zY = (zTop) => floor - zTop * S;
  const innerX = X0 + 1.8 * S, innerW = 36.4 * S;
  const boxE = [ease(clamp01(raw4 * 2)), ease(clamp01(raw4 * 2 - 0.5)), ease(clamp01(raw4 * 2 - 1))];
  const IX = 222, IY = 62, IS = 0.92; // drawer-box top-view inset
  return (
    <svg viewBox="0 0 288 198" role="img" aria-label="Bedside table assembly animation">
      <rect x={X0} y={Y0} width={W} height={H} fill="#faf6ec" stroke="#cbb98d" strokeDasharray="2 1.4" />
      <ellipse cx={X0 + W / 2} cy={floor + 5} rx={W * 0.62} ry={4.5} fill="#000" opacity="0.07" />
      {e[0] > 0 && <rect x={innerX} y={Y0 + 4} width={innerW} height={H - 9} fill="#eee3cb" opacity={e[0] * 0.9} />}
      <g transform={`translate(${-52 * (1 - e[0])} 0)`}>
        <rect x={X0} y={Y0} width={1.8 * S} height={H} fill="#e0cda6" stroke="#8a7350" strokeWidth="0.6" />
      </g>
      <g transform={`translate(${52 * (1 - e[0])} 0)`}>
        <rect x={X0 + W - 1.8 * S} y={Y0} width={1.8 * S} height={H} fill="#e0cda6" stroke="#8a7350" strokeWidth="0.6" />
      </g>
      {e[1] > 0 && <rect x={innerX} y={floor - 1.8 * S + 20 * (1 - e[1])} width={innerW} height={1.8 * S} fill="#f4ecd8" stroke="#8a7350" strokeWidth="0.6" />}
      {e[2] > 0 && <rect x={innerX} y={floor - 23.6 * S + 20 * (1 - e[2])} width={innerW} height={1.8 * S} fill="#f4ecd8" stroke="#8a7350" strokeWidth="0.6" />}
      {e[3] > 0 && <rect x={innerX} y={floor - 43.4 * S - 22 * (1 - topShelfE)} width={innerW} height={1.8 * S} fill="#f4ecd8" stroke="#8a7350" strokeWidth="0.6" />}
      {/* glue beads + screw heads at each shelf end */}
      {[
        { step: 1, cy: floor - 0.9 * S, off: 20 * (1 - e[1]) },
        { step: 2, cy: floor - 22.7 * S, off: 20 * (1 - e[2]) },
        { step: 3, cy: floor - 42.5 * S, off: -22 * (1 - topShelfE) },
      ].map(({ step, cy, off }, i) => {
        const eStep = step === 3 ? topShelfE : e[step];
        const g = clamp01((eStep - 0.7) / 0.3);
        const hp = clamp01((e[step] - 0.8) / 0.08);
        const sc = clamp01((e[step] - 0.88) / 0.12);
        if (g <= 0 && hp <= 0 && sc <= 0) return null;
        return (
          <g key={i}>
            {g > 0 && (
              <g opacity={g} fill="#e39a2d">
                {[0, 1, 2].map((k) => (
                  <g key={k}>
                    <circle cx={innerX + 0.5} cy={cy + off - 0.5 * S + k * 0.5 * S} r={0.22 * S} />
                    <circle cx={innerX + innerW - 0.5} cy={cy + off - 0.5 * S + k * 0.5 * S} r={0.22 * S} />
                  </g>
                ))}
              </g>
            )}
            {hp > 0 && sc <= 0 && (
              <g>
                {[X0 + 0.9 * S, X0 + W - 0.9 * S].map((sx, j) => (
                  <circle key={j} cx={sx} cy={cy + off} r={0.3 * S * hp} fill="#33241a" />
                ))}
                {hp < 1 && (
                  <g transform={`translate(${X0 + 0.9 * S} ${cy + off}) rotate(${(t * 900) % 360})`}>
                    <circle r={0.85 * S} fill="none" stroke="#6b6b6b" strokeWidth="0.5" strokeDasharray="2.2 1.6" />
                  </g>
                )}
              </g>
            )}
            {sc > 0 && (
              <g opacity={sc}>
                {[X0 + 0.9 * S, X0 + W - 0.9 * S].map((sx, j) => (
                  <g key={j} transform={`translate(${sx} ${cy + off}) rotate(${(1 - sc) * 540})`}>
                    <circle r={0.55 * S * sc} fill="#9c3d2c" stroke="#fff" strokeWidth="0.3" />
                    {sc > 0.55 && <path d={`M ${-0.34 * S} 0 H ${0.34 * S} M 0 ${-0.34 * S} V ${0.34 * S}`} stroke="#fff" strokeWidth="0.35" />}
                  </g>
                ))}
              </g>
            )}
          </g>
        );
      })}
      {e[4] > 0 && <rect x={innerX} y={floor - 50 * S - 22 * (1 - guardE)} width={innerW} height={6.6 * S} fill="#e2d0ac" stroke="#a98f5f" strokeWidth="0.6" />}
      {/* books in cubby */}
      {e[3] > 0.75 && (
        <g opacity={clamp01((e[3] - 0.75) / 0.25)}>
          {[[44, 34, '#40506b'], [84, 27, '#b3543f'], [117, 31, '#77815c']].map(([bx, bw, col], i) => (
            <rect key={i} x={X0 + bx / 10 * S} y={floor - 38.6 * S} width={bw / 10 * S} height={15 * S} fill={col} stroke="#3c3428" strokeWidth="0.5" />
          ))}
        </g>
      )}
      {/* drawer cavity slides */}
      {boxE[0] > 0 && (
        <g opacity={boxE[0]}>
          <rect x={innerX} y={floor - 13 * S} width={1.2 * S} height={4 * S} fill="#9aa3ab" stroke="#555" strokeWidth="0.4" />
          <rect x={innerX + innerW - 1.2 * S} y={floor - 13 * S} width={1.2 * S} height={4 * S} fill="#9aa3ab" stroke="#555" strokeWidth="0.4" />
          {boxE[0] > 0.8 && (
            <g fill="#9c3d2c" stroke="#fff" strokeWidth="0.3">
              <circle cx={innerX + 0.6 * S} cy={floor - 12 * S} r={0.45 * S} />
              <circle cx={innerX + 0.6 * S} cy={floor - 10 * S} r={0.45 * S} />
              <circle cx={innerX + innerW - 0.6 * S} cy={floor - 12 * S} r={0.45 * S} />
              <circle cx={innerX + innerW - 0.6 * S} cy={floor - 10 * S} r={0.45 * S} />
            </g>
          )}
        </g>
      )}
      {/* drawer box top-view inset */}
      {e[4] > 0 && (
        <g>
          <text x={IX + 13} y={IY - 16 * IS - 3} textAnchor="middle" fontSize="3.2" fontWeight="bold" fill="#5d4a2e">DRAWER BOX (top)</text>
          <rect x={IX} y={IY} width={33.8 * IS} height={30 * IS} fill="#d9c6a8" fillOpacity={boxE[0]} stroke="#8a7350" strokeWidth="0.6" />
          {boxE[0] > 0.3 && <text x={IX + 16.9 * IS} y={IY + 15 * IS + 1.2} textAnchor="middle" fontSize="3" fill="#5d4a2e" opacity={boxE[0]}>BD-08</text>}
          <rect x={IX - 1.8 * IS - 16 * (1 - boxE[1])} y={IY} width={1.8 * IS} height={30 * IS} fill="#c9a86a" stroke="#8a7350" strokeWidth="0.5" opacity={boxE[1]} />
          <rect x={IX + 33.8 * IS + 16 * (1 - boxE[1])} y={IY} width={1.8 * IS} height={30 * IS} fill="#c9a86a" stroke="#8a7350" strokeWidth="0.5" opacity={boxE[1]} />
          <rect x={IX + (33.8 - 30.2) / 2 * IS} y={IY - 1.8 * IS - 13 * (1 - boxE[2])} width={30.2 * IS} height={1.8 * IS} fill="#c9a86a" stroke="#8a7350" strokeWidth="0.5" opacity={boxE[2]} />
          <rect x={IX + (33.8 - 30.2) / 2 * IS} y={IY + 30 * IS + 13 * (1 - boxE[2])} width={30.2 * IS} height={1.8 * IS} fill="#c9a86a" stroke="#8a7350" strokeWidth="0.5" opacity={boxE[2]} />
          {boxE[2] > 0.4 && (
            <g opacity={clamp01((boxE[2] - 0.4) / 0.6)} fill="#e39a2d">
              {[[IX + 1.8 * IS, IY + 1.8 * IS], [IX + 33.8 * IS - 1.8 * IS, IY + 1.8 * IS], [IX + 1.8 * IS, IY + 30 * IS - 1.8 * IS], [IX + 33.8 * IS - 1.8 * IS, IY + 30 * IS - 1.8 * IS]].map(([cx, cy], i) => (
                <circle key={i} cx={cx} cy={cy} r="1" />
              ))}
            </g>
          )}
          {boxE[2] > 0.55 && [[IX + 1.8 * IS, IY + 1.8 * IS], [IX + 33.8 * IS - 1.8 * IS, IY + 1.8 * IS], [IX + 1.8 * IS, IY + 30 * IS - 1.8 * IS], [IX + 33.8 * IS - 1.8 * IS, IY + 30 * IS - 1.8 * IS]].map(([cx, cy], i) => {
            const sp = clamp01((boxE[2] - 0.55) * 5 - i * 0.7);
            return sp > 0 ? (
              <g key={i} transform={`translate(${cx} ${cy}) rotate(${(1 - sp) * 720})`}>
                <circle r={1.1 * sp} fill="#9c3d2c" stroke="#fff" strokeWidth="0.3" />
                {sp > 0.4 && <path d="M -0.7 0 H 0.7 M 0 -0.7 V 0.7" stroke="#fff" strokeWidth="0.35" />}
              </g>
            ) : null;
          })}
          {boxE[2] > 0.3 && (
            <>
              <text x={IX - 5} y={IY + 15 * IS} textAnchor="middle" fontSize="2.7" fill="#5d4a2e" transform={`rotate(-90 ${IX - 5} ${IY + 15 * IS})`} opacity={boxE[1]}>BD-06 ×2</text>
              <text x={IX + 16.9 * IS} y={IY - 4} textAnchor="middle" fontSize="2.7" fill="#5d4a2e" opacity={boxE[2]}>BD-07 ×2</text>
            </>
          )}
        </g>
      )}
      {/* drawer front + knob/lock */}
      {e[5] > 0 && (
        <g transform={`translate(0 ${30 * (1 - frontE)})`}>
          <rect x={X0 + 0.3 * S} y={floor - 21.5 * S} width={35.8 * S} height={19.4 * S} fill="#e6d3ab" stroke="#8a7350" strokeWidth="0.8" />
          {frontE > 0.7 && (
            <text x={X0 + 20 * S} y={floor - 4.5 * S} textAnchor="middle" fontSize="3.2" fontWeight="bold" fill="#7a5c2e" opacity={clamp01((frontE - 0.7) / 0.3)}>
              35.8 × 19.4
            </text>
          )}
        </g>
      )}
      {knobE > 0 && (
        <g opacity={knobE}>
          <circle cx={X0 + W / 2} cy={floor - 10.5 * S} r={1.7 * S * knobE} fill="#f8f3e8" stroke="#6b5836" strokeWidth="0.7" />
          <circle cx={X0 + W / 2} cy={floor - 16.5 * S} r={1.1 * S * knobE} fill="#b8b0a0" stroke="#6b5836" strokeWidth="0.6" />
        </g>
      )}
      {e[2] > 0.5 && (
        <text x={X0 + W - 8} y={floor - 32 * S} fontSize="3.2" fontWeight="bold" fill="#7a5c2e" opacity={clamp01((e[2] - 0.5) / 0.5)}>cubby 18</text>
      )}
      {/* dims */}
      <line x1={X0} y1={floor + 11} x2={X0 + W} y2={floor + 11} stroke="#333" strokeWidth="0.5" />
      <text x={X0 + W / 2} y={floor + 19} textAnchor="middle" fontSize="4" fontWeight="bold" fill="#222">40 cm</text>
      <line x1={X0 + W + 11} y1={Y0} x2={X0 + W + 11} y2={floor} stroke="#333" strokeWidth="0.5" />
      <text x={X0 + W + 17} y={(Y0 + floor) / 2} textAnchor="middle" fontSize="4" fontWeight="bold" fill="#222"
        transform={`rotate(-90 ${X0 + W + 17} ${(Y0 + floor) / 2})`}>50 cm</text>
      {e[1] > 0.7 && (
        <g fontSize="3.3" fill="#4a3a26">
          <circle cx="24" cy="180" r="1" fill="#e39a2d" />
          <text x="27" y="181.2">Glue bead — shelf ends + drawer corners, clamp &amp; wipe</text>
        </g>
      )}
      {e[3] > 0.5 && (
        <g fontSize="3.3" fill="#4a3a26">
          <g transform="translate(24 189)">
            <circle r="1.3" fill="#9c3d2c" stroke="#fff" strokeWidth="0.3" />
            <path d="M -0.8 0 H 0.8 M 0 -0.8 V 0.8" stroke="#fff" strokeWidth="0.35" />
          </g>
          <text x="27" y="190.2">Screws 0.4 × 3 cm — 3 per shelf end, pilot Ø 0.3 cm · slides 4 per side</text>
        </g>
      )}
    </svg>
  );
}

function MaterialsShow({ segs, t }) {
  const s = segs.find((x) => x.type === 'materials');
  const mp = s ? ease(clamp01((t - s.start) / s.dur)) : 0;
  return (
    <div className="mats">
      {MATERIALS.map(([big, name, desc], i) => {
        const o = clamp01(mp * 2.2 - i * 0.13);
        return (
          <div key={name} className="matcard" style={{ opacity: o, transform: `translateY(${16 * (1 - o)}px)` }}>
            <div className="matbig">{big}</div>
            <div className="matname">{name}</div>
            <div className="matdesc">{desc}</div>
          </div>
        );
      })}
    </div>
  );
}

function FixingsShow({ segs, t }) {
  const s = segs.find((x) => x.type === 'fixings');
  const rp = s ? clamp01((t - s.start) / s.dur) : 0;
  const stepIdx = Math.min(5, Math.floor(rp * 6));
  const local = clamp01(rp * 6 - stepIdx);
  const shoeShelves = [12, 35.1, 58.2]; // underside heights, cm
  const bedShelves = [0, 21.8, 41.6]; // underside heights, cm
  const shoePts = shoeShelves.flatMap((z, i) => [64, 81.6, 99.2].map((x, j) => ({ x, y: 114 - (z + 0.9) * 1.6, idx: i * 3 + j })));
  const bedPts = bedShelves.flatMap((z, i) => [24.2, 43.8, 63.3].map((x, j) => ({ x, y: 107 - (z + 0.9) * 1.7, idx: i * 3 + j })));
  const holeProg = (idx) => (stepIdx < 3 ? 0 : stepIdx === 3 ? clamp01(local * 9 - idx) : 1);
  const screwProg = (idx) => (stepIdx < 4 ? 0 : stepIdx === 4 ? clamp01(local * 9 - idx) : 1);
  const drawerScrewProg = (i) => (stepIdx < 4 ? 0 : stepIdx === 4 ? clamp01(local * 8 - 4.4 - i * 0.8) : 1);
  const beadProg = (row) => (stepIdx === 0 ? 0 : stepIdx === 1 ? clamp01(local * 3 - row) : 1);
  const clampO = stepIdx < 2 ? 0 : stepIdx === 2 ? local : 0.55;
  const squeezeO = (row) => {
    if (stepIdx < 2) return 0;
    if (stepIdx < 5) return 0.85;
    return 0.85 * (1 - clamp01(local * 3 - row));
  };
  const pointMark = (pt, key) => {
    const hp = holeProg(pt.idx);
    const sp = screwProg(pt.idx);
    const markO = stepIdx === 0 ? local : hp <= 0 ? 1 : 0;
    return (
      <g key={key}>
        {markO > 0 && hp <= 0 && (
          <g opacity={markO} stroke="#555" strokeWidth="0.7">
            <line x1={pt.x - 3} y1={pt.y} x2={pt.x + 3} y2={pt.y} />
            <line x1={pt.x} y1={pt.y - 3} x2={pt.x} y2={pt.y + 3} />
          </g>
        )}
        {hp > 0 && sp <= 0 && <circle cx={pt.x} cy={pt.y} r={1.7 * hp} fill="#33241a" />}
        {stepIdx === 3 && hp > 0 && hp < 1 && (
          <g transform={`translate(${pt.x} ${pt.y}) rotate(${(t * 900) % 360})`}>
            <circle r="3.6" fill="none" stroke="#6b6b6b" strokeWidth="0.9" strokeDasharray="3 2.2" />
            <path d="M -3.6 0 H 3.6 M 0 -3.6 V 3.6" stroke="#6b6b6b" strokeWidth="0.7" />
          </g>
        )}
        {sp > 0 && (
          <g transform={`translate(${pt.x} ${pt.y}) rotate(${(1 - sp) * 720})`}>
            <circle r={2.3 * sp} fill="#9c3d2c" stroke="#fff" strokeWidth="0.5" />
            {sp > 0.4 && <path d="M -1.4 0 H 1.4 M 0 -1.4 V 1.4" stroke="#fff" strokeWidth="0.6" />}
          </g>
        )}
      </g>
    );
  };
  const activeRow = Math.min(2, Math.floor(local * 3));
  const shoeY = (z) => 114 - z * 1.6;
  const bedY = (z) => 107 - z * 1.7;
  const drawerO = stepIdx === 0 ? 0 : stepIdx === 1 ? local : 1;
  const cornerGlueO = (i) => (stepIdx === 0 ? 0 : stepIdx === 1 ? clamp01(local * 4 - i) : 1);
  const slideScrewO = stepIdx < 4 ? 0 : stepIdx === 4 ? clamp01(local * 8 - 6) : 1;
  return (
    <div className="fixWrap">
      <div className="fixNarrate">
        <span className="stepTag">Step {stepIdx + 1} / 6</span>
        <div className="fixNarrateText">
          <h4>{FIXING_STEPS[stepIdx][0]}</h4>
          <p>{FIXING_STEPS[stepIdx][1]}</p>
        </div>
        <div className="fixDots">
          {FIXING_STEPS.map((_, i) => (
            <span key={i} className={i === stepIdx ? 'on' : i < stepIdx ? 'done' : ''}>{i + 1}</span>
          ))}
        </div>
      </div>
      <div className="fixPanel">
        <div className="fixTitle">Pro sequence — shoe rack shelf joint (inside face of side, 32 × 60 cm)</div>
        <svg viewBox="0 0 210 158" role="img" aria-label="Professional fixing sequence on shoe rack side panel">
          <rect x="56" y="18" width="51.2" height="96" fill="#c99a68" stroke="#5f3d22" strokeWidth="1.2" />
          {clampO > 0 && (
            <g opacity={clampO} stroke="#7a4a28" strokeWidth="0.8" strokeDasharray="3 2">
              <line x1="56" y1="18" x2="107.2" y2="114" />
              <line x1="107.2" y1="18" x2="56" y2="114" />
            </g>
          )}
          {shoeShelves.map((z, i) => {
            const yLine = shoeY(z);
            const bp = beadProg(i);
            return (
              <g key={i}>
                <line x1="56" x2="107.2" y1={yLine} y2={yLine} stroke="#5f3d22" strokeWidth="1.4" />
                <line x1="56" x2="107.2" y1={yLine - 2.9} y2={yLine - 2.9} stroke="#5f3d22" strokeWidth="1" />
                {bp > 0 && (
                  <line x1="56" x2="107.2" y1={yLine - 1.45} y2={yLine - 1.45} stroke="#e39a2d" strokeWidth="2.6" strokeLinecap="round"
                    strokeDasharray="51.2" strokeDashoffset={51.2 * (1 - bp)} />
                )}
                {[62, 72, 82, 92, 102].map((x) => (
                  <circle key={x} cx={x} cy={yLine + 1.3} r="0.9" fill="#e39a2d" opacity={squeezeO(i)} />
                ))}
                {clampO > 0 && [59, 104.2].map((x) => (
                  <g key={x} opacity={clampO}>
                    <rect x={x - 2.4} y={yLine - 6.5} width="4.8" height="10" rx="1" fill="#55606a" stroke="#333" strokeWidth="0.7" />
                    <line x1={x - 4} x2={x + 4} y1={yLine + 5.5} y2={yLine + 5.5} stroke="#333" strokeWidth="1" />
                  </g>
                ))}
              </g>
            );
          })}
          {stepIdx === 1 && (
            <g transform={`translate(${56 + 51.2 * beadProg(activeRow)} ${shoeY(shoeShelves[activeRow]) - 1.45})`}>
              <rect x="-3" y="-11" width="6" height="8" rx="1" fill="#f3e9d7" stroke="#8a7350" strokeWidth="0.8" />
              <polygon points="-1.2,-3 1.2,-3 0.4,0 -0.4,0" fill="#c47f1f" />
            </g>
          )}
          {stepIdx === 5 && (
            <rect x={56 + 51.2 * clamp01(local * 3 - activeRow) - 3.5} y={shoeY(shoeShelves[activeRow]) + 0.2} width="7" height="3" fill="#cfc4ae" stroke="#8a7350" strokeWidth="0.7" />
          )}
          {shoePts.map((pt) => pointMark(pt, `sh${pt.idx}`))}
          <line x1="56" y1="126" x2="107.2" y2="126" stroke="#333" strokeWidth="0.7" />
          <text x="81.6" y="135" textAnchor="middle" fontSize="6.5" fontWeight="bold" fill="#222">32 cm deep</text>
          <text x="56" y="146" fontSize="6" fill="#6b5b3e">FRONT</text>
          <text x="107.2" y="146" textAnchor="end" fontSize="6" fill="#6b5b3e">BACK</text>
          <line x1="122" y1="18" x2="122" y2="114" stroke="#333" strokeWidth="0.7" />
          <line x1="119" y1="18" x2="125" y2="18" stroke="#333" strokeWidth="0.7" />
          <line x1="119" y1="114" x2="125" y2="114" stroke="#333" strokeWidth="0.7" />
          <text x="132" y="66" textAnchor="middle" fontSize="6.5" fontWeight="bold" fill="#222" transform="rotate(-90 132 66)">60 cm</text>
          <text x="105" y="155" textAnchor="middle" fontSize="5.8" fill="#6b5b3e">amber = glue · dark dot = pilot hole · red = screw</text>
        </svg>
        <p className="fixCap">One shelf joint, end to end: pencil-mark the 3 screw positions → glue bead drawn along the contact strip → clamp &amp; check diagonals → <b>Ø 0.3 cm pilot holes</b> drilled through the side into the shelf end → <b>0.4 × 3 cm screws</b> driven front · mid · back → wipe squeeze-out.</p>
      </div>
      <div className="fixPanel">
        <div className="fixTitle">Same sequence — bedside side (35 × 50 cm) &amp; drawer box (top view)</div>
        <svg viewBox="0 0 220 158" role="img" aria-label="Bedside fixing sequence">
          <rect x="14" y="22" width="59.5" height="85" fill="#e6d3ab" stroke="#8a7350" strokeWidth="1.2" />
          {bedShelves.map((z, i) => {
            const yLine = bedY(z);
            const bp = beadProg(i);
            return (
              <g key={i}>
                <line x1="14" x2="73.5" y1={yLine} y2={yLine} stroke="#8a7350" strokeWidth="1.4" />
                {bp > 0 && (
                  <line x1="14" x2="73.5" y1={yLine - 1.55} y2={yLine - 1.55} stroke="#e39a2d" strokeWidth="2.6" strokeLinecap="round"
                    strokeDasharray="59.5" strokeDashoffset={59.5 * (1 - bp)} />
                )}
                {[20, 32, 44, 56, 68].map((x) => (
                  <circle key={x} cx={x} cy={yLine + 1.3} r="0.9" fill="#e39a2d" opacity={squeezeO(i)} />
                ))}
                {clampO > 0 && [17, 70.5].map((x) => (
                  <g key={x} opacity={clampO}>
                    <rect x={x - 2.4} y={yLine - 6.5} width="4.8" height="10" rx="1" fill="#55606a" stroke="#333" strokeWidth="0.7" />
                    <line x1={x - 4} x2={x + 4} y1={yLine + 5.5} y2={yLine + 5.5} stroke="#333" strokeWidth="1" />
                  </g>
                ))}
              </g>
            );
          })}
          {bedPts.map((pt) => pointMark(pt, `bd${pt.idx}`))}
          <text x="14" y="122" fontSize="6" fill="#6b5b3e">FRONT</text>
          <text x="73.5" y="122" textAnchor="end" fontSize="6" fill="#6b5b3e">BACK</text>
          <line x1="14" y1="112" x2="73.5" y2="112" stroke="#333" strokeWidth="0.7" />
          <text x="43.8" y="121" textAnchor="middle" fontSize="6.5" fontWeight="bold" fill="#222">35 cm</text>
          <line x1="86" y1="22" x2="86" y2="107" stroke="#333" strokeWidth="0.7" />
          <text x="95" y="64.5" textAnchor="middle" fontSize="6.5" fontWeight="bold" fill="#222" transform="rotate(-90 95 64.5)">50 cm</text>
          {drawerO > 0 && (
            <g opacity={drawerO}>
              <rect x="128" y="34" width="50.7" height="45" fill="#d9c6a8" stroke="#8a7350" strokeWidth="1" />
              <rect x="124.3" y="34" width="2.7" height="45" fill="#c9a86a" stroke="#8a7350" strokeWidth="0.8" />
              <rect x="178.7" y="34" width="2.7" height="45" fill="#c9a86a" stroke="#8a7350" strokeWidth="0.8" />
              <rect x="130.7" y="31.3" width="45.3" height="2.7" fill="#c9a86a" stroke="#8a7350" strokeWidth="0.8" />
              <rect x="130.7" y="79" width="45.3" height="2.7" fill="#c9a86a" stroke="#8a7350" strokeWidth="0.8" />
              <rect x="118" y="34" width="3" height="45" fill="#9aa3ab" stroke="#555" strokeWidth="0.7" />
              <rect x="184.7" y="34" width="3" height="45" fill="#9aa3ab" stroke="#555" strokeWidth="0.7" />
              <text x="152.8" y="59" textAnchor="middle" fontSize="6" fill="#5d4a2e">drawer box</text>
              {[[130.7, 36.7], [176, 36.7], [130.7, 76.3], [176, 76.3]].map(([cx, cy], i) => (
                <circle key={i} cx={cx} cy={cy} r="1.8" fill="#e39a2d" opacity={cornerGlueO(i)} />
              ))}
              {[[130.7, 36.7], [176, 36.7], [130.7, 76.3], [176, 76.3]].map(([cx, cy], i) => {
                const sp = drawerScrewProg(i);
                return sp > 0 ? (
                  <g key={i} transform={`translate(${cx} ${cy}) rotate(${(1 - sp) * 720})`}>
                    <circle r={2.1 * sp} fill="#9c3d2c" stroke="#fff" strokeWidth="0.5" />
                    {sp > 0.4 && <path d="M -1.3 0 H 1.3 M 0 -1.3 V 1.3" stroke="#fff" strokeWidth="0.6" />}
                  </g>
                ) : null;
              })}
              <g opacity={slideScrewO} fill="#9c3d2c">
                <circle cx="119.5" cy="40" r="1.4" />
                <circle cx="119.5" cy="73" r="1.4" />
                <circle cx="186.2" cy="40" r="1.4" />
                <circle cx="186.2" cy="73" r="1.4" />
              </g>
            </g>
          )}
          <text x="152.8" y="96" textAnchor="middle" fontSize="6" fill="#6b5b3e">glue dots + screws at corners</text>
          <text x="152.8" y="106" textAnchor="middle" fontSize="6" fill="#6b5b3e">grey = 30 cm slides, 4 screws each</text>
          <text x="110" y="155" textAnchor="middle" fontSize="5.8" fill="#6b5b3e">amber = glue · dark dot = pilot hole · red = screw</text>
        </svg>
        <p className="fixCap">Bedside carcass: identical sequence at bottom board, cubby floor and top shelf. Drawer box: glue at all four corners + <b>2 pins/screws per corner</b>; slides fixed with <b>4 screws each</b> — test the glide before the front goes on.</p>
      </div>
      <div className="fixOrder">Order of work: dry-fit &amp; check square → glue → clamp → pilot Ø 0.3 cm → screws 0.4 × 3 cm → wipe squeeze-out → 24 h cure before loading</div>
    </div>
  );
}


function ThreeShow({ segs, t }) {
  const mountRef = useRef(null);
  const apiRef = useRef(null);
  const seg3 = segs.find((s) => s.type === 'three');
  const p = seg3 ? clamp01((t - seg3.start) / seg3.dur) : 0;

  useEffect(() => {
    const mount = mountRef.current;
    if (!mount) return;
    const renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.05;
    mount.appendChild(renderer.domElement);

    const scene = new THREE.Scene();
    scene.background = new THREE.Color('#f5eedd');
    scene.fog = new THREE.Fog('#f5eedd', 8, 16);
    const camera = new THREE.PerspectiveCamera(38, 1.6, 0.1, 60);

    scene.add(new THREE.HemisphereLight(0xfff6e0, 0x8a7350, 0.95));
    const sun = new THREE.DirectionalLight(0xffffff, 1.7);
    sun.position.set(2.5, 4.2, 2.5);
    sun.castShadow = true;
    sun.shadow.mapSize.set(2048, 2048);
    sun.shadow.camera.left = -2.6; sun.shadow.camera.right = 2.6;
    sun.shadow.camera.top = 2.6; sun.shadow.camera.bottom = -2.6;
    sun.shadow.camera.far = 14;
    sun.shadow.bias = -0.0005;
    scene.add(sun);

    const floor = new THREE.Mesh(
      new THREE.PlaneGeometry(18, 18),
      new THREE.MeshStandardMaterial({ color: '#ece1c8', roughness: 1 })
    );
    floor.rotation.x = -Math.PI / 2;
    floor.receiveShadow = true;
    scene.add(floor);
    const grid = new THREE.GridHelper(9, 18, 0xb08d57, 0xd8c6a8);
    grid.position.y = 0.001;
    grid.material.transparent = true;
    grid.material.opacity = 0.35;
    scene.add(grid);

    // subtle procedural wood grain, multiplied by each part colour
    const woodTex = (() => {
      const c = document.createElement('canvas');
      c.width = c.height = 256;
      const g = c.getContext('2d');
      g.fillStyle = '#ffffff';
      g.fillRect(0, 0, 256, 256);
      for (let i = 0; i < 80; i++) {
        const y = (i * 37) % 256;
        g.strokeStyle = `rgba(120,72,30,${0.04 + ((i * 13) % 10) / 160})`;
        g.lineWidth = 1 + ((i * 7) % 3);
        g.beginPath();
        g.moveTo(0, y);
        for (let x = 0; x <= 256; x += 32) g.lineTo(x, y + Math.sin((x + i * 20) / 28) * 2.2);
        g.stroke();
      }
      const tx = new THREE.CanvasTexture(c);
      tx.wrapS = tx.wrapT = THREE.RepeatWrapping;
      tx.colorSpace = THREE.SRGBColorSpace;
      return tx;
    })();

    const box = (w, h, d, color) => {
      const geo = new THREE.BoxGeometry(w, h, d);
      const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ color, roughness: 0.75, metalness: 0.02, map: woodTex }));
      m.castShadow = true;
      m.receiveShadow = true;
      const eg = new THREE.LineSegments(
        new THREE.EdgesGeometry(geo),
        new THREE.LineBasicMaterial({ color: 0x5f3d22, transparent: true, opacity: 0.22 })
      );
      m.add(eg);
      return m;
    };
    const addBand = (mesh, w, h, d, color) => {
      const b = box(w, h, 0.003, color);
      b.position.set(0, 0, d / 2 + 0.0018);
      mesh.add(b);
    };
    const V3 = (x, y, z) => new THREE.Vector3(x, y, z);

    const parts = [], screws = [], pilotHoles = [], scalables = [], glues = [], clamps = [], drawerParts = [], dScrews = [];
    const addPart = (parent, mesh, to, from, rotY, w0, w1, arr) => {
      mesh.position.copy(to);
      parent.add(mesh);
      (arr || parts).push({ mesh, to, from, rotY, w0, w1 });
      return mesh;
    };
    const screwGeo = new THREE.CylinderGeometry(0.008, 0.008, 0.007, 16);
    screwGeo.rotateZ(Math.PI / 2);
    const screwMat = new THREE.MeshStandardMaterial({ color: '#9c3d2c', roughness: 0.45, metalness: 0.35 });
    const addScrew = (parent, x, y, z, base, span) => {
      const m = new THREE.Mesh(screwGeo, screwMat);
      m.position.set(x, y, z);
      m.castShadow = true;
      parent.add(m);
      screws.push({ mesh: m, base, span });
    };
    const pilotGeo = new THREE.CylinderGeometry(0.0032, 0.0032, 0.004, 12);
    pilotGeo.rotateZ(Math.PI / 2);
    const pilotMat = new THREE.MeshStandardMaterial({ color: '#33241a', roughness: 0.9 });
    const addPilot = (parent, x, y, z, base, span) => {
      const m = new THREE.Mesh(pilotGeo, pilotMat);
      m.position.set(x, y, z);
      parent.add(m);
      pilotHoles.push({ mesh: m, base, span });
    };
    const addGlue = (parent, x, y, z, len, base, span) => {
      const m = box(0.003, 0.018, len, '#e39a2d');
      m.castShadow = false;
      m.position.set(x, y, z);
      parent.add(m);
      glues.push({ mesh: m, base, span });
    };
    const handleGeo = new THREE.CylinderGeometry(0.006, 0.006, 0.055, 12);
    handleGeo.rotateZ(Math.PI / 2);
    const addClamp = (parent, x, y, z, on, off) => {
      const g = new THREE.Group();
      const jaw = box(0.035, 0.075, 0.028, '#4a4f55');
      g.add(jaw);
      const hd = new THREE.Mesh(handleGeo, new THREE.MeshStandardMaterial({ color: '#333333', roughness: 0.5, metalness: 0.5 }));
      hd.position.set(Math.sign(x) * 0.038, -0.012, 0);
      hd.castShadow = true;
      g.add(hd);
      g.position.set(x, y, z);
      parent.add(g);
      clamps.push({ obj: g, on, off });
    };

    // ---------- shoe rack (left), metres ----------
    const shoe = new THREE.Group();
    shoe.position.set(-0.78, 0, 0);
    scene.add(shoe);
    const sL = box(0.018, 0.60, 0.32, '#8f5c36'); addBand(sL, 0.018, 0.60, 0.32, '#71462a');
    addPart(shoe, sL, V3(-0.491, 0.30, 0), V3(-1.65, 0.55, 0.95), 0.6, 0.05, 0.12);
    const sR = box(0.018, 0.60, 0.32, '#8f5c36'); addBand(sR, 0.018, 0.60, 0.32, '#71462a');
    addPart(shoe, sR, V3(0.491, 0.30, 0), V3(1.15, 0.50, 0.9), -0.6, 0.07, 0.14);
    const shB = box(0.964, 0.018, 0.29, '#a06a42'); addBand(shB, 0.964, 0.018, 0.29, '#71462a');
    addPart(shoe, shB, V3(0, 0.129, -0.015), V3(-0.6, 0.85, -1.15), -0.4, 0.14, 0.22);
    const shM = box(0.964, 0.018, 0.29, '#a06a42'); addBand(shM, 0.964, 0.018, 0.29, '#71462a');
    addPart(shoe, shM, V3(0, 0.360, -0.015), V3(-1.2, 0.9, -0.9), 0.5, 0.22, 0.30);
    const shT = box(0.964, 0.018, 0.32, '#8f5c36'); addBand(shT, 0.964, 0.018, 0.32, '#71462a');
    addPart(shoe, shT, V3(0, 0.591, 0), V3(0.4, 1.35, -1.2), 0.3, 0.30, 0.38);
    [[0.129, 0.29, -0.015, 0.10], [0.360, 0.29, -0.015, 0.18], [0.591, 0.32, 0, 0.26]].forEach(([y, len, zc, base]) => {
      addGlue(shoe, -0.4805, y, zc, len, base, 0.04);
      addGlue(shoe, 0.4805, y, zc, len, base, 0.04);
    });
    [[0.129, 0.17, 0.335], [0.360, 0.25, 0.36], [0.591, 0.33, 0.395]].forEach(([y, on, off]) => {
      [-0.512, 0.512].forEach((x) => [-0.125, 0.125].forEach((z) => addClamp(shoe, x, y, z, on, off)));
    });
    const shoeDrillPts = [];
    let idxS = 0;
    [-1, 1].forEach((side) => {
      [0.129, 0.360, 0.591].forEach((y) => {
        [0.11, 0, -0.11].forEach((z) => {
          addPilot(shoe, side * 0.5005, y, z, 0.22 + idxS * 0.0042, 0.016);
          addScrew(shoe, side * 0.503, y, z, 0.305 + idxS * 0.0042, 0.02);
          shoeDrillPts.push({ w: V3(-0.78 + side * 0.503, y, z), side });
          idxS++;
        });
      });
    });
    // realistic shoe construction: extruded side profiles + footprint soles
    const shoeMat = (color, rough, metal) => new THREE.MeshStandardMaterial({ color, roughness: rough, metalness: metal || 0.03 });
    const shapeFrom = (cmds) => {
      const s = new THREE.Shape();
      cmds.forEach((c) => {
        if (c[0] === 'M') s.moveTo(c[1], c[2]);
        else if (c[0] === 'L') s.lineTo(c[1], c[2]);
        else if (c[0] === 'Q') s.quadraticCurveTo(c[1], c[2], c[3], c[4]);
      });
      return s;
    };
    const extrudeUp = (cmds, width, bevel) => {
      const depth = Math.max(width - bevel * 2, 0.01);
      const g = new THREE.ExtrudeGeometry(shapeFrom(cmds), { depth, bevelEnabled: true, bevelThickness: bevel, bevelSize: bevel, bevelSegments: 3, steps: 1, curveSegments: 24 });
      g.translate(0, 0, -depth / 2);
      return g;
    };
    const upperMesh = (cmds, width, mat) => {
      const m = new THREE.Mesh(extrudeUp(cmds, width, 0.008), mat);
      m.rotation.y = -Math.PI / 2; // toe (+x in profile) -> front (+z)
      m.castShadow = true;
      m.receiveShadow = true;
      return m;
    };
    const soleMesh = (len, wid, thick, color, rough) => {
      const s = new THREE.Shape();
      s.absellipse(0, 0, len / 2, wid / 2, 0, Math.PI * 2);
      const g = new THREE.ExtrudeGeometry(s, { depth: thick, bevelEnabled: true, bevelThickness: 0.004, bevelSize: 0.004, bevelSegments: 2, curveSegments: 32 });
      g.rotateX(-Math.PI / 2);
      g.rotateY(-Math.PI / 2);
      g.translate(0, 0.004, 0);
      const m = new THREE.Mesh(g, shoeMat(color, rough === undefined ? 0.6 : rough));
      m.castShadow = true;
      m.receiveShadow = true;
      return m;
    };
    const laceGeo = new THREE.CylinderGeometry(0.0035, 0.0035, 0.055, 8);
    laceGeo.rotateZ(Math.PI / 2);
    const SNEAKER_PROFILE = [
      ['M', -0.128, 0], ['L', -0.132, 0.055], ['Q', -0.128, 0.09, -0.095, 0.093],
      ['L', -0.03, 0.088], ['Q', 0.03, 0.07, 0.075, 0.05], ['Q', 0.115, 0.032, 0.132, 0.016], ['L', 0.132, 0],
    ];
    const BOOT_PROFILE = [
      ['M', -0.125, 0.01], ['L', -0.125, 0.17], ['L', -0.045, 0.185], ['L', -0.038, 0.10],
      ['Q', -0.01, 0.07, 0.045, 0.052], ['Q', 0.10, 0.035, 0.13, 0.016], ['L', 0.13, 0.004],
    ];
    const PUMP_PROFILE = [
      ['M', -0.118, 0.068], ['Q', -0.10, 0.095, -0.06, 0.09], ['Q', -0.01, 0.072, 0.03, 0.055],
      ['Q', 0.09, 0.04, 0.128, 0.014], ['L', 0.10, 0.004], ['L', -0.07, 0.045],
    ];
    const shoeParts = {
      sneaker: (c, a) => {
        const g = new THREE.Group();
        g.add(soleMesh(0.275, 0.092, 0.016, '#f2ede2', 0.55));
        const up = upperMesh(SNEAKER_PROFILE, 0.082, shoeMat(c, 0.85));
        up.position.y = 0.014;
        g.add(up);
        const tab = box(0.03, 0.022, 0.008, a);
        tab.position.set(0, 0.098, -0.122);
        g.add(tab);
        const laceMat = shoeMat(a, 0.8);
        [[-0.012, 0.089], [0.008, 0.082], [0.028, 0.074], [0.048, 0.065]].forEach(([lz, ly]) => {
          const lace = new THREE.Mesh(laceGeo, laceMat);
          lace.position.set(0, ly + 0.014, lz);
          lace.rotation.x = -0.55;
          lace.castShadow = true;
          g.add(lace);
        });
        return g;
      },
      boot: (c) => {
        const g = new THREE.Group();
        g.add(soleMesh(0.27, 0.09, 0.014, '#3a2a1a', 0.7));
        const heelB = box(0.07, 0.045, 0.055, '#3a2a1a');
        heelB.position.set(0, 0.022, -0.098);
        g.add(heelB);
        const up = upperMesh(BOOT_PROFILE, 0.08, shoeMat(c, 0.5, 0.05));
        up.position.y = 0.012;
        g.add(up);
        const rim = new THREE.Mesh(
          new THREE.CylinderGeometry(0.046, 0.048, 0.014, 24, 1, true),
          new THREE.MeshStandardMaterial({ color: '#2e2015', roughness: 0.6, side: THREE.DoubleSide })
        );
        rim.scale.set(0.88, 1, 1.28);
        rim.position.set(0, 0.192, -0.078);
        rim.castShadow = true;
        g.add(rim);
        return g;
      },
      heel: (c) => {
        const g = new THREE.Group();
        const post = box(0.016, 0.07, 0.02, c);
        post.position.set(0, 0.035, -0.10);
        g.add(post);
        const sole = soleMesh(0.26, 0.078, 0.007, c, 0.35);
        sole.position.y = 0.028;
        sole.rotation.x = 0.16;
        g.add(sole);
        const up = upperMesh(PUMP_PROFILE, 0.076, shoeMat(c, 0.28, 0.12));
        up.position.y = 0.006;
        g.add(up);
        const bow = new THREE.Mesh(new THREE.SphereGeometry(0.011, 14, 10), shoeMat(c, 0.3, 0.1));
        bow.scale.set(1.5, 0.55, 0.8);
        bow.position.set(0, 0.098, -0.105);
        bow.castShadow = true;
        g.add(bow);
        return g;
      },
      sandal: (c) => {
        const g = new THREE.Group();
        g.add(soleMesh(0.26, 0.09, 0.012, '#b08954', 0.65));
        const bedB = soleMesh(0.245, 0.074, 0.006, c, 0.55);
        bedB.position.y = 0.014;
        g.add(bedB);
        [[0.04, 0.038], [0.085, 0.033]].forEach(([lz, r]) => {
          const strap = new THREE.Mesh(new THREE.TorusGeometry(r, 0.0075, 10, 28, Math.PI), shoeMat(c, 0.5));
          strap.position.set(0, 0.018, lz);
          strap.castShadow = true;
          g.add(strap);
        });
        const post = new THREE.Mesh(new THREE.CylinderGeometry(0.005, 0.005, 0.03, 10), shoeMat(c, 0.5));
        post.position.set(0, 0.032, 0.105);
        post.rotation.x = 0.5;
        g.add(post);
        return g;
      },
      slipper: (c, a) => {
        const g = new THREE.Group();
        g.add(soleMesh(0.26, 0.092, 0.014, '#efe6d4', 0.8));
        const upper = new THREE.Mesh(new THREE.SphereGeometry(1, 28, 20), shoeMat(c, 0.95));
        upper.scale.set(0.042, 0.027, 0.070);
        upper.position.set(0, 0.020, 0.038);
        upper.castShadow = true;
        upper.receiveShadow = true;
        g.add(upper);
        const bow = box(0.034, 0.012, 0.02, a);
        bow.position.set(0, 0.052, 0.085);
        bow.rotation.x = -0.4;
        g.add(bow);
        return g;
      },
    };
    const addPair = (kind, c, a, px, topY, zc, base, rotY) => {
      const g = new THREE.Group();
      [-0.05, 0.05].forEach((dx) => {
        const s = shoeParts[kind](c, a);
        s.position.set(dx, 0, 0);
        g.add(s);
      });
      g.position.set(px, topY, zc);
      g.rotation.y = rotY || 0;
      shoe.add(g);
      scalables.push({ obj: g, base, span: 0.018 });
    };
    // bottom shelf — five pairs
    addPair('sneaker', '#c0392b', '#f6f1e6', -0.37, 0.138, -0.02, 0.372);
    addPair('boot', '#7a4a28', '#f6f1e6', -0.185, 0.138, -0.02, 0.376);
    addPair('sneaker', '#16a6a0', '#f4c542', 0, 0.138, -0.02, 0.380);
    addPair('heel', '#8e44ad', '#f6f1e6', 0.185, 0.138, -0.01, 0.384);
    addPair('sneaker', '#f4c542', '#40506b', 0.37, 0.138, -0.02, 0.388);
    // middle shelf — five more pairs
    addPair('sandal', '#e67e22', '#f6f1e6', -0.37, 0.369, -0.02, 0.392);
    addPair('sneaker', '#e91e7a', '#ffffff', -0.185, 0.369, -0.02, 0.396);
    addPair('boot', '#3a3a40', '#f6f1e6', 0, 0.369, -0.02, 0.400);
    addPair('sneaker', '#5c8a3c', '#f6f1e6', 0.185, 0.369, -0.015, 0.404, 0.18);
    addPair('heel', '#c0392b', '#f6f1e6', 0.37, 0.369, -0.01, 0.408);
    // slippers on the floor + a bonus pair on top of the rack
    addPair('slipper', '#d9a441', '#c0392b', -0.27, 0, 0.05, 0.414);
    addPair('slipper', '#7fb3c8', '#40506b', 0, 0, 0.05, 0.418);
    addPair('slipper', '#b58ad9', '#f6f1e6', 0.27, 0, 0.05, 0.422);
    addPair('sneaker', '#e67e22', '#f6f1e6', -0.27, 0.600, -0.03, 0.426, -0.12);

    // ---------- bedside (right), metres ----------
    const bed = new THREE.Group();
    bed.position.set(0.78, 0, 0);
    scene.add(bed);
    const bL = box(0.018, 0.50, 0.35, '#e0cda6'); addBand(bL, 0.018, 0.50, 0.35, '#b39a68');
    addPart(bed, bL, V3(-0.191, 0.25, 0), V3(-1.65, 0.50, 0.9), 0.6, 0.46, 0.53);
    const bR = box(0.018, 0.50, 0.35, '#e0cda6'); addBand(bR, 0.018, 0.50, 0.35, '#b39a68');
    addPart(bed, bR, V3(0.191, 0.25, 0), V3(1.15, 0.45, 1.0), -0.6, 0.48, 0.55);
    const bdB = box(0.364, 0.018, 0.33, '#f4ecd8'); addBand(bdB, 0.364, 0.018, 0.33, '#b39a68');
    addPart(bed, bdB, V3(0, 0.009, -0.01), V3(-0.6, 0.8, -1.1), -0.4, 0.55, 0.60);
    const bdC = box(0.364, 0.018, 0.33, '#f4ecd8'); addBand(bdC, 0.364, 0.018, 0.33, '#b39a68');
    addPart(bed, bdC, V3(0, 0.227, -0.01), V3(-1.1, 0.85, -0.8), 0.5, 0.60, 0.65);
    const bdT = box(0.364, 0.018, 0.35, '#f4ecd8'); addBand(bdT, 0.364, 0.018, 0.35, '#b39a68');
    addPart(bed, bdT, V3(0, 0.425, 0), V3(0.5, 1.25, -1.1), 0.3, 0.65, 0.70);
    addPart(bed, box(0.364, 0.066, 0.018, '#e2d0ac'), V3(0, 0.467, -0.166), V3(0, 1.3, 0.8), 0, 0.69, 0.73);
    addPart(bed, box(0.012, 0.04, 0.30, '#9aa3ab'), V3(-0.180, 0.10, -0.01), V3(-0.9, 0.35, 0.7), 0, 0.74, 0.78);
    addPart(bed, box(0.012, 0.04, 0.30, '#9aa3ab'), V3(0.180, 0.10, -0.01), V3(0.9, 0.35, 0.7), 0, 0.75, 0.79);
    [[0.009, 0.33, -0.01, 0.51], [0.227, 0.33, -0.01, 0.56], [0.425, 0.35, 0, 0.61]].forEach(([y, len, zc, base]) => {
      addGlue(bed, -0.1815, y, zc, len, base, 0.035);
      addGlue(bed, 0.1815, y, zc, len, base, 0.035);
    });
    const bedDrillPts = [];
    let idxB = 0;
    [-1, 1].forEach((side) => {
      [0.02, 0.227, 0.425].forEach((y) => {
        [0.11, 0, -0.11].forEach((z) => {
          addPilot(bed, side * 0.2005, y, z, 0.58 + idxB * 0.0032, 0.012);
          addScrew(bed, side * 0.203, y, z, 0.66 + idxB * 0.003, 0.016);
          bedDrillPts.push({ w: V3(0.78 + side * 0.203, y, z), side });
          idxB++;
        });
      });
    });
    [['#40506b', 0.17, -0.09], ['#b3543f', 0.15, -0.045], ['#77815c', 0.16, 0.005]].forEach(([col, hgt, bx], i) => {
      const g = new THREE.Group();
      const bk = box(0.035, hgt, 0.15, col);
      bk.position.set(0, hgt / 2, 0);
      g.add(bk);
      g.position.set(bx, 0.236, -0.05);
      bed.add(g);
      scalables.push({ obj: g, base: 0.725 + i * 0.008, span: 0.02 });
    });

    // drawer box — assembled in front of the bedside, then slid in
    const drawer = new THREE.Group();
    drawer.position.set(0, 0, 0.62);
    bed.add(drawer);
    addPart(drawer, box(0.338, 0.012, 0.30, '#d9c6a8'), V3(0, 0.024, -0.01), V3(0, -0.25, 0.35), 0.4, 0.74, 0.79, drawerParts);
    addPart(drawer, box(0.018, 0.15, 0.30, '#c9a86a'), V3(-0.160, 0.093, -0.01), V3(-0.45, 0.35, 0.3), 0.5, 0.77, 0.82, drawerParts);
    addPart(drawer, box(0.018, 0.15, 0.30, '#c9a86a'), V3(0.160, 0.093, -0.01), V3(0.45, 0.35, 0.3), -0.5, 0.78, 0.83, drawerParts);
    addPart(drawer, box(0.302, 0.15, 0.018, '#c9a86a'), V3(0, 0.093, -0.151), V3(0, 0.4, -0.45), 0, 0.81, 0.85, drawerParts);
    addPart(drawer, box(0.302, 0.15, 0.018, '#c9a86a'), V3(0, 0.093, 0.131), V3(0, 0.4, 0.45), 0, 0.82, 0.86, drawerParts);
    const dFront = box(0.358, 0.194, 0.018, '#e6d3ab'); addBand(dFront, 0.358, 0.194, 0.018, '#b39a68');
    addPart(drawer, dFront, V3(0, 0.118, 0.166), V3(0, 0.25, 0.75), 0.3, 0.85, 0.885, drawerParts);
    const knob = new THREE.Mesh(
      new THREE.SphereGeometry(0.013, 20, 16),
      new THREE.MeshStandardMaterial({ color: '#6b5836', roughness: 0.35, metalness: 0.6 })
    );
    knob.castShadow = true;
    addPart(drawer, knob, V3(0, 0.108, 0.19), V3(0, 0.35, 0.55), 0, 0.865, 0.895, drawerParts);
    const innerRailL = box(0.008, 0.03, 0.28, '#b8bfc6'); innerRailL.position.set(-0.173, 0.10, -0.01); drawer.add(innerRailL);
    scalables.push({ obj: innerRailL, base: 0.835, span: 0.02 });
    const innerRailR = box(0.008, 0.03, 0.28, '#b8bfc6'); innerRailR.position.set(0.173, 0.10, -0.01); drawer.add(innerRailR);
    scalables.push({ obj: innerRailR, base: 0.845, span: 0.02 });
    const glueBallGeo = new THREE.SphereGeometry(0.007, 12, 10);
    const glueBallMat = new THREE.MeshStandardMaterial({ color: '#e39a2d', roughness: 0.6 });
    [[-0.160, 0.093, 0.131], [0.160, 0.093, 0.131], [-0.160, 0.093, -0.151], [0.160, 0.093, -0.151]].forEach(([x, y, z], i) => {
      const gb = new THREE.Mesh(glueBallGeo, glueBallMat);
      gb.position.set(x, y, z);
      drawer.add(gb);
      scalables.push({ obj: gb, base: 0.82 + i * 0.01, span: 0.02 });
    });
    const dScrewGeo = new THREE.CylinderGeometry(0.0055, 0.0055, 0.006, 14);
    dScrewGeo.rotateX(Math.PI / 2);
    [[-0.160, 0.093, 0.148], [0.160, 0.093, 0.148], [-0.160, 0.093, -0.168], [0.160, 0.093, -0.168]].forEach(([x, y, z], i) => {
      const m = new THREE.Mesh(dScrewGeo, screwMat);
      m.position.set(x, y, z);
      m.castShadow = true;
      drawer.add(m);
      dScrews.push({ mesh: m, base: 0.86 + i * 0.01, span: 0.02 });
    });

    // drill (reused for every pilot hole close-up)
    const drillOuter = new THREE.Group();
    const drillSpin = new THREE.Group();
    drillOuter.add(drillSpin);
    const bitGeo = new THREE.CylinderGeometry(0.0032, 0.0032, 0.05, 10);
    bitGeo.rotateZ(Math.PI / 2);
    const bit = new THREE.Mesh(bitGeo, new THREE.MeshStandardMaterial({ color: '#8a939c', roughness: 0.35, metalness: 0.7 }));
    bit.position.set(0.025, 0, 0);
    drillSpin.add(bit);
    const chuckGeo = new THREE.CylinderGeometry(0.011, 0.011, 0.028, 16);
    chuckGeo.rotateZ(Math.PI / 2);
    const chuck = new THREE.Mesh(chuckGeo, new THREE.MeshStandardMaterial({ color: '#4a4f55', roughness: 0.4, metalness: 0.6 }));
    chuck.position.set(0.064, 0, 0);
    chuck.castShadow = true;
    drillSpin.add(chuck);
    const dBody = box(0.075, 0.048, 0.048, '#2e5f8a');
    dBody.position.set(0.115, 0, 0);
    drillOuter.add(dBody);
    const dGrip = box(0.045, 0.055, 0.035, '#2b2118');
    dGrip.position.set(0.105, -0.045, 0);
    drillOuter.add(dGrip);
    drillOuter.visible = false;
    scene.add(drillOuter);

    const camKeys = [
      { p: 0.00, pos: V3(0, 1.7, 3.9), look: V3(0, 0.30, 0) },
      { p: 0.08, pos: V3(-2.4, 1.6, 3.0), look: V3(-0.3, 0.30, 0) },
      { p: 0.16, pos: V3(-2.0, 0.80, 1.15), look: V3(-1.27, 0.25, 0) },
      { p: 0.28, pos: V3(0.4, 0.85, 1.15), look: V3(-0.28, 0.30, 0) },
      { p: 0.34, pos: V3(-0.78, 0.62, 1.50), look: V3(-0.78, 0.32, 0) },
      { p: 0.40, pos: V3(-0.95, 0.48, 1.18), look: V3(-0.78, 0.28, 0) },
      { p: 0.44, pos: V3(-0.68, 0.56, 1.32), look: V3(-0.78, 0.30, 0) },
      { p: 0.48, pos: V3(-2.7, 1.8, 2.9), look: V3(0, 0.30, 0) },
      { p: 0.52, pos: V3(2.6, 1.7, 3.0), look: V3(0.3, 0.30, 0) },
      { p: 0.62, pos: V3(1.85, 0.80, 1.20), look: V3(0.98, 0.25, 0) },
      { p: 0.72, pos: V3(2.5, 1.8, 3.0), look: V3(0.3, 0.25, 0) },
      { p: 0.80, pos: V3(1.7, 0.95, 1.95), look: V3(0.85, 0.15, 0.62) },
      { p: 0.90, pos: V3(2.05, 1.05, 2.0), look: V3(0.9, 0.20, 0.35) },
      { p: 0.96, pos: V3(1.95, 0.95, 2.0), look: V3(0.92, 0.18, 0.40) },
      { p: 1.00, pos: V3(-2.9, 2.0, 3.1), look: V3(0, 0.30, 0) },
    ];

    const view = { aspect: 1.6 };
    const fit = () => {
      const w = mount.clientWidth || 800;
      const h = mount.clientHeight || 440;
      renderer.setSize(w, h);
      view.aspect = w / h;
      camera.aspect = view.aspect;
      camera.fov = view.aspect < 1 ? 54 : 38;
      camera.updateProjectionMatrix();
    };
    fit();
    const ro = new ResizeObserver(fit);
    ro.observe(mount);

    apiRef.current = { renderer, scene, camera, parts, screws, pilotHoles, scalables, glues, clamps, drawerParts, dScrews, drawer, drillOuter, drillSpin, shoeDrillPts, bedDrillPts, camKeys, lookTmp: V3(0, 0.3, 0), view };
    return () => {
      ro.disconnect();
      apiRef.current = null;
      scene.traverse((o) => {
        if (o.geometry) o.geometry.dispose();
        if (o.material) {
          (Array.isArray(o.material) ? o.material : [o.material]).forEach((m) => m.dispose());
        }
      });
      woodTex.dispose();
      renderer.dispose();
      if (renderer.domElement.parentNode === mount) mount.removeChild(renderer.domElement);
    };
  }, []);

  useEffect(() => {
    const api = apiRef.current;
    if (!api) return;
    const flyTo = (arr) => arr.forEach((pt) => {
      const q = ease(clamp01((p - pt.w0) / (pt.w1 - pt.w0)));
      pt.mesh.visible = q > 0.001;
      pt.mesh.position.lerpVectors(pt.from, pt.to, q);
      pt.mesh.rotation.y = pt.rotY * (1 - q);
    });
    flyTo(api.parts);
    flyTo(api.drawerParts);
    api.screws.forEach((sc) => {
      const q = clamp01((p - sc.base) / sc.span);
      sc.mesh.visible = q > 0;
      const s = Math.max(q, 0.0001);
      sc.mesh.scale.set(s, s, s);
      sc.mesh.rotation.x = (1 - q) * 10;
    });
    api.pilotHoles.forEach((ph) => {
      const q = clamp01((p - ph.base) / ph.span);
      ph.mesh.visible = q > 0;
      const s = Math.max(q, 0.0001);
      ph.mesh.scale.set(s, s, s);
    });
    api.dScrews.forEach((sc) => {
      const q = clamp01((p - sc.base) / sc.span);
      sc.mesh.visible = q > 0;
      const s = Math.max(q, 0.0001);
      sc.mesh.scale.set(s, s, s);
      sc.mesh.rotation.z = (1 - q) * 10;
    });
    api.glues.forEach((gl) => {
      const q = ease(clamp01((p - gl.base) / gl.span));
      gl.mesh.visible = q > 0.001;
      gl.mesh.scale.set(1, 1, Math.max(q, 0.0001));
    });
    api.clamps.forEach((cl) => {
      const q = ease(clamp01((p - cl.on) / 0.03)) * (1 - ease(clamp01((p - cl.off) / 0.03)));
      cl.obj.visible = q > 0.01;
      const s = Math.max(q, 0.0001);
      cl.obj.scale.set(s, s, s);
    });
    api.scalables.forEach((sc) => {
      const q = ease(clamp01((p - sc.base) / sc.span));
      const s = Math.max(q, 0.0001);
      sc.obj.visible = q > 0.001;
      sc.obj.scale.set(s, s, s);
    });
    const slideIn = ease(clamp01((p - 0.905) / 0.03));
    const glide = ease(clamp01((p - 0.95) / 0.035));
    api.drawer.visible = p > 0.735;
    api.drawer.position.z = 0.62 * (1 - slideIn) + glide * 0.17;
    let dpt = null;
    if (p >= 0.22 && p < 0.305) {
      const i = Math.min(17, Math.floor(((p - 0.22) / 0.085) * 18));
      dpt = api.shoeDrillPts[i];
    } else if (p >= 0.58 && p < 0.648) {
      const i = Math.min(17, Math.floor(((p - 0.58) / 0.068) * 18));
      dpt = api.bedDrillPts[i];
    }
    if (dpt) {
      api.drillOuter.visible = true;
      api.drillOuter.position.copy(dpt.w);
      api.drillOuter.rotation.y = dpt.side < 0 ? Math.PI : 0;
      api.drillSpin.rotation.x = t * 35;
    } else {
      api.drillOuter.visible = false;
    }
    const keys = api.camKeys;
    let k = 0;
    while (k < keys.length - 2 && p > keys[k + 1].p) k++;
    const a = keys[k], b = keys[k + 1];
    const u = ease(clamp01((p - a.p) / Math.max(b.p - a.p, 0.0001)));
    api.lookTmp.lerpVectors(a.look, b.look, u);
    api.camera.position.lerpVectors(a.pos, b.pos, u);
    // fit the whole scene into the screen: dolly back on narrow viewports
    const asp = api.view ? api.view.aspect : 1.6;
    const fitScale = asp >= 1.3 ? 1 : Math.min(1.3 / Math.max(asp, 0.45), 1.45);
    const distScale = fitScale * 0.55;
    api.camera.position.sub(api.lookTmp).multiplyScalar(distScale).add(api.lookTmp);
    api.camera.position.x += Math.sin(t * 0.25) * 0.03;
    api.camera.lookAt(api.lookTmp);
    api.renderer.render(api.scene, api.camera);
  }, [p, t]);

  return (
    <div className="threeWrap">
      <div ref={mountRef} className="threeMount" />
      <div className="threeHint">Detailed 3D build — glue strips, clamps, drilled pilot holes and driven screws shown close-up; the drawer box is built in front of the bedside, slid in, then glided open.</div>
    </div>
  );
}


// ---------------------------------------------------------------- app
export default function App() {
  const { segs, total } = useMemo(buildSegments, []);
  const [t, setT] = useState(() => {
    try {
      const view = new URLSearchParams(window.location.search).get('view');
      if (view === 'cutting') return 0;
      const s3 = segs.find((x) => x.type === 'three');
      return s3 ? s3.start + s3.dur * 0.33 : 0;
    } catch (e) { return 0; }
  });
  const [playing, setPlaying] = useState(true);
  const [speed, setSpeed] = useState(1);
  const [expanded, setExpanded] = useState(true);
  useEffect(() => {
    const h = (ev) => { if (ev.key === 'Escape') setExpanded(false); };
    window.addEventListener('keydown', h);
    return () => window.removeEventListener('keydown', h);
  }, []);
  const raf = useRef(null);
  const last = useRef(null);

  useEffect(() => {
    if (!playing) return;
    const loop = (ts) => {
      if (last.current == null) last.current = ts;
      const dt = (ts - last.current) / 1000;
      last.current = ts;
      setT((prev) => {
        const next = prev + dt * speed;
        if (next >= total) { setPlaying(false); return total; }
        return next;
      });
      raf.current = requestAnimationFrame(loop);
    };
    raf.current = requestAnimationFrame(loop);
    return () => { cancelAnimationFrame(raf.current); last.current = null; };
  }, [playing, speed, total]);

  const seg = segs.find((s) => t >= s.start && t < s.end) || segs[segs.length - 1];
  const p = seg ? clamp01((t - seg.start) / seg.dur) : 0;
  const isCutting = ['intro', 'rip', 'cross', 'cutEnd'].includes(seg?.type);
  const phaseName = seg?.type === 'three' ? '3D assembly'
    : seg?.type === 'fixings' ? 'Fixings guide'
    : seg?.type === 'materials' ? 'Materials'
    : seg?.type?.startsWith('shoe') ? 'Shoe rack assembly'
    : seg?.type?.startsWith('bed') ? 'Bedside assembly' : 'Cutting the board';
  const prevSegType = useRef(null);
  useEffect(() => {
    if (seg?.type === 'three' && prevSegType.current !== 'three') setExpanded(true);
    prevSegType.current = seg?.type;
  }, [seg?.type]);

  const fanOf = (i) => {
    let off = 0;
    for (let j = 0; j < 3; j++) {
      const rs = segs.find((s) => s.type === 'rip' && s.j === j);
      if (i <= j) continue;
      if (t >= rs.end) off += FAN;
      else if (t >= rs.start) off += FAN * ease(clamp01((clamp01((t - rs.start) / rs.dur) - 0.55) / 0.45));
    }
    return off;
  };

  const pieceRect = (piece) => {
    const base = { x: BX + piece.x, y: BY + piece.y + fanOf(piece.strip), w: piece.w, h: piece.h };
    const s = segs.find((x) => x.type === 'cross' && x.piece === piece.idx);
    if (!s || t < s.start) return { ...base, flight: 0 };
    const fp = ease(clamp01((clamp01((t - s.start) / s.dur) - 0.45) / 0.55));
    return {
      x: lerp(base.x, piece.slot.x, fp),
      y: lerp(base.y, piece.slot.y, fp),
      w: lerp(base.w, piece.slot.w, fp),
      h: lerp(base.h, piece.slot.h, fp),
      flight: fp,
    };
  };

  const doneCount = PIECES.filter((pc) => {
    const s = segs.find((x) => x.type === 'cross' && x.piece === pc.idx);
    return t >= s.end;
  }).length;

  let blade = null, cutLine = null;
  if (seg?.type === 'rip') {
    const bp = ease(clamp01(p / 0.6));
    const x = BX - 2 + (BW + 4) * bp;
    const y = BY + RIP_LINES[seg.j] + FAN * seg.j;
    blade = { x, y };
    cutLine = { x1: BX, y1: y, x2: x, y2: y };
  } else if (seg?.type === 'cross') {
    const piece = PIECES[seg.piece];
    const bp = ease(clamp01(p / 0.5));
    const top = BY + STRIPS[piece.strip].y + fanOf(piece.strip);
    const x = BX + piece.x + piece.w;
    const y = top + STRIPS[piece.strip].w * bp;
    blade = { x, y };
    cutLine = { x1: x, y1: top, x2: x, y2: y };
  }

  const caption = (() => {
    if (!seg) return '';
    if (seg.type === 'intro') return 'One board 244 × 122 cm — 17 pieces. First: rip into 4 strips.';
    if (seg.type === 'rip') return `Rip cut ${seg.j + 1} of 3 — long blade cut · strip ${seg.j + 1} (${fmt(STRIPS[seg.j].w)} cm) separates`;
    if (seg.type === 'cross') {
      const pc = PIECES[seg.piece];
      return `Strip ${pc.strip + 1} · cross-cut ${pc.code} — saw stop at ${fmt(pc.x + pc.w)} cm`;
    }
    if (seg.type === 'cutEnd') return 'Cutting done — 17 / 17 pieces. Now build the shoe rack.';
    if (seg.type === 'shoe') return `Shoe rack ${seg.step + 1}/5 — ${SHOE_STEPS[seg.step][0]}: ${SHOE_STEPS[seg.step][1]}`;
    if (seg.type === 'bed') return `Bedside ${seg.step + 1}/6 — ${BED_STEPS[seg.step][0]}: ${BED_STEPS[seg.step][1]}`;
    if (seg.type === 'three') return '3D assembly — detailed build: glue, clamp, drill and screw each joint; drawer built, slid in and glided open.';
    if (seg.type === 'fixings') return 'Fixings — the pro sequence: mark, glue, clamp, drill, screw, wipe.';
    return 'Materials — everything else you need besides the board.';
  })();

  const jumpTo = (time) => { setT(Math.min(time, total - 0.01)); setPlaying(false); };
  const firstOf = (pred) => segs.find(pred).start;

  const sidebar = (() => {
    if (seg?.type === 'shoe') {
      return (
        <>
          <h3>Shoe rack steps <span>{seg.step + 1}/5</span></h3>
          {SHOE_STEPS.map(([title, desc], i) => {
            const s = segs.find((x) => x.type === 'shoe' && x.step === i);
            const done = t >= s.end, cur = seg.step === i;
            return (
              <div key={title} className={`row ${done ? 'done' : ''} ${cur ? 'cur' : ''}`}>
                <span className="dot">{done ? '✓' : cur ? '●' : '○'}</span>
                <span className="code">{title}</span><span className="fin">{desc}</span>
              </div>
            );
          })}
          <p className="note">Fixing — where &amp; how: glue bead on each shelf end + side face (amber dots), clamp and wipe squeeze-out, then screws 0.4 × 3 cm, 3 per end (front · mid · back), pilot holes Ø 0.3 cm drilled first through the side. Glue first, screw while wet, check square before it sets.</p>
        </>
      );
    }
    if (seg?.type === 'bed') {
      return (
        <>
          <h3>Bedside steps <span>{seg.step + 1}/6</span></h3>
          {BED_STEPS.map(([title, desc], i) => {
            const s = segs.find((x) => x.type === 'bed' && x.step === i);
            const done = t >= s.end, cur = seg.step === i;
            return (
              <div key={title} className={`row ${done ? 'done' : ''} ${cur ? 'cur' : ''}`}>
                <span className="dot">{done ? '✓' : cur ? '●' : '○'}</span>
                <span className="code">{title}</span><span className="fin">{desc}</span>
              </div>
            );
          })}
          <p className="note">Fixing — where &amp; how: glue + screws at every shelf end, same as the shoe rack. Drawer box: glue at all four corners, 2 pins or screws per corner. Slides: 4 screws per side, check the glide before fitting the front.</p>
        </>
      );
    }
    if (seg?.type === 'three') {
      const s = segs.find((x) => x.type === 'three');
      const rp3 = clamp01((t - s.start) / s.dur);
      const ends3 = [0.08, 0.30, 0.40, 0.44, 0.66, 0.73, 0.88, 1.0];
      return (
        <>
          <h3>3D assembly <span>{THREE_STEPS.length} steps</span></h3>
          {THREE_STEPS.map(([title, desc], i) => {
            const done = rp3 >= ends3[i];
            const cur = !done && (i === 0 || rp3 >= ends3[i - 1]);
            return (
              <div key={title} className={`row ${done ? 'done' : ''} ${cur ? 'cur' : ''}`}>
                <span className="dot">{done ? '✓' : cur ? '●' : '○'}</span>
                <span className="code">{title}</span><span className="fin">{desc}</span>
              </div>
            );
          })}
          <p className="note">Same 0.4 × 3 cm screws and glue joints as the Fixings phase — here you see them from every side as the camera orbits.</p>
        </>
      );
    }
    if (seg?.type === 'fixings') {
      const s = segs.find((x) => x.type === 'fixings');
      const mp = clamp01((t - s.start) / s.dur);
      return (
        <>
          <h3>Screws &amp; glue — where &amp; how <span>{FIXING_STEPS.length} steps</span></h3>
          {FIXING_STEPS.map(([title, desc], i) => {
            const done = mp * 6 >= i + 1;
            const cur = Math.min(5, Math.floor(mp * 6)) === i;
            return (
              <div key={title} className={`row ${done ? 'done' : ''} ${cur ? 'cur' : ''}`}>
                <span className="dot">{done ? '✓' : i + 1}</span>
                <span className="code">{title}</span><span className="fin">{desc}</span>
              </div>
            );
          })}
          <p className="note">Counts: shoe rack carcass 18 screws (3 shelves × 2 ends × 3). Bedside carcass 18, drawer corners 8, slides 8. Glue is structural here — always glue the carcass joints, then screw while the glue is wet.</p>
        </>
      );
    }
    if (seg?.type === 'materials') {
      const s = segs.find((x) => x.type === 'materials');
      const mp = ease(clamp01((t - s.start) / s.dur));
      return (
        <>
          <h3>Materials list <span>{MATERIALS.length} items</span></h3>
          {MATERIALS.map(([big, name, desc], i) => {
            const done = mp * 1.6 > i * 0.13 + 0.25;
            return (
              <div key={name} className={`row ${done ? 'done' : ''}`}>
                <span className="dot">{done ? '✓' : '○'}</span>
                <span className="code">{name}</span><span className="fin">{big} — {desc}</span>
              </div>
            );
          })}
          <p className="note">Board already bought &amp; cut — everything here is the hardware-store run.</p>
        </>
      );
    }
    return (
      <>
        <h3>Parts checklist <span>{doneCount}/17</span></h3>
        {STRIPS.map((st, i) => (
          <div key={i} className="group">
            <div className="ghead">Strip {i + 1} · {fmt(st.w)} cm</div>
            {PIECES.filter((pc) => pc.strip === i).map((pc) => {
              const s = segs.find((x) => x.type === 'cross' && x.piece === pc.idx);
              const done = t >= s.end;
              const cur = seg?.type === 'cross' && seg.piece === pc.idx;
              return (
                <div key={pc.idx} className={`row ${done ? 'done' : ''} ${cur ? 'cur' : ''}`}>
                  <span className="dot">{done ? '✓' : cur ? '●' : '○'}</span>
                  <span className="code">{pc.code}</span>
                  <span className="fin">{pc.fin}</span>
                  <span className="end">→ {fmt(pc.x + pc.w)}</span>
                </div>
              );
            })}
          </div>
        ))}
        <p className="note">Secondary rips: BD-03 35→33 · BD-05 19.4→6.6 · BD-06/07 19.4→15 · BD-08 rotated.</p>
      </>
    );
  })();

  return (
    <div className="page">
      <header>
        <div className="rule" />
        <div className="eyebrow">ANIMATED CUTTING + ASSEMBLY + MATERIALS · REACT</div>
        <h1>From One Board to Two Furniture Pieces</h1>
        <p className="sub">Cut it, build it, gather what you need — step by step. All dimensions in centimetres.</p>
        <div className="chips">
          <span className="chip">{phaseName}</span>
          <span className="chip alt">Cutting → Shoe rack → Bedside → Materials</span>
          <span className="chip alt">{doneCount} / 17 pieces cut</span>
        </div>
      </header>

      <main>
        <section className={`stage card ${expanded ? 'expanded' : ''}`}>
          {isCutting && (
            <svg viewBox="0 0 288 198" role="img" aria-label="Animated board cutting">
              <rect x={BX - 4} y={TY - 4} width={BW + 8} height={2 * ROWH + 8} fill="#efe7d0" stroke="#cbb98d" strokeDasharray="2 1.4" rx="1.5" />
              <text x={BX} y={TY - 6} fontSize="3" fill="#8a7350" fontWeight="bold">FINISHED PARTS</text>
              {STRIPS.map((st, i) => {
                const y0 = BY + st.y + fanOf(i);
                const dim = seg?.type === 'cross' && seg.strip !== i;
                const active = seg?.type === 'cross' && seg.strip === i;
                const pieces = PIECES.filter((pc) => pc.strip === i);
                const endX = Math.max(...pieces.map((pc) => pc.x + pc.w));
                const left = 243.5 - endX;
                return (
                  <g key={i} opacity={dim ? 0.4 : 1}>
                    <rect x={BX} y={y0} width={BW} height={st.w} fill="#f8f1de" stroke={active ? '#d3543f' : '#8a7350'} strokeWidth={active ? 0.9 : 0.5} />
                    <rect x={BX + endX} y={y0} width={left} height={st.w} fill="#e7dcc0" />
                    {left >= 12 && (
                      <text x={BX + endX + left / 2} y={y0 + st.w / 2 + 1.1} textAnchor="middle" fontSize="2.9" fill="#8a7350">
                        {fmt(left)} left
                      </text>
                    )}
                    <text x={BX - 3} y={y0 + st.w / 2 + 1.2} textAnchor="end" fontSize="3.1" fontWeight="bold" fill="#6b5b3e">
                      {i + 1} · {fmt(st.w)}
                    </text>
                  </g>
                );
              })}
              {t < segs.find((s) => s.type === 'rip').end && RIP_LINES.map((ly, j) => (
                <line key={j} x1={BX} y1={BY + ly + FAN * j} x2={BX + BW} y2={BY + ly + FAN * j}
                  stroke="#b9ac93" strokeWidth="0.35" strokeDasharray="2 1.4" opacity="0.6" />
              ))}
              {PIECES.map((pc) => {
                const r = pieceRect(pc);
                const sc = r.w / pc.w;
                const fs = Math.max(1.7, Math.min(3.1, 3.1 * sc));
                const ghost = seg?.type === 'intro' ? 0.4 : 1;
                const isCurrent = seg?.type === 'cross' && seg.piece === pc.idx;
                return (
                  <g key={pc.idx} opacity={ghost}>
                    <rect x={r.x} y={r.y} width={r.w} height={r.h} fill={pc.c} fillOpacity="0.95"
                      stroke={isCurrent ? '#d3543f' : '#3c3428'} strokeWidth={isCurrent ? 0.8 : 0.45} />
                    {r.flight < 0.98 && (
                      <>
                        <text x={r.x + r.w / 2} y={r.y + r.h / 2 - fs * 0.15} textAnchor="middle"
                          fontSize={fs} fontWeight="bold" fill={pc.c === SH ? '#fff' : '#5d4a2e'}>{pc.code}</text>
                        {sc > 0.55 && r.h > 7 && (
                          <text x={r.x + r.w / 2} y={r.y + r.h / 2 + fs * 1.15} textAnchor="middle"
                            fontSize={fs * 0.85} fill={pc.c === SH ? '#fff' : '#5d4a2e'}>{pc.fin}</text>
                        )}
                      </>
                    )}
                    {r.flight > 0.85 && (
                      <text x={r.x + r.w / 2} y={r.y + r.h + 3.4} textAnchor="middle" fontSize="2.5" fill="#6b5b3e">
                        {pc.code}
                      </text>
                    )}
                  </g>
                );
              })}
              {cutLine && (
                <line x1={cutLine.x1} y1={cutLine.y1} x2={cutLine.x2} y2={cutLine.y2} stroke="#d3543f" strokeWidth="0.55" />
              )}
              {blade && (
                <g transform={`translate(${blade.x} ${blade.y}) rotate(${(t * 540) % 360})`}>
                  <polygon points={BLADE} fill="#9aa3ab" stroke="#4a4a4a" strokeWidth="0.35" />
                  <circle r="0.8" fill="#4a4a4a" />
                </g>
              )}
            </svg>
          )}
          {seg?.type?.startsWith('shoe') && <ShoeScene segs={segs} t={t} />}
          {seg?.type?.startsWith('bed') && <BedScene segs={segs} t={t} />}
          {seg?.type === 'materials' && <MaterialsShow segs={segs} t={t} />}
          {seg?.type === 'fixings' && <FixingsShow segs={segs} t={t} />}
          {seg?.type === 'three' && <ThreeShow segs={segs} t={t} />}

          <div className="caption" key={caption}>{caption}</div>

          <div className="controls">
            <button className="btn primary" onClick={() => { if (t >= total) setT(0); setPlaying(!playing); }}>
              {playing ? '❚❚ Pause' : t >= total ? '↺ Replay' : '▶ Play'}
            </button>
            <button className="btn" onClick={() => { setT(0); setPlaying(true); }}>Restart</button>
            <button className="btn" onClick={() => setExpanded(!expanded)}>{expanded ? '⛶ Shrink' : '⛶ Expand screen'}</button>
            <div className="segbtns">
              {[0.5, 1, 2].map((s) => (
                <button key={s} className={speed === s ? 'on' : ''} onClick={() => setSpeed(s)}>{s}×</button>
              ))}
            </div>
            <span className="clock">{t.toFixed(1)}s / {total.toFixed(1)}s</span>
          </div>
          <input type="range" min="0" max={total} step="0.02" value={t}
            onChange={(e) => setT(parseFloat(e.target.value))} className="scrub" />
          <div className="jumps">
            <button onClick={() => jumpTo(0)}>✂ Cutting</button>
            <button onClick={() => jumpTo(firstOf((s) => s.type === 'shoe'))}>👟 Shoe rack assembly</button>
            <button onClick={() => jumpTo(firstOf((s) => s.type === 'bed'))}>🛏 Bedside assembly</button>
            <button onClick={() => jumpTo(firstOf((s) => s.type === 'materials'))}>🧰 Materials</button>
            <button onClick={() => jumpTo(firstOf((s) => s.type === 'fixings'))}>🔩 Screws &amp; glue guide</button>
            <button onClick={() => jumpTo(firstOf((s) => s.type === 'three'))}>🧊 3D assembly</button>
          </div>
        </section>

        <aside className="card side">{sidebar}</aside>
      </main>

      <footer>Board 244 × 122 × 1.8 cm · net 78.8% · shoe rack 100 × 32 × 60 · bedside 40 × 35 × 50 · all cm.</footer>
    </div>
  );
}
