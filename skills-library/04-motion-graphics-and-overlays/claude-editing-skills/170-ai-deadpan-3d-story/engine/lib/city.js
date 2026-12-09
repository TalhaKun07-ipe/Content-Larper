// Plaza set pieces: everything is boxes, cylinders and painted canvases, lit like a film set.
import { THREE, V, rng, clamp } from '/lib/engine.js';
const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.9, ...o });
export const box = (w, h, d, mat, x = 0, y = 0, z = 0) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat.isMaterial ? mat : std(mat)); m.position.set(x, y + h / 2, z); m.castShadow = m.receiveShadow = true; return m; };
export const cyl = (r1, r2, h, mat, x = 0, y = 0, z = 0, n = 20) => { const m = new THREE.Mesh(new THREE.CylinderGeometry(r1, r2, h, n), mat.isMaterial ? mat : std(mat)); m.position.set(x, y + h / 2, z); m.castShadow = m.receiveShadow = true; return m; };
export function canvas(w, h, draw, rep) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 16; if (rep) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); } return t; }
const speck = (g, w, h, n, a, R) => { for (let i = 0; i < n; i++) { g.fillStyle = `rgba(${R() > 0.5 ? '255,255,255' : '0,0,0'},${R() * a})`; const s = 1 + R() * 3; g.fillRect(R() * w, R() * h, s, s); } };

