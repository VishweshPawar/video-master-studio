// Shared camera maths (pure). fov = VERTICAL degrees, frame 9:16. World: y up, yaw 0 faces +z, + turns toward +x.
export const ASPECT = 9 / 16, R = Math.PI / 180;
export const BODY = { kid: 5, adult: 5.8 };            // total height
export const HEAD = { chin: 0.79, eye: 0.93, top: 1.07, hair: 1.12, halfW: 0.15 }; // fractions of nominal height (engine rig: neck at 4/5, big heads)
export const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
export const add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
export const mul = (a, k) => [a[0] * k, a[1] * k, a[2] * k];
export const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
export const len = a => Math.hypot(...a);
export const norm = a => { const l = len(a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
export const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
export const lerp3 = (a, b, k) => a.map((v, i) => v + (b[i] - v) * k);
export const dir = yaw => [Math.sin(yaw * R), 0, Math.cos(yaw * R)];
export const angle = (a, b) => Math.acos(Math.max(-1, Math.min(1, dot(norm(a), norm(b))))) / R;
export const dist4H = (H, fov) => H / (2 * Math.tan(fov * R / 2));
export const H4dist = (d, fov) => 2 * d * Math.tan(fov * R / 2);
// world -> {x,y in 0..1 (0,0 = top left), depth}
export function project(cam, p) {
  const f = norm(sub(cam.look, cam.pos)); const r = norm(cross(f, [0, 1, 0])); const u = cross(r, f);
  const v = sub(p, cam.pos), z = dot(v, f), t = Math.tan(cam.fov * R / 2);
  if (z <= 0.05) return { x: NaN, y: NaN, depth: z };
  return { x: 0.5 + dot(v, r) / (z * t * ASPECT) / 2, y: 0.5 - dot(v, u) / (z * t) / 2, depth: z };
}
// screen box of an actor (approx. R6: arms make it 0.8 h wide, head 0.26 h wide)
export function actorBox(cam, pos, yaw, h) {
  const rt = dir(yaw + 90), out = [];
  const pt = (k, y) => project(cam, add(add(pos, mul(rt, k * h)), [0, y * h, 0]));
  for (const k of [-0.38, 0.38]) for (const y of [0, HEAD.chin]) out.push(pt(k, y));
  const body = bbox(out);
  const c = add(pos, [0, 0.93 * h, 0]), f = norm(sub(cam.look, cam.pos)), r = norm(cross(f, [0, 1, 0]));
  const hd = []; for (const k of [-1, 1]) for (const y of [HEAD.chin, HEAD.hair]) hd.push(project(cam, add(add([pos[0], pos[1] + y * h, pos[2]], mul(r, k * HEAD.halfW * h)), [0, 0, 0])));
  const head = bbox(hd);
  const toCam = sub(cam.pos, c); const face = angle([toCam[0], 0, toCam[2]], dir(yaw)); // 0 = looks at lens, 90 = profile, 180 = back
  return { body, head, face, depth: project(cam, c).depth, all: { x0: Math.min(body.x0, head.x0), x1: Math.max(body.x1, head.x1), y0: head.y0, y1: body.y1 } };
}
export function bbox(ps) { const xs = ps.map(p => p.x), ys = ps.map(p => p.y); return { x0: Math.min(...xs), x1: Math.max(...xs), y0: Math.min(...ys), y1: Math.max(...ys) }; }
// Solve a camera: subject point `t` must land at screen (sx,sy); camera sits at azimuth `az` (deg, 0 = on +z side) and world height camY.
export function frame({ t, H, fov = 40, az = 0, camY, sx = 0.5, sy = 0.4 }) {
  const d = dist4H(H, fov), dy = (camY ?? t[1]) - t[1], flat = Math.sqrt(Math.max(0.01, d * d - dy * dy));
  const pos = add(t, [Math.sin(az * R) * flat, dy, Math.cos(az * R) * flat]);
  let fw = norm(sub(t, pos)), yaw = Math.atan2(fw[0], fw[2]), pit = Math.asin(fw[1]);
  const th = Math.tan(fov * R / 2);
  for (let i = 0; i < 30; i++) {
    const look = add(pos, mul([Math.sin(yaw) * Math.cos(pit), Math.sin(pit), Math.cos(yaw) * Math.cos(pit)], d));
    const p = project({ pos, look, fov }, t);
    yaw -= Math.atan((p.x - sx) * 2 * th * ASPECT) * 0.9 * 1; pit += Math.atan((sy - p.y) * -2 * th) * 0.9 * 1;
    // yaw + turns the view toward +x of world when facing +z = screen LEFT; corrected below by sign test
    const q = project({ pos, look: add(pos, mul([Math.sin(yaw) * Math.cos(pit), Math.sin(pit), Math.cos(yaw) * Math.cos(pit)], d)), fov }, t);
    if (Math.abs(q.x - sx) > Math.abs(p.x - sx) + 1e-9) yaw += 2 * Math.atan((p.x - sx) * 2 * th * ASPECT) * 0.9;
    if (Math.abs(q.y - sy) > Math.abs(p.y - sy) + 1e-9) pit -= 2 * Math.atan((sy - p.y) * -2 * th) * 0.9;
  }
  const look = add(pos, mul([Math.sin(yaw) * Math.cos(pit), Math.sin(pit), Math.cos(yaw) * Math.cos(pit)], d));
  const rd = v => v.map(n => Math.round(n * 1000) / 1000);
  return { pos: rd(pos), look: rd(look), fov };
}
// Size by head share of frame height (chin to crown)
export const HEAD_SHARE = { ECU: [0.7, 1.4], CU: [0.42, 0.7], MCU: [0.27, 0.44], MS: [0.17, 0.28], MLS: [0.1, 0.19], WS: [0.04, 0.13], EWS: [0, 0.05], OTS: [0.12, 0.44], INSERT: [0, 9] };
export const SIZE_H = { ECU: 1.9, CU: 2.9, MCU: 4.6, MS: 7, MLS: 10.5, WS: 18, EWS: 45 }; // frame height in studs at a 5-stud subject
