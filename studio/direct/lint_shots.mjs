#!/usr/bin/env node
// node direct/lint_shots.mjs [slug=shorter] [--table] [--json] [--probe = also ask the engine for cropped/blocked/turned-away faces] : checks episodes/<slug>/shots.json against timings + script. Exit 1 on errors.
import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url';
import * as C from './cam.mjs';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const args = process.argv.slice(2), slug = args.find(a => !a.startsWith('--')) || 'shorter', EP = path.join(ROOT, 'episodes', slug);
const J = f => { const p = path.isAbsolute(f) ? f : path.join(EP, f); return fs.existsSync(p) ? JSON.parse(fs.readFileSync(p, 'utf8')) : null; };
const shotsDoc = J('shots.json'), T = (process.env.TIMINGS && J(process.env.TIMINGS)) || J('timings.json') || J('voice/timings.json') || J('timings.draft.json'), script = J('script.json');
if (!shotsDoc) { console.error('no shots.json'); process.exit(1); } if (!T) { console.error('no timings'); process.exit(1); }
const NAMES = {
  pose: 'stand idle_talk walk run point shrug hips arms_crossed both_up hands_on_head hands_on_face cower reach_down look_up look_down wave hold_forward jump fall sit kneel hug sneak lean_in facepalm pull_down'.split(' '),
  face: 'neutral happy grin smug worried nervous scared shocked angry yell sad crying suspicious deadpan sleepy laugh relieved whisper chew blank'.split(' '),
  cue: 'whoosh pop shrink_slide grow_rise boing thud ding gasp_crowd crowd_murmur heartbeat clock_tick door_creak door_slam footsteps_run crickets birds wind splat record_scratch riser hit sparkle cheer'.split(' '),
  fx: 'shrink_puff sparkle dust speedlines flash tears sweat confetti'.split(' '), size: Object.keys(C.HEAD_SHARE), light: ['day', 'golden', 'night', 'dusk'],
  move: 'push pull pan truck tilt follow crane whip shake'.split(' '),
};
const extra = J(path.join(ROOT, 'direct', 'names.json')) || {}; for (const k in extra) if (NAMES[k]) NAMES[k].push(...extra[k]);
const issues = []; const E = (id, m) => issues.push(['ERROR', id, m]), W = (id, m) => issues.push(['warn', id, m]);
const lineBy = Object.fromEntries(T.lines.map(l => [l.id, l])), wordsOf = {}; for (const w of T.words || []) (wordsOf[w.line] ||= []).push(w);
export function anchor(a, id = '?') {
  if (typeof a === 'number') return a;
  const m = /^(L\w+?)(?:\.(e|w(\d+)))?((?:[+-]\d*\.?\d+)*)$/.exec(String(a)); if (!m || !lineBy[m[1]]) { E(id, `bad anchor "${a}"`); return NaN; }
  const L = lineBy[m[1]]; let t = L.start; if (m[2] === 'e') t = L.end; else if (m[3] !== undefined) { const w = (wordsOf[m[1]] || [])[+m[3]]; if (!w) E(id, `anchor "${a}": line has only ${(wordsOf[m[1]] || []).length} words`); else t = w.start; }
  for (const o of (m[4] || '').match(/[+-][\d.]+/g) || []) t += +o; return t;
}
const chars = Object.fromEntries((script?.characters || []).map(c => [c.id, c])), places = (script?.places || []).map(p => p.id);
const heightOf = id => shotsDoc.heights?.[id] ?? (/kid|boy|girl|child|student|pupil|^1?\d( |$)/i.test(`${chars[id]?.look || ''} ${chars[id]?.name || ''}`) || (parseInt(chars[id]?.age) < 16) ? 5 : 5.8);
const ease = (k, e) => (k = Math.max(0, Math.min(1, k)), e === 'out' ? 1 - (1 - k) ** 3 : e === 'snap' ? 1 - (1 - k) ** 6 : k * k * (3 - 2 * k));
const S = shotsDoc.shots.map(s => ({ ...s, t0: anchor(s.at, s.id) })), dur = T.dur ?? Math.max(...T.lines.map(l => l.end)) + 0.5;
S.forEach((s, i) => { s.t1 = i + 1 < S.length ? S[i + 1].t0 : (shotsDoc.end !== undefined ? anchor(shotsDoc.end) : dur); s.len = s.t1 - s.t0; });
function camAt(s, t) { const c = s.cam, m = c.move; if (!m || !m.to) return { pos: c.pos, look: c.look, fov: c.fov }; const a = m.from_t !== undefined ? anchor(m.from_t, s.id) : s.t0, k = ease((t - a) / (m.dur ?? (s.t1 - a)), m.ease); return { pos: C.lerp3(c.pos, m.to.pos || c.pos, k), look: C.lerp3(c.look, m.to.look || c.look, k), fov: c.fov + ((m.to.fov ?? c.fov) - c.fov) * k }; }
const trackAt = (ks, s, t) => { const q = ks.map(k => [anchor(k[0], s.id), k[1]]); let i = 0; while (i < q.length - 1 && t >= q[i + 1][0]) i++; const n = q[i + 1]; return n ? C.lerp3(q[i][1], n[1], Math.min(1, Math.max(0, (t - q[i][0]) / Math.max(1e-6, n[0] - q[i][0])))) : q[i][1]; }; // a path: [[ANCHOR,[x,y,z]],...]
function actAt(s, a, t) {
  let sc = a.scale ?? 1; if (Array.isArray(sc)) { const ks = sc.map(([x, v]) => [anchor(x, s.id), v]); let v = ks[0][1]; for (let i = 0; i < ks.length; i++) if (t >= ks[i][0]) { const n = ks[i + 1]; v = n ? ks[i][1] + (n[1] - ks[i][1]) * Math.min(1, (t - ks[i][0]) / Math.max(1e-6, n[0] - ks[i][0])) : ks[i][1]; } sc = v; }
  let pos = Array.isArray(a.pos[0]) ? trackAt(a.pos, s, t) : a.pos, pose, face, yaw = a.yaw ?? 0; for (const x of a.acts || []) { const ta = anchor(x.at, s.id); if (t < ta - 1e-6 && pose) break; if (x.pose) pose = x.pose; if (x.face) face = x.face; if (x.yaw !== undefined) yaw = x.yaw; if (x.to && t >= ta) { const k = Math.min(1, (t - ta) / (x.dur || 1)); const from = pos; pos = C.lerp3(from, x.to, k); if (k > 0 && k < 1) { const d = C.sub(x.to, from); yaw = Math.atan2(d[0], d[2]) / C.R; } } }
  const seated = pose === 'sit' ? 0.72 : pose === 'kneel' ? 0.8 : pose === 'cower' ? 0.75 : 1; let st = a.stilts ?? 0; if (Array.isArray(st)) { let v = st[0][1]; for (const [x, y] of st) if (t >= anchor(x, s.id)) v = y; st = v; } pos = [pos[0], pos[1] + st + (a.gy || 0), pos[2]]; return { pos, yaw, sc, h: heightOf(a.id) * sc * seated, pose, face };
}
const boxes = J(path.join(ROOT, 'direct', 'solids.json')) || {}; // {setId:[[x0,y0,z0,x1,y1,z1,"name"]]} optional
const rayBox = (o, d, b) => { let a = 0.02, z = 0.98; for (let i = 0; i < 3; i++) { const inv = 1 / (d[i] || 1e-9); let p = (b[i] - o[i]) * inv, q = (b[i + 3] - o[i]) * inv; if (p > q) [p, q] = [q, p]; a = Math.max(a, p); z = Math.min(z, q); } return a < z; };
const rows = [], firstSpoke = new Set(); let moves = 0, pushes = 0, pulls = 0, snaps = 0, prevMove = false, multi = 0, fg = 0;
S.forEach((s, i) => {
  const id = s.id, c = s.cam;
  if (!c?.pos || !c?.look || !c?.fov) { E(id, 'cam needs pos, look, fov'); return; }
  if (!s.why) E(id, 'no why'); if (!NAMES.size.includes(s.size)) E(id, `unknown size ${s.size}`); if (!NAMES.light.includes(s.light)) E(id, `unknown light ${s.light}`);
  if (places.length && !places.includes(s.set) && !(extra.set || []).includes(s.set)) E(id, `unknown set ${s.set}`);
  if (!(s.len > 0.05)) E(id, `not in order / length ${s.len?.toFixed(2)}`); else { if (s.len < 0.5) E(id, `too short ${s.len.toFixed(2)} s`); if (s.len > 4.5) E(id, `too long ${s.len.toFixed(2)} s`); }
  if (i === 0 && s.t0 > 0.01) E(id, `starts at ${s.t0}, not 0`);
  const cid = `${id}`; const chk = (k, n) => n !== undefined && !NAMES[k].includes(n) && E(cid, `unknown ${k} "${n}"`);
  for (const a of s.actors || []) { if (script && !chars[a.id] && !/^(man|town\d|kid\d|uncle|dad|mom|grandma|x\d)/.test(a.id)) E(id, `unknown actor ${a.id}`); if (!a.acts?.length) W(id, `${a.id} has no acts`); if (a.acts?.[0] && anchor(a.acts[0].at, id) > s.t0 + 0.02) W(id, `${a.id}: first act starts ${(anchor(a.acts[0].at, id) - s.t0).toFixed(2)} s after the cut`); for (const x of a.acts || []) { const t = anchor(x.at, id); if (t > s.t1 + 0.01) W(id, `${a.id}: act at ${x.at} is after the shot ends`); if (x.to && t + (x.dur || .8) < s.t0) E(id, `${a.id}: the walk at ${x.at} was over ${(s.t0 - t - (x.dur || .8)).toFixed(1)} s before this shot starts (0 is the start of the film: use a word time)`); chk('pose', x.pose); chk('face', x.face); if (typeof x.look === 'string' && x.look !== 'cam' && !(s.actors || []).some(b => b.id === x.look) && !(s.mountains || []).some(m => 'm' + m.id === x.look)) W(id, `${a.id} looks at ${x.look}, who is not in the shot`); } }
  for (const x of s.fx || []) { chk('fx', x.type); anchor(x.at, id); } for (const x of s.sfx || []) { chk('cue', x.cue); const t = anchor(x.at, id); if (t < s.t0 - 1 || t > s.t1 + 0.5) W(id, `sfx ${x.cue} outside the shot`); }
  // moves
  const m = c.move; if (m) {
    moves++; if (!m.why) E(id, 'move without why'); chk('move', m.type); if (m.type === 'push') pushes++; if (m.type === 'pull') pulls++; if (m.ease === 'snap' || m.type === 'whip') snaps++;
    if (prevMove && m.type !== 'follow') W(id, 'second move in a row'); if (m.type !== 'shake') {
      const A = camAt(s, s.t0), B = camAt(s, s.t1), me = (s.actors || [])[0]; if (me) { const p = C.add(actAt(s, me, s.t1).pos, [0, 4, 0]); const r = C.H4dist(C.len(C.sub(B.pos, p)), B.fov) / C.H4dist(C.len(C.sub(A.pos, p)), A.fov); if (m.type === 'push' && (r < 0.78 || r > 0.93)) W(id, `push changes framing ${((1 - r) * 100).toFixed(0)} % (want 12-18)`); if (m.type === 'push' && Math.abs(A.fov - B.fov) > 0.5 && m.ease !== 'snap') E(id, 'push by fov'); }
      const st = m.from_t !== undefined ? anchor(m.from_t, id) : s.t0, en = st + (m.dur ?? s.t1 - st); if (en > s.t1 + 0.02 && !['follow', 'truck', 'pan'].includes(m.type)) W(id, `move ends ${(en - s.t1).toFixed(2)} s after the cut (must land before)`);
      const rot = C.angle(C.sub(A.look, A.pos), C.sub(B.look, B.pos)) / Math.max(0.05, Math.min(en, s.t1) - st); if (rot > 8 && rot < 60 && m.type !== 'follow') W(id, `turn ${rot.toFixed(0)} deg/s strobes`);
    }
  } prevMove = !!m && m.type !== 'shake';
  // framing at three moments
  const solids = boxes[s.set] || [], speaking = T.lines.filter(l => l.end > s.t0 + 0.05 && l.start < s.t1 - 0.05 && l.speaker !== 'narrator'); let head = 0, inFrame = 0;
  [s.t0 + 0.01, (s.t0 + s.t1) / 2, s.t1 - 0.03].forEach((t, k) => {
    const cam = camAt(s, t); for (const b of solids) if (cam.pos.every((v, n) => v > b[n] - 0.15 && v < b[n + 3] + 0.15)) E(id, `camera inside ${b[6]}`); if (cam.pos[1] < 0.15) E(id, 'camera below ground');
    const acts = (s.actors || []).map(a => ({ a, q: actAt(s, a, t) })); let n = 0;
    for (const { a, q } of acts) {
      const b = C.actorBox(cam, q.pos, q.yaw, q.h), h = b.head, on = b.depth > 0 && h.x1 > 0.02 && h.x0 < 0.98 && h.y1 > 0 && h.y0 < 1, main = a.id === (s.focus || s.actors[0].id); if (on || (b.depth > 0 && b.body.x1 > 0.05 && b.body.x0 < 0.95 && b.body.y1 > 0.05 && b.body.y0 < 0.95)) n++;
      if (C.len(C.sub(cam.pos, C.add(q.pos, [0, 0.88 * q.h, 0]))) < 0.75 * q.h * 0.3 + 0.6 && s.size !== 'INSERT') W(id, `camera ${C.len(C.sub(cam.pos, C.add(q.pos, [0, .88 * q.h, 0]))).toFixed(1)} studs from ${a.id}'s head`);
      const tm = `@${['start', 'mid', 'end'][k]}`;
      if (main && s.size !== 'INSERT') {
        const hs = h.y1 - h.y0, [lo, hi] = C.HEAD_SHARE[s.size]; if (k === 1) head = hs;
        if (!s.free && !(b.depth > 0)) E(id, `${a.id} behind the camera ${tm}`); else if (!s.free) {
          if ((hs < lo * 0.85 || hs > hi * 1.15) && q.sc > 0.85) W(id, `${a.id} head ${(hs * 100).toFixed(0)} % does not fit ${s.size} ${tm}`);
          if (h.x0 < 0.02 || h.x1 > 0.98 || h.y0 < 0 || h.y1 > 0.98) W(id, `${a.id} head cropped ${tm} x ${h.x0.toFixed(2)}-${h.x1.toFixed(2)} y ${h.y0.toFixed(2)}-${h.y1.toFixed(2)}`);
          const top = h.y0; if (top < 0.05 && !['ECU', 'CU'].includes(s.size)) W(id, `${a.id} headroom ${(top * 100).toFixed(0)} % ${tm}`);
          if (b.face < 100 && h.y1 > 0.615 && h.y0 < 0.69 && T.words?.some(w => w.start < s.t1 && w.end > s.t0)) W(id, `${a.id} face in the caption band ${tm} (chin y ${h.y1.toFixed(2)})`);
          if (hs < 0.03 && !['WS', 'EWS'].includes(s.size)) W(id, `${a.id} head only ${(hs * 100).toFixed(1)} % ${tm}`);
        }
      }
      if (k === 1 && speaking.some(l => l.speaker === a.id)) { // face free?
        const eye = C.add(q.pos, [0, 0.875 * q.h, 0]), d = C.sub(eye, cam.pos), blk = acts.filter(o => o.a !== a && !o.a.hidden).find(o => rayBox(cam.pos, d, [o.q.pos[0] - 0.13 * o.q.h, o.q.pos[1], o.q.pos[2] - 0.13 * o.q.h, o.q.pos[0] + 0.13 * o.q.h, o.q.pos[1] + o.q.h, o.q.pos[2] + 0.13 * o.q.h])), wall = solids.find(b2 => rayBox(cam.pos, d, b2)); const vis = on && b.face < 80 && !blk && !wall; if (!vis && !firstSpoke.has(a.id)) E(id, `${a.id} speaks for the first time but the face is not free (on ${on}, turned ${b.face.toFixed(0)} deg, blocked by ${blk?.a.id || wall?.[6] || '-'})`); else if (on && (blk || wall) && !s.over) W(id, `${a.id} speaks behind ${blk?.a.id || wall[6]}`); if (vis) firstSpoke.add(a.id);
      }
    } if (k === 1) inFrame = n;
  });
  for (const l of speaking) if (!firstSpoke.has(l.speaker) && !(s.actors || []).some(a => a.id === l.speaker) && l.start >= s.t0 - 0.05 && !s.offscreen) W(id, `${l.speaker} speaks for the first time off screen`);
  if (inFrame >= 2) multi++; if (!(s.props?.length) && !(s.mountains?.length) && inFrame < 1 && s.size !== 'INSERT') W(id, 'nobody and nothing staged in the shot');
  // cuts
  const p = S[i - 1]; if (p && p.set === s.set && s.size !== 'INSERT' && p.size !== 'INSERT') {
    const fa = p.focus || p.actors?.[0]?.id, fb = s.focus || s.actors?.[0]?.id; const A = camAt(p, p.t1 - .03), B = camAt(s, s.t0 + .01), ang = C.angle(C.sub(A.look, A.pos), C.sub(B.look, B.pos));
    if (fa === fb && fa) { const ha = p.actors.find(a => a.id === fa), hb = s.actors.find(a => a.id === fb), e1 = C.add(actAt(p, ha, p.t1).pos, [0, 4, 0]), e2 = C.add(actAt(s, hb, s.t0).pos, [0, 4, 0]); let r = C.H4dist(C.len(C.sub(A.pos, e1)), A.fov) / C.H4dist(C.len(C.sub(B.pos, e2)), B.fov); r = Math.max(r, 1 / r); if (ang < 30 && r < 1.5) W(id, `jump cut from ${p.id}: ${ang.toFixed(0)} deg, size x${r.toFixed(2)}`); }
  }
  // 180: same pair of actors in the previous shots of this scene
  for (let k = i - 1; k >= Math.max(0, i - 4) && S[k].set === s.set; k--) { const q = S[k]; const ids = (s.line || (s.actors || []).slice(0, 2).map(a => a.id)); if (ids.length < 2 || s.size === 'INSERT' || q.size === 'INSERT' || s.neutral) break; const a1 = q.actors?.find(a => a.id === ids[0]), a2 = q.actors?.find(a => a.id === ids[1]), b1 = s.actors.find(a => a.id === ids[0]), b2 = s.actors.find(a => a.id === ids[1]); if (!a1 || !a2 || !b1 || !b2) continue; const side = (x, y, cp) => { const l = C.sub(y.pos, x.pos), v = C.sub(cp, x.pos); const cr = l[2] * v[0] - l[0] * v[2]; return cr / ((C.len([l[0], 0, l[2]]) || 1) * (C.len([v[0], 0, v[2]]) || 1)); }; const u = side(a1, a2, camAt(q, q.t1).pos), v = side(b1, b2, camAt(s, s.t0).pos); if (Math.abs(u) > 0.2 && Math.abs(v) > 0.2 && u * v < 0) W(id, `crosses the 180 line ${ids.join('-')} against ${q.id}`); break; }
  rows.push({ id, t: s.t0.toFixed(2), len: s.len.toFixed(2), set: s.set, size: s.size, head: (head * 100).toFixed(0) + '%', n: inFrame, move: m?.type || '-', why: s.why });
});
const avg = dur / S.length, lens = S.map(s => s.len).sort((a, b) => a - b); if (avg < 1.4 || avg > 2.3) W('ALL', `average shot ${avg.toFixed(2)} s (want 1.4-2.3)`); if (moves / S.length > 0.3) W('ALL', `${moves}/${S.length} shots move (max 30 %)`); if (pushes > 2) E('ALL', `${pushes} pushes (max 2)`); if (pulls > 1) W('ALL', `${pulls} pull-outs`); if (snaps > 1) W('ALL', `${snaps} snaps`);
if (lens.at(-1) / lens[0] < 2.5) W('ALL', 'rhythm is flat: longest / shortest shot < 2.5');
if (args.includes('--table')) console.log(rows.map(r => [r.id.padEnd(4), r.t.padStart(6), r.len.padStart(5), (r.set || '').padEnd(10), r.size.padEnd(6), r.head.padStart(4), 'p' + r.n, r.move.padEnd(6), r.why].join(' ')).join('\n'));
if (args.includes('--json')) console.log(JSON.stringify({ rows, issues }));
else { for (const [k, id, m] of [...new Map(issues.map(x => [x.join('|'), x])).values()]) console.log(`${k.padEnd(5)} ${id.padEnd(4)} ${m}`); console.log(`${S.length} shots, ${dur.toFixed(1)} s, average ${avg.toFixed(2)}, median ${lens[lens.length >> 1].toFixed(2)}, range ${lens[0].toFixed(2)}-${lens.at(-1).toFixed(2)}, moving ${moves}, 2+ people ${multi}; ${issues.filter(x => x[0] === 'ERROR').length} errors, ${issues.filter(x => x[0] === 'warn').length} warnings`); }
if (args.includes('--probe')) { const { execFileSync } = await import('child_process'); process.stdout.write(execFileSync('node', [path.join(ROOT, 'direct/probe_check.mjs')], { maxBuffer: 1e8, env: { ...process.env, EP: slug } })); }
if (!args.includes("--json")) process.exitCode = issues.some(x => x[0] === 'ERROR') ? 1 : 0;
