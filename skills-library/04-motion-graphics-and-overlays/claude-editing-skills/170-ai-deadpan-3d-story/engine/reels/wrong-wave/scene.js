// "Waved at the wrong person": 16 shots, one plaza, four eras. draw(t) is a pure function of time.
import { Actor, makeRenderer, THREE, V, rng, clamp, ease, ramp, lerp } from '/lib/engine.js';
import * as C from '/lib/city.js';

const SMILE = { AK_44: 0.75, AK_45: 0.75, AK_07: 0.5, AK_08: 0.5, AK_03: 0.25, AK_04: 0.3, AK_05: 0.3, AK_48: 0.25, AK_49: 0.25, AK_25: 0.12 };
const FLAT = { AK_36: 0.35, AK_37: 0.35, AK_30: 0.2, AK_31: 0.2 };
const WIDE = { AK_21: 0.9, AK_22: 0.9, AK_03: 0.5, AK_04: 0.4, AK_05: 0.4 };
const JUDGE = { AK_01: 0.55, AK_05: 0.8, AK_19: 0.35, AK_20: 0.35, AK_30: 0.45, AK_31: 0.45 };
const mix = (a, b, k) => { const o = {}; for (const n of new Set([...Object.keys(a), ...Object.keys(b)])) o[n] = lerp(a[n] ?? 0, b[n] ?? 0, k); return o; };
const blink = (f, t, at) => { const k = Math.max(...at.map((x) => clamp(1 - Math.abs(t - x) / 0.085))); return { ...f, AK_09: Math.max(f.AK_09 ?? 0, k), AK_10: Math.max(f.AK_10 ?? 0, k) }; };