export function paving() {
  const R = rng(4); const t = canvas(1024, 1024, (g, w) => { for (let y = 0; y < 4; y++) for (let x = 0; x < 4; x++) { const l = 186 + R() * 16; g.fillStyle = `rgb(${l},${l - 4},${l - 12})`; g.fillRect(x * 256, y * 256, 256, 256); } speck(g, w, w, 26000, 0.07, R); g.strokeStyle = 'rgba(70,66,62,.75)'; g.lineWidth = 5; for (let i = 0; i <= 4; i++) { g.beginPath(); g.moveTo(i * 256, 0); g.lineTo(i * 256, w); g.moveTo(0, i * 256); g.lineTo(w, i * 256); g.stroke(); } }, [20, 20]);
  const m = new THREE.Mesh(new THREE.PlaneGeometry(72, 72), std('#fff', { map: t, roughness: 0.92 })); m.rotation.x = -Math.PI / 2; m.receiveShadow = true; return m;
}
// a street building: painted upper floors, modelled cornice, shopfront, awning and sign
export function building(w, h, color, seed, shop) {
  const R = rng(seed), g = new THREE.Group(), glass = std('#26333d', { roughness: 0.12, metalness: 0.3 }), trim = std('#e9e2d2');
  const brick = canvas(512, 512, (c) => { c.fillStyle = color; c.fillRect(0, 0, 512, 512); for (let y = 0; y < 32; y++) for (let x = -1; x < 12; x++) { c.fillStyle = `rgba(${R() > 0.5 ? '255,235,215' : '30,10,0'},${R() * 0.13})`; c.fillRect(x * 46 + (y % 2) * 23, y * 16, 44, 14); } }, [w / 2.6, h / 2.6]);
  g.add(box(w, h, 5, std('#fff', { map: brick }), 0, 0, -2.5)); g.add(box(w + 0.3, 0.35, 0.5, trim, 0, h - 0.1, 0.05), box(w, 0.28, 0.22, trim, 0, 3.7, 0.05));
  const n = Math.max(2, Math.round(w / 2.1)); g.lit = [];
  for (let f = 0; 4.5 + f * 2.9 < h - 1.6; f++) for (let i = 0; i < n; i++) { const x = (i + 0.5) * w / n - w / 2, y = 4.5 + f * 2.9; const pane = box(0.95, 1.55, 0.06, R() < 0.35 ? (() => { const m = glass.clone(); g.lit.push(m); return m; })() : glass, x, y, 0.0); g.add(pane, box(1.2, 0.12, 0.22, trim, x, y - 0.12, 0.06), box(1.2, 0.16, 0.16, trim, x, y + 1.55, 0.05), box(0.05, 1.55, 0.1, trim, x, y, 0.02)); }
  g.add(box(w - 0.5, 2.5, 0.08, glass, 0, 0.6, 0.02), box(w - 0.4, 0.6, 0.16, std(shop.c), 0, 0, 0.06), box(w - 0.4, 0.62, 0.2, std('#fff', { map: canvas(1024, 96, (c) => { c.fillStyle = shop.c; c.fillRect(0, 0, 1024, 96); c.fillStyle = '#f4ecd8'; c.font = '700 66px "Playfair Display"'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.letterSpacing = '10px'; c.fillText(shop.t, 512, 50); }) }), 0, 3.08, 0.08));
  for (let i = 1; i < 3; i++) g.add(box(0.12, 2.5, 0.14, std(shop.c), -w / 2 + i * w / 3, 0.6, 0.05));
  const s = 12, aw = new THREE.Group(); for (let i = 0; i < s; i++) { const m = box((w - 0.6) / s, 0.04, 1.35, i % 2 ? '#f2ece0' : shop.a, -(w - 0.6) / 2 + (i + 0.5) * (w - 0.6) / s, 0, 0.65); aw.add(m); } aw.position.set(0, 3.0, 0.1); aw.rotation.x = 0.42; g.add(aw); return g;
}
export function tower(w, h, seed) {
  const R = rng(seed), g = new THREE.Group(), tw = ['#eef1f2', '#dfe7ea', '#f3efe8'][seed % 3];
  const t = canvas(256, 1024, (c) => { c.fillStyle = tw; c.fillRect(0, 0, 256, 1024); for (let y = 0; y < 32; y++) { c.fillStyle = R() < 0.2 ? '#bff4ff' : '#6f8e9e'; c.fillRect(14, y * 32 + 10, 228, 15); } });
  const m = new THREE.Mesh(new THREE.CylinderGeometry(w * 0.36, w * 0.5, h, 28), [std('#fff', { map: t, roughness: 0.35, metalness: 0.1 }), std(tw), std(tw)]); m.position.set(0, h / 2, -2.8); g.add(m);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(w * 0.56, 0.14, 10, 40), std('#8ff', { emissive: '#4fe3ff', emissiveIntensity: 1.6 })); ring.rotation.x = Math.PI / 2; ring.position.set(0, h * 0.62, -2.8); g.add(ring); g.add(box(w, 0.5, 0.6, tw, 0, 3.4, -0.2), box(w - 0.2, 3.3, 0.1, std('#8fb3c2', { roughness: 0.1, metalness: 0.2 }), 0, 0.05, -0.3)); return g;
}
export function tree(seed) {
  const R = rng(seed), g = new THREE.Group(); g.add(cyl(0.07, 0.13, 2.5, '#5b4636', 0, 0, 0)); g.leaf = std('#5d8a3c', { roughness: 1 }); g.crown = new THREE.Group();
  for (let i = 0; i < 9; i++) { const geo = new THREE.IcosahedronGeometry(0.62 + R() * 0.35, 5), p = geo.attributes.position, v = V(); for (let k = 0; k < p.count; k++) { v.fromBufferAttribute(p, k); v.multiplyScalar(0.86 + 0.28 * Math.abs(Math.sin(v.x * 9 + seed) * Math.cos(v.y * 8 + i) * Math.sin(v.z * 7))); p.setXYZ(k, v.x, v.y, v.z); } geo.computeVertexNormals(); const m = new THREE.Mesh(geo, g.leaf); m.position.set((R() - 0.5) * 1.5, 2.8 + R() * 1.3, (R() - 0.5) * 1.5); m.castShadow = m.receiveShadow = true; g.crown.add(m); }
  g.add(g.crown); g.add(box(1.1, 0.16, 1.1, '#8d877c', 0, 0, 0)); return g;
}
export function lamp() { const g = new THREE.Group(), k = std('#1d2321', { roughness: 0.5, metalness: 0.4 }); g.add(cyl(0.05, 0.08, 3.3, k), cyl(0.16, 0.2, 0.35, k), cyl(0.05, 0.22, 0.14, k, 0, 3.72)); g.bulb = std('#f6efdc', { emissive: '#ffcf87', emissiveIntensity: 0 }); g.add(cyl(0.17, 0.11, 0.4, g.bulb, 0, 3.32)); return g; }
export function bench() { const g = new THREE.Group(); for (let i = 0; i < 4; i++) g.add(box(1.7, 0.05, 0.1, '#8a5a34', 0, 0.44, i * 0.12 - 0.18)); for (let i = 0; i < 3; i++) g.add(box(1.7, 0.1, 0.04, '#8a5a34', 0, 0.58 + i * 0.14, -0.28)); for (const x of [-0.75, 0.75]) g.add(box(0.06, 0.95, 0.06, '#222', x, 0, -0.3), box(0.06, 0.44, 0.5, '#222', x, 0, -0.04)); return g; }
export function plinth() {
  const R = rng(9), t = canvas(512, 512, (c) => { c.fillStyle = '#b9b2a4'; c.fillRect(0, 0, 512, 512); speck(c, 512, 512, 16000, 0.12, R); }); const m = std('#fff', { map: t }), g = new THREE.Group();
  g.add(box(1.5, 0.16, 1.5, m), box(1.02, 0.72, 1.02, m, 0, 0.16), box(1.2, 0.12, 1.2, m, 0, 0.88)); g.top = 1.0; return g;
}
export function plaque(lines) {
  const t = canvas(1200, 720, (c, w, h) => { const G = c.createLinearGradient(0, 0, w, h); G.addColorStop(0, '#c79a4e'); G.addColorStop(0.45, '#f0d08a'); G.addColorStop(1, '#a87a34'); c.fillStyle = G; c.fillRect(0, 0, w, h); c.strokeStyle = '#4d3413'; c.lineWidth = 8; c.strokeRect(36, 36, w - 72, h - 72); c.fillStyle = '#3a270d'; c.textAlign = 'center'; c.textBaseline = 'middle'; for (const [x, s, y, k] of lines) { c.font = `${k ?? 800} ${s}px "Playfair Display"`; c.fillText(x, w / 2, y); } for (const [x, y] of [[66, 66], [w - 66, 66], [66, h - 66], [w - 66, h - 66]]) { c.beginPath(); c.arc(x, y, 11, 0, 7); c.fill(); } });
  const m = new THREE.Mesh(new THREE.BoxGeometry(0.8, 0.48, 0.03), std('#fff', { map: t, roughness: 0.42, metalness: 0.35 })); m.castShadow = true; return m;
}
