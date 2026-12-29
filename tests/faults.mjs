// node tests/faults.mjs : builds faults into the good benchmark and checks that the continuity checker finds each one, at the right level, and stays quiet on allowed contact.
import fs from 'fs'; import path from 'path'; import { execFile } from 'child_process'; import { fileURLToPath } from 'url';
const R = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), B = path.join(R, 'studio/episodes/bench'), T = path.join(R, 'studio/episodes/faults_run'); fs.rmSync(T, { recursive: true, force: true });
const S = (d, id) => d.shots.find(s => s.id === id), A = (s, id) => s.actors.find(a => a.id === id), still = (a, p) => { a.pos = p; a.acts.forEach(k => { delete k.to; delete k.dur }) };
const F = [
 ['half inside the wall', d => { const a = A(S(d, 'B05'), 'pizza'); still(a, [3.9, 0, -5.2]); a.yaw = 70; a.acts.forEach(k => { delete k.yaw }) }, /P[01] B05 .*pizza.*goes through kitchen/],
 ['two people in one place', d => { still(A(S(d, 'B02'), 'max'), [-1.2, 0, 3.0]) }, /P[01] B02 .*(dot|max).*goes through (dot|max)/],
 ['floating feet', d => still(A(S(d, 'B02'), 'dot'), [-1.7, 1.6, 2.6]), /P1 B02 .*dot floats/],
 ['sunk into the ground', d => still(A(S(d, 'B02'), 'dot'), [-1.7, -2.6, 2.6]), /P1 B02 .*dot (sinks|.*goes through square)/],
 ['one-frame leap', d => { const a = A(S(d, 'B02'), 'dot'); a.pos = [['L01.w9', [-1.7, 0, 2.6]], ['L01.w9+0.001', [-.2, 0, 6]]] }, /P[12] B02 .*dot jumps/],
 ['box through the chest', d => { S(d, 'B06').props[0].path = [['L04.w7-0.05', [-1.0, 2.6, 3.4]], ['L04.w8', [-1.0, 2.6, 3.4]]] }, /P[01] B06 .*dot.*goes through pizzabox/],
 ['speaker is not in the picture', d => { S(d, 'B07').actors = [{ ...A(S(d, 'B07'), 'dot'), id: 'max' }] }, /P1 B07 .*dot says line L05 but is never seen/],
 ['person vanishes at a cut', d => { const s = S(d, 'B06'); s.actors = s.actors.filter(a => a.id !== 'pizza'); s.allow = [] }, /pizza was there in the shot before and is gone|pizza says line/],
 ['speaker shows us his back', d => { const a = A(S(d, 'B05'), 'pizza'); a.yaw = 175; a.acts.forEach(k => { delete k.yaw; k.look = [2.75, 4, -20] }) }, /P1 B05 .*pizza speaks line L04 .*turned/],
 ['"allow" with a star is refused', d => S(d, 'B06').allow.push({ who: 'dot', what: '*', why: 'x' }), /FAIL: "allow" needs/],
 ['"allow" without a reason is refused', d => S(d, 'B06').allow.push({ who: 'dot', what: 'pizzabox' }), /FAIL: "allow" needs/],
 ['allowed contact stays quiet', d => { const s = S(d, 'B06'); s.props[0].path = [['L04.w7-0.05', [-1.0, 2.6, 3.4]], ['L04.w8', [-1.0, 2.6, 3.4]]]; s.allow.push({ who: 'dot', what: 'pizzabox', why: 'test: she hugs it' }) }, null],
 ['walk that was over before its shot began', d => { const a = A(S(d, 'B05'), 'pizza'); a.acts[0].at = 0; a.acts[0].to = [2.75, 0, 1]; a.acts[0].dur = .5 }, /ERR.* the walk at 0 was over/, 'lint_shots.mjs'],
 ['the benchmark itself is clean', () => { }, null]];
const run = ([name, f, want, tool = 'continuity.mjs'], i) => new Promise(ok => { const ep = path.join(T, String(i)); fs.mkdirSync(ep, { recursive: true }); for (const k of ['timings.json', 'lipsync.json']) fs.copyFileSync(path.join(B, k), path.join(ep, k)); const d = JSON.parse(fs.readFileSync(path.join(B, 'shots.json'))); f(d); fs.writeFileSync(path.join(ep, 'shots.json'), JSON.stringify(d));
  execFile('node', [path.join(R, 'studio/direct', tool), tool === 'lint_shots.mjs' ? path.relative(path.join(R, 'studio/episodes'), ep) : ep], { maxBuffer: 1e8 }, (e, out) => { const good = want ? want.test(out) : !e && /PASS/.test(out); console.log(good ? 'PASS' : 'FAIL', name, good ? '' : '\n   ' + out.trim().split('\n').join('\n   ')); ok(good) }) });
const res = []; for (let i = 0; i < F.length; i += 3) res.push(...await Promise.all(F.slice(i, i + 3).map((x, j) => run(x, i + j)))); fs.rmSync(T, { recursive: true, force: true }); const bad = res.filter(x => !x).length; console.log(`planted faults: ${res.length - bad}/${res.length}`); process.exit(bad ? 1 : 0);