export default async ({ w, h, files, timeline }) => {
  await document.fonts.load('800 60px "Playfair Display"'); const L = timeline.lines, W = timeline.words, D = timeline.duration;
  const word = (line, n) => W.filter((x) => x.line === line)[n].s;
  const { scene, camera, comp, film, ao, r } = makeRenderer(w, h);

  // ---------- cast
  const cast = async (n, ...a) => { if (!files[n] || !files[n].some((f) => /body_color/.test(f)) || !files[n].includes('model.fbx')) { console.log('missing', n); return null; } const x = await (await Actor.load(n, files[n])).anims(...a); if (EXTRA.has(n)) for (const m of x.meshes) { m.geometry.morphAttributes = {}; m.morphTargetInfluences = m.morphTargetDictionary = undefined; } scene.add(x.root); return x; };
  const EXTRA = new Set(['Business_Male_07', 'Female_Adult_15', 'Construction_Male_07']);
  const hero = await cast('Male_Adult_13', 'm_wave_01', 'm_idle_touch_hair_01', 'm_idle_neutral_01', 'm_walk_neutral');
  const her = await cast('Female_Adult_01', 'f_wave_01', 'f_walk_neutral', 'f_idle_neutral_01');
  const pal = await cast('Male_Adult_10', 'm_wave_01', 'm_walk_neutral', 'm_idle_neutral_01');
  const cop = await cast('Police_Male_03', 'm_walk_neutral', 'm_idle_neutral_01');
  const mayor = await cast('Business_Male_07', 'm_claphands_01', 'm_idle_neutral_01');
  const c1 = await cast('Female_Adult_15', 'f_claphands_01'), c2 = await cast('Construction_Male_07', 'm_claphands_01');
  const all = [hero, her, pal, cop, mayor, c1, c2].filter(Boolean);

  // ---------- set
  const ground = C.paving(); scene.add(ground);
  const shops = [['CAFÉ', '#2f4a3f', '#b5473a'], ['BOOKS', '#6b2d2a', '#37546b'], ['BAKERY', '#8a5a2b', '#d08a3c'], ['FLOWERS', '#37546b', '#5d7f4e'], ['RECORDS', '#3b3350', '#c2603f'], ['TAILOR', '#2d3b4a', '#8a3b3b']];
  const old = [], neo = [], cols = ['#b8674a', '#cfa777', '#8f9aa0', '#a9564a', '#d8c3a0', '#7f8f78', '#c98a63', '#9c8d86'];
  for (let side = 0; side < 4; side++) for (let i = 0; i < 4; i++) {
    const bw = 7.4, hh = [9.5, 12.4, 10.2, 13.6][(i + side * 3) % 4], sh = shops[(i + side * 2) % 6], g = C.building(bw, hh, cols[(i * 3 + side) % 8], 20 + side * 7 + i, { t: sh[0], c: sh[1], a: sh[2] });
    const n = C.tower(bw, 17 + ((i * 7 + side * 5) % 4) * 5, 40 + side * 5 + i), a = side * Math.PI / 2, x = (i - 1.5) * bw, d = 15;
    for (const q of [g, n]) { q.position.set(x * Math.cos(a) - d * Math.sin(a), 0, -x * Math.sin(a) - d * Math.cos(a)); q.rotation.y = a; scene.add(q); } old.push(g); neo.push(n);
  }
  const trees = [[-5, -7], [5.2, -7.5], [-7.4, 2.5], [7.6, -1.5], [-5.2, 8.5], [5.6, 8], [-9, -4], [9.2, 5]].map(([x, z], i) => { const t = C.tree(60 + i); t.position.set(x, 0, z); scene.add(t); return t; });
  const lamps = [[-2.6, -2.4], [3.2, -3.4], [-3.4, 5.4], [3.6, 6]].map(([x, z]) => { const l = C.lamp(); l.position.set(x, 0, z); scene.add(l); return l; });
  for (const [x, z, a] of [[-6.2, -3.5, 1.2], [5.6, -4.8, -0.6], [-6, 6, 2.2]]) { const b = C.bench(); b.position.set(x, 0, z); b.rotation.y = a; scene.add(b); }
  const plinth = C.plinth(); scene.add(plinth);
  const plq = C.plaque([['MAN WHO WAVED', 112, 235], ['AT THE WRONG PERSON', 88, 365], ['Artist unknown', 56, 530, 500]]); plq.position.set(0, 0.55, 0.525); scene.add(plq);
  const cloth = new THREE.Mesh(new THREE.PlaneGeometry(1.0, 0.72, 30, 20), new THREE.MeshStandardMaterial({ color: '#a3161c', roughness: 0.6, side: THREE.DoubleSide })); cloth.castShadow = true; scene.add(cloth);
  { const p = cloth.geometry.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, Math.sin(p.getX(i) * 34) * 0.022 * (1.3 - (p.getY(i) + 0.36))); cloth.geometry.computeVertexNormals(); }
  // birds
  const { FBXLoader } = await import('three/addons/loaders/FBXLoader.js'); const bt = await new THREE.TextureLoader().loadAsync('/assets/Bird_Sparrow_01/sparrow_color.jpg'); bt.colorSpace = THREE.SRGBColorSpace;
  const birds = []; for (let i = 0; i < 4; i++) { const b = await new FBXLoader().loadAsync('/assets/Bird_Sparrow_01/model.fbx'); b.traverse((n) => { if (n.isMesh) { n.material = new THREE.MeshStandardMaterial({ map: bt, roughness: 0.9 }); n.castShadow = true; n.frustumCulled = false; } }); const g = new THREE.Group(); g.add(b); b.updateMatrixWorld(true); const bb = new THREE.Box3().setFromObject(b), s = bb.getSize(V()); const k = 0.2 / Math.max(s.x, s.y, s.z); b.scale.multiplyScalar(k); b.position.set(0, -bb.min.y * k, 0); scene.add(g); birds.push(g); }
  const nest = new THREE.Group(); { const R = rng(3), m = new THREE.MeshStandardMaterial({ color: '#7a5b38', roughness: 1 }); for (let i = 0; i < 110; i++) { const a = R() * 6.28, s = C.cyl(0.004, 0.004, 0.16, m, 0, 0, 0, 5); s.position.set(Math.cos(a) * (0.075 + R() * 0.035), R() * 0.065, Math.sin(a) * (0.075 + R() * 0.035)); s.rotation.set(Math.PI / 2 + (R() - 0.5) * 0.7, 0, a + (R() - 0.5) * 0.8, 'ZYX'); nest.add(s); } scene.add(nest); }
  const cane = C.cyl(0.013, 0.011, 0.86, '#4a2c18'); const handle = C.cyl(0.015, 0.015, 0.13, '#4a2c18'); handle.rotation.x = Math.PI / 2; handle.position.y = 0.43; cane.add(handle); scene.add(cane);
  const torch = C.cyl(0.028, 0.02, 0.2, '#111'); scene.add(torch);
  // weather
  const RN = 1600, rainG = new THREE.BufferGeometry(), rp = new Float32Array(RN * 6), rs = []; { const R = rng(8); for (let i = 0; i < RN; i++) rs.push([(R() - 0.5) * 12, R() * 7, (R() - 0.5) * 12, 8 + R() * 3]); } rainG.setAttribute('position', new THREE.BufferAttribute(rp, 3));
  const rain = new THREE.LineSegments(rainG, new THREE.LineBasicMaterial({ color: '#c8d8f0', transparent: true, opacity: 0.35 })); rain.frustumCulled = false; scene.add(rain);
  const snow = new THREE.Points(new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(new Float32Array(900 * 3), 3)), new THREE.PointsMaterial({ color: '#fff', size: 0.05 })); snow.frustumCulled = false; scene.add(snow);
  // light
  const sun = new THREE.DirectionalLight('#fff', 3); sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); Object.assign(sun.shadow.camera, { left: -13, right: 13, top: 13, bottom: -13, near: 1, far: 70 }); sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.02; sun.shadow.radius = 2.2; scene.add(sun, sun.target);
  const hemi = new THREE.HemisphereLight('#cfe0ff', '#b09a80', 1); scene.add(hemi); const key = new THREE.SpotLight('#fff', 0, 14, 0.5, 0.7, 1.6); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -0.0005; scene.add(key, key.target);
  const bulb = new THREE.PointLight('#ffb765', 0, 14, 1.5); bulb.position.set(-2.6, 3.4, -2.4); scene.add(bulb); const bulb2 = new THREE.PointLight('#ffb765', 0, 14, 1.5); bulb2.position.set(3.2, 3.4, -3.4); scene.add(bulb2);
  const glint = new THREE.PointLight('#fff', 0, 3, 2); scene.add(glint);
  scene.fog = new THREE.Fog('#cdd9e2', 22, 110); scene.background = new THREE.Color();

  const ERA = {
    day: { sky: '#b9d2e6', sun: ['#fff0d8', 4.0, -5, 8, 6], hemi: ['#cfe2ff', '#bfa888', 1.25], exp: 1.0, sat: 1.02, vig: 0.5 },
    noon: { sky: '#a8cbe8', sun: ['#fff6e6', 4.4, 5, 10, 6], hemi: ['#cfe2ff', '#c4ae90', 1.3], exp: 1.0, sat: 1.05, vig: 0.45 },
    night: { sky: '#0a1020', sun: ['#6f8fd8', 0.55, 4, 8, -5], hemi: ['#3a4c78', '#12131c', 0.55], exp: 1.15, sat: 0.95, vig: 0.75, lamp: 1, wet: 1 },
    dusk: { sky: '#f0b98a', sun: ['#ffab62', 4.6, -7, 4.2, 9], hemi: ['#b9b6e0', '#b98c6c', 1.15], exp: 1.02, sat: 1.06, vig: 0.6, lamp: 0.25 },
  };
  function era(e, o = {}) {
    const E = { ...ERA[e], ...o }; scene.background.set(E.sky); scene.fog.color.set(E.sky); sun.color.set(E.sun[0]); sun.intensity = E.sun[1]; sun.position.set(E.sun[2], E.sun[3], E.sun[4]).multiplyScalar(2.4); hemi.color.set(E.hemi[0]); hemi.groundColor.set(E.hemi[1]); hemi.intensity = E.hemi[2];
    r.toneMappingExposure = E.exp * 0.97; film.uniforms.sat.value = E.sat; film.uniforms.con.value = 1.24; film.uniforms.vig.value = E.vig + 0.18; const l = E.lamp ?? 0; bulb.intensity = bulb2.intensity = l * 26; for (const x of lamps) x.bulb.emissiveIntensity = l * 4; for (const b of old) for (const m of b.lit) { m.emissive.set('#ffb45e'); m.emissiveIntensity = l * 0.9; }
    ground.material.roughness = E.wet ? 0.28 : 0.92; ground.material.color.set(E.ground ?? (E.wet ? '#8d93a0' : '#ffffff')); rain.visible = !!E.wet;
  }
  const future = (n) => old.forEach((b, i) => { const on = (i * 5) % 16 < n; b.visible = !on; neo[i].visible = on; });
  const leaves = (c, s = 1) => trees.forEach((t, i) => { t.leaf.color.set(c).offsetHSL(((i % 3) - 1) * 0.012, 0, ((i % 4) - 1.5) * 0.02); t.crown.visible = s > 0; t.crown.scale.setScalar(Math.max(s, 0.01)); });
  const cam = (p, l, f = 35, roll = 0) => { camera.fov = f; camera.position.set(...p); camera.up.set(Math.sin(roll), Math.cos(roll), 0); camera.lookAt(...l); camera.updateProjectionMatrix(); };
  const mv = (a, b, k) => a.map((x, i) => lerp(x, b[i], k));
  const top = plinth.top, WAVE = 1.42;
  // the statue: one frozen frame of the wave, for sixty years
  const statue = (bz = 0) => { hero.at(0, top, 0, 0).pose({ m_wave_01: [WAVE, 1] }); hero.root.visible = true; hero.look.uBronze.value = bz; };
  const palm = () => hero.wpos('R_Finger2').add(V(0, 0.1, 0));
  const bird = (i, p, yaw, t = 0) => { const b = birds[i]; b.visible = true; b.position.copy(p); b.rotation.set(0, yaw + (Math.floor(t * 1.7 + i * 0.6) % 3 - 1) * 0.35, 0); };
  const aged = (x, k) => (x.look.uOld.value = k);
  const stoop = (x, a) => { const rt = V(1, 0, 0).applyQuaternion(x.root.quaternion); x.turnAxis('Spine1', rt, a * 0.6); x.turnAxis('Spine2', rt, a * 0.6); x.turnAxis('Neck', rt, -a * 0.9); };
  const still = (t) => Math.sin(t * 1.9) * 0.0016;

  // ---------- shots: [start, draw(t seconds into the shot, T absolute, length)]
  const S = [];
  const shot = (at, fn) => S.push({ at, fn });

  // 1 she waves, over his shoulder
  shot(0, (t) => { era('day'); hero.at(-1.5, 0, 0, 0).pose({ m_idle_neutral_01: [2 + t * 0.4] }); hero.root.visible = true;
    her.root.visible = true; her.at(-1.12, 0, 4.3 - t * 0.35, Math.PI).pose({ f_wave_01: [1.05 + t * 1.0, 1] }); her.face(SMILE); her.eyes(0, 0);
    cam([-1.0, 1.66, -1.75 + t * 0.1], [-1.22, 1.45, 3.6], 34); });
  // 2 he waves back, happy; then the man behind him steps out, also waving
  shot(word('hook', 3) + 0.22, (t, T) => { era('day'); const out = ramp(T, word('hook', 5) - 0.1, word('hook', 7) + 0.25), real = ramp(T, word('hook', 7) + 0.15, word('hook', 9) + 0.15); hero.root.visible = pal.root.visible = true;
    const up = ramp(t, -0.25, 0.28); hero.at(-1.5, 0, 0, 0).pose({ m_idle_neutral_01: [2, 1 - up], m_wave_01: [0.55 + t * lerp(1.15, 0.72, real), up] }); hero.eyes(lerp(0, 0.5, real), 0); hero.face(mix(SMILE, { ...WIDE, AK_46: 0.5, AK_47: 0.5 }, real));
    pal.at(lerp(-1.72, -0.8, out), 0, -1.5, 0.1).pose({ m_wave_01: [0.5 + t * 1.2, 1] }); pal.face(SMILE);
    cam([-1.3, 1.62, 3.5 - t * 0.12], [-1.35, 1.56, 0], 40); });
  // 3 most people just fix their hair (he has none)
  shot(L.hair.start - 0.06, (t, T, d) => { era('day'); for (const x of [hero, pal, her]) x.root.visible = true; hero.at(-1.5, 0, 0, 0.12).pose({ m_idle_touch_hair_01: [0.75 + t * 0.95] }); hero.eyes(Math.sin(t * 5) > 0 ? 0.28 : -0.28, -0.05); hero.face({ ...FLAT, AK_03: 0.7, AK_46: 0.35, AK_47: 0.35 });
    pal.at(-0.62, 0, -2.6, -0.1).pose({ m_idle_neutral_01: [t] }); her.at(-0.02, 0, -2.75, -0.35).pose({ f_idle_neutral_01: [t] }); pal.head(-0.2, 0.05); her.head(-0.15, 0.05); pal.face(JUDGE); her.face(JUDGE);
    cam(mv([-1.2, 1.64, 3.1], [-1.2, 1.64, 2.9], t / d), [-1.18, 1.5, 0], 38); });
  // 4 that's a mistake: hand still on the bald head, eyes find the lens
  shot(L.mistake.start - 0.05, (t, T, d) => { era('day'); hero.root.visible = true; hero.at(-1.5, 0, 0, 0.12).pose({ m_idle_touch_hair_01: [2.65] }); const k = ramp(t, 0.35, 0.5); hero.head(lerp(0, -0.05, k), -0.16); const hp = hero.wpos('Head'); hero.eyes(lerp(0.42, 0.05, k), lerp(0.05, 0, k)); hero.face(blink(FLAT, t, [0.4])); cam([hp.x + 0.2, hp.y + 0.06, hp.z + lerp(1.32, 1.16, t / d)], [hp.x + 0.035, hp.y + 0.075, hp.z], 27); });
  // 5 now two people know
  shot(L.know.start - 0.08, (t, T, d) => { era('day', { sun: ['#fff0d8', 3.6, -7, 7, 5] }); her.root.visible = pal.root.visible = true; const n = ramp(T, word('know', 3) - 0.05, word('know', 3) + 0.35);
    pal.at(-3.3, 0, -2.6, 0.12).pose({ m_idle_neutral_01: [1 + t * 0.3] }); her.at(-2.74, 0, -2.52, -0.12).pose({ f_idle_neutral_01: [1 + t * 0.3] }); pal.head(lerp(0.75, -0.1, n), -0.02); her.head(lerp(-0.75, 0.1, n), -0.06); pal.face(blink(JUDGE, t, [1.9])); her.face(blink(JUDGE, t, [1.9]));
    cam([-3.0, 1.54, 0.2 - t * 0.05], [-3.0, 1.52, -2.5], 33); });
  // 6 there are three steps: everyone in profile, one empty plinth
  const wide = (k) => cam(mv([10.2, 1.5, -0.1], [9.7, 1.5, -0.1], k), [0, 1.5, -0.1], 37);
  shot(L.steps.start - 0.1, (t, T) => { era('noon', { sun: ['#fff2dc', 4.3, 7, 8, 3.5] }); for (const x of [hero, her, pal]) x.root.visible = true; hero.at(0.1, 0, 1.45, Math.PI).pose({ m_idle_neutral_01: [3 + t * 0.2] }); her.at(0.1, 0, -1.1, 0).pose({ f_idle_neutral_01: [1 + t * 0.2] }); pal.at(0.1, 0, -1.72, 0).pose({ m_idle_neutral_01: [5 + t * 0.2] }); wide(t / 5); });
  // 7 first, keep your arm up
  shot(L.arm.start - 0.1, (t, T) => { era('noon', { sun: ['#fff2dc', 4.3, 7, 8, 3.5] }); for (const x of [hero, her, pal]) x.root.visible = true; const a = T - word('arm', 1), up = ease(a / 0.3); hero.at(0.1, 0, 1.45, Math.PI).pose({ m_idle_neutral_01: [3.4, 1 - up], m_wave_01: [WAVE, up] });
    const look = ramp(T, word('arm', 4) + 0.1, word('arm', 4) + 0.5); her.at(0.1, 0, -1.1, 0).pose({ f_idle_neutral_01: [1.3] }); pal.at(0.1, 0, -1.72, 0).pose({ m_idle_neutral_01: [5.3] }); her.head(0, -0.28 * look); pal.head(0, -0.28 * look); wide(0.36 + t / 5); });
  // 8 you weren't waving: night, rain, a torch beam finds him
  const torchOn = (p, to, i) => { key.position.copy(p); key.target.position.copy(to); key.target.updateMatrixWorld(); key.intensity = i; key.color.set('#fff3d6'); key.angle = 0.26; };
  shot(L.statue.start - 0.25, (t, T, d) => { era('night'); statue(); hero.look.uWet.value = 1; if (cop) { cop.root.visible = true; cop.look.uWet.value = 1; cop.at(-1.15, 0, 3.1 - Math.min(t, 1.5) * 0.85, Math.PI - 0.42).pose({ m_walk_neutral: [t * 0.95] }); const h = cop.wpos('R_UpperArm').add(V(0.2, 0.0, -0.45)); cop.reach('R', h, cop.wpos('R_UpperArm').add(V(-0.3, -0.6, 0.1))); torch.visible = true; torch.position.copy(cop.wpos('R_Hand')).add(V(0.02, 0.0, -0.1)); torch.rotation.set(-Math.PI / 2 + 0.35, 0, 0); }
    torchOn(V(-0.7, 1.5, 2.2 - Math.min(t, 1.5) * 0.7), V(0, lerp(1.3, 2.62, ramp(t, 0.3, 1.1)), 0), 14); key.angle = 0.42; key.penumbra = 0.9; cam(mv([2.3, 0.7, 4.3], [2.1, 0.7, 4.1], t / d), [-0.15, 1.72, 0.2], 37); });
  // 9 you're a statue: nose to nose with the law
  shot(word('statue', 2) + 0.28, (t, T, d) => { era('night'); statue(); hero.look.uWet.value = 1; const h0 = hero.wpos('Head'); const off = ramp(T, L.statue.end + 0.15, L.statue.end + 0.6); hero.eyes(lerp(0, -0.62, ramp(T, L.statue.end + 0.55, L.statue.end + 0.68)), 0.02); hero.face(FLAT);
    if (cop) { cop.root.visible = true; cop.look.uWet.value = 1; cop.at(h0.x - 0.12 - off * 1.1, top - 0.02, h0.z + 0.62 + off * 0.1, Math.PI - 0.1 - off * 1.2).pose({ m_idle_neutral_01: [2 + t * 0.5] }); cop.head(0.1 * Math.sin(t * 2.2), 0.04); cop.face(JUDGE); }
    torchOn(V(h0.x + 0.75, h0.y - 0.1, h0.z + 1.5), h0.clone().add(V(0, 0.06, 0)), lerp(7, 2, off)); key.angle = 0.5; key.penumbra = 1; cam([h0.x + 1.75, h0.y + 0.08, h0.z + 0.52], [h0.x, h0.y + 0.05, h0.z + 0.3], 30); });
  // 10 the unveiling
  shot(L.plaque.start - 0.2, (t, T, d) => { era('noon'); statue(); hero.face(FLAT); plq.visible = cloth.visible = true; const f = Math.max(0, T - word('plaque', 5)); cloth.position.set(f * 0.12, 0.6 - 4.2 * f * f, 0.575 + f * 0.25); cloth.rotation.set(-f * 1.2, 0, f * 0.6); if (cloth.position.y < -0.2) cloth.visible = false; bird(0, palm(), 0.4, T);
    if (mayor) { mayor.root.visible = true; mayor.at(0.78, 0, 0.85, -0.35).pose({ m_claphands_01: [t * 1.0] }); mayor.face(SMILE); } if (c1) { c1.root.visible = true; c1.at(-0.42, 0, 3.0, Math.PI - 0.15).pose({ f_claphands_01: [0.3 + t] }); } if (c2) { c2.root.visible = true; c2.at(0.5, 0, 3.25, Math.PI + 0.12).pose({ m_claphands_01: [0.8 + t * 1.1] }); }
    cam(mv([0.1, 2.25, 5.7], [0.06, 2.2, 5.35], t / d), [0.05, 1.45, 0], 38); });
  // 11 nobody questions a plaque
  shot(L.nobody.start - 0.12, (t, T, d) => { era('noon'); statue(); plq.visible = true; cam(mv([0.12, 0.72, 3.0], [0.03, 0.66, 2.72], ease(t / d)), [0, 0.6, 0.5], 37); });
  // 12 he reads it
  shot(L.nobody.end + 0.22, (t) => { era('noon'); statue(); plq.visible = true; bird(0, palm(), 0.4, t + 3); const p = hero.wpos('Head'), k = ramp(t, 0.22, 0.34); hero.eyes(0, 0.75 * k); hero.face({ ...FLAT, AK_11: 0.95 * k, AK_12: 0.95 * k, AK_01: 0.5 * k, AK_02: 0.5 * k, AK_09: 0.25 * k, AK_10: 0.25 * k }); cam([p.x + 0.1, p.y - 0.1, p.z + 1.05], [p.x - 0.03, p.y + 0.02, p.z], 30); });
  // 13 wait sixty years: locked camera, the world runs
  shot(L.wait.start - 0.15, (t, T, d) => { const k = clamp((T - word('wait', 1)) / (d - (word('wait', 1) - L.wait.start) - 0.45)), y = k * 6, s = y % 1, n = Math.floor(y), a = y * Math.PI * 2; const win = clamp(1 - Math.abs(s - 0.78) / 0.2) * (k < 1 ? 1 : 0);
    era('noon', { sun: ['#fff0da', 4.2, Math.cos(a) * 8, 7, 5 + Math.sin(a) * 2], sky: win > 0.4 ? '#c6ccd4' : '#a8cbe8', ground: win > 0.3 ? '#f4f8ff' : '#ffffff' }); if (k >= 1) era('noon', { sun: ['#fff0da', 4.2, 5, 9, 6] }); future(Math.floor(k * 17)); leaves(win > 0.3 ? '#dfe7ee' : s > 0.45 && k < 1 ? '#d07a2a' : '#5d8a3c', 1 + k * 0.35);
    statue(ease(k)); hero.look.uSnow.value = win > 0.3 ? 1 : 0; hero.face(FLAT); plq.visible = true; const P = palm(); if (n >= 0) bird(0, P, 0.4, T * 3); if (n >= 1) bird(1, hero.wpos('Head').add(V(0, 0.2, -0.02)), -0.5, T * 3); if (n >= 2) bird(2, hero.wpos('L_UpperArm').add(V(0.02, 0.065, 0)), 0.2, T * 3); if (n >= 4) { nest.visible = true; nest.position.copy(P).add(V(0, -0.02, 0)); bird(0, P.clone().add(V(0, 0.02, 0)), 0.4, T * 3); }
    if (win > 0.3) { snow.visible = true; const p = snow.geometry.attributes.position, R = rng(n + 5); for (let i = 0; i < 900; i++) p.setXYZ(i, (R() - 0.5) * 9, (R() * 6 - T * 5 % 6 + 6) % 6, (R() - 0.3) * 6); p.needsUpdate = true; }
    cam([0, 1.5, 6.6], [0, 1.95, 0], 38); });
  // the end of the world as he knows it
  const later = () => { era('dusk'); future(99); leaves('#6d8f3c', 1.35); statue(1); plq.visible = true; nest.visible = true; const P = palm(); nest.position.copy(P).add(V(0, -0.02, 0)); return P; };
  const herOld = (z, t, wave) => { her.root.visible = true; aged(her, 1); her.at(0.42, 0, z, Math.PI).pose(wave ? { f_wave_01: [0.45 + t * 0.85, wave], f_idle_neutral_01: [1, 1 - wave] } : { f_walk_neutral: [t * 0.62] }); stoop(her, lerp(0.34, 0.16, wave)); if (wave < 0.02) her.head(0, -0.1);
    const s = her.wpos('L_UpperArm'), f = her.fwd(), g = wave ? 0 : Math.sin(t * 0.62 / 1.07 * 6.28) * 0.14, hnd = V(s.x - 0.1, 0.9, s.z).addScaledVector(f, 0.24 + g); her.reach('L', hnd, s.clone().addScaledVector(f, -1).add(V(0, -0.4, 0))); cane.visible = true; cane.position.set(hnd.x, 0.43, hnd.z).addScaledVector(f, 0.03); cane.rotation.set(g * 0.5, 0, 0); };
  // 14 one day she'll come back
  shot(L.back.start - 0.2, (t, T, d) => { const P = later(); bird(0, P, 2.8, T); herOld(5.2 - t * 0.46, t, 0); cam(mv([-1.7, 2.35, -1.6], [-1.6, 2.3, -1.45], t / d), [0.3, 1.3, 3.6], 38); });
  // 15 and she'll wave
  shot(L.wave.start - 0.15, (t, T) => { later(); hero.root.visible = false; nest.visible = false; herOld(4.1, t, ease((t - 0.1) / 0.4) || 0.001); her.face(mix(FLAT, SMILE, ramp(t, 0.1, 0.5))); cam([0.3, 1.72, 1.75 + t * 0.06], [0.38, 1.36, 4.1], 33); });
  // 16 sixty years of hope, in two eyes
  shot(L.wave.end + 0.12, (t) => { later(); era('dusk', { sun: ['#ffe6cc', 3.4, -7, 5, 9], hemi: ['#c4d2f2', '#7d8a7a', 1.35] }); const p = hero.wpos('Head'); glint.position.set(p.x + 0.25, p.y + 0.1, p.z + 0.7); glint.intensity = 1.6 * ramp(t, 0.1, 0.3); const k = ramp(t, 0.12, 0.28), s = ramp(t, 0.35, 0.95); hero.eyes(lerp(0, 0.12, k), lerp(0, 0.16, k)); hero.face({ ...mix({ ...FLAT }, { ...WIDE, AK_44: 0.7, AK_45: 0.7, AK_07: 0.3, AK_08: 0.3 }, s), AK_21: 1 * k, AK_22: 1 * k, AK_03: 0.8 * k }); cam([p.x + 0.2, p.y - 0.02, p.z + 1.25 - t * 0.07], [p.x, p.y + 0.07, p.z], 27); });
  // 17 not at you: same frame as shot 2, sixty years on
  shot(L.not.start - 0.22, (t, T) => { const P = later(); bird(0, P, 0.5, T); bird(1, hero.wpos('Head').add(V(0, 0.2, -0.02)), -0.5, T); const out = ramp(t, -0.05, 0.75), fall = ramp(T, L.not.end + 0.1, L.not.end + 0.75); pal.root.visible = true; aged(pal, 1); pal.at(lerp(0.2, 1.2, out), 0.0, -0.95, 0.05).pose({ m_wave_01: [0.5 + t * 0.95, 1] }); stoop(pal, 0.1); pal.face(SMILE);
    hero.eyes(lerp(0.0, 0.6, ramp(T, L.not.end + 0.2, L.not.end + 0.32)), lerp(0.1, 0.3, fall)); hero.face(mix({ ...WIDE, AK_44: 0.62, AK_45: 0.62 }, { ...FLAT, AK_30: 0.5, AK_31: 0.5 }, fall)); cam([0.55, 1.68, 4.1 - t * 0.05], [0.5, 1.85, 0], 42); });

  const reset = () => { for (const a of all) { a.root.visible = false; for (const k in a.look) a.look[k].value = 0; } for (const o of [plq, cloth, nest, cane, torch, rain, snow, ...birds]) o.visible = false; key.intensity = 0; glint.intensity = 0; leaves('#5d8a3c'); future(0); };
  return { duration: D, draw(T) {
    let i = S.length - 1; while (i && T < S[i].at - 1e-6) i--; const s = S[i], t = T - s.at, d = (S[i + 1]?.at ?? D) - s.at; reset(); s.fn(t, T, d);
    if (rain.visible) { for (let k = 0; k < RN; k++) { const [x, y, z, v] = rs[k], yy = (((y - T * v) % 7) + 7) % 7; rp.set([x, yy, z, x + 0.01, yy + 0.2, z], k * 6); } rainG.attributes.position.needsUpdate = true; }
    film.uniforms.time.value = Math.round(T * 30) % 97; comp.render(); }, shots: S.map((x) => +x.at.toFixed(2)) };
};
