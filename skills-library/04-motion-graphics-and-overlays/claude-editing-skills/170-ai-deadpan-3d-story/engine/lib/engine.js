// reel3d engine: Rocketbox actors with mocap, gaze, faces and arm posing; film-style rendering. Everything is a pure function of time.
import * as THREE from 'three';
import { FBXLoader } from 'three/addons/loaders/FBXLoader.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { GTAOPass } from 'three/addons/postprocessing/GTAOPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
export { THREE };

export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const ease = (x) => { x = clamp(x); return x * x * (3 - 2 * x); };
export const ramp = (t, a, b) => ease((t - a) / (b - a));
export const lerp = (a, b, k) => a + (b - a) * k;
export const V = (x, y, z) => new THREE.Vector3(x, y, z);
export const rng = (s) => () => ((s = Math.imul(s ^ (s >>> 15), s | 1), s ^= s + Math.imul(s ^ (s >>> 7), s | 61), (s ^ (s >>> 14)) >>> 0) / 4294967296);

const fbx = new FBXLoader(), tex = new THREE.TextureLoader();
const A = '/assets/';
const quiet = console.warn; console.warn = (...a) => /FBXLoader|THREE.PropertyBinding/.test(String(a[0])) ? 0 : quiet(...a);

async function map(url, srgb) { const t = await tex.loadAsync(url); t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.anisotropy = 8; t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; }

const clips = {};
export async function clip(name) { return clips[name] ??= fbx.loadAsync(`${A}anims/${name}.fbx`).then((o) => o.animations.reduce((a, b) => (b.tracks.length > a.tracks.length ? b : a))); }

const _q = new THREE.Quaternion(), _q2 = new THREE.Quaternion(), _a = V(), _b = V(), _c = V(), _m = new THREE.Matrix4();

export class Actor {
  static async load(name, files) {
    const a = new Actor(); a.name = name; a.root = new THREE.Group();
    const o = await fbx.loadAsync(`${A}${name}/model.fbx`); o.scale.setScalar(0.01); a.model = o; a.root.add(o);
    const pick = (k) => files.find((f) => f.includes(k));
    const maps = {};
    for (const part of ['body', 'head', 'opacity', 'equipment']) if (pick(`${part}_color`)) maps[part] = { map: await map(`${A}${name}/${pick(`${part}_color`)}`, true), normalMap: pick(`${part}_normal`) ? await map(`${A}${name}/${pick(`${part}_normal`)}`) : null };
    a.mats = {}; a.meshes = []; a.bones = {};
    o.traverse((n) => {
      if (n.isBone || /^Bip/.test(n.name)) a.bones[n.name.replace(/^Bip01_?/, '') || 'Root'] ??= n;
      if (!n.isMesh) return;
      n.castShadow = n.receiveShadow = true; n.frustumCulled = false; a.meshes.push(n);
      const conv = (m) => {
        const part = /opac|hair|lash/i.test(m.name) ? 'opacity' : /head|face/i.test(m.name) ? 'head' : /equip/i.test(m.name) && maps.equipment ? 'equipment' : 'body';
        return a.mats[m.name] ??= Object.assign(new THREE.MeshStandardMaterial({ ...maps[part] ?? maps.body, roughness: part === 'head' ? 0.62 : 0.85, metalness: 0,
          ...(part === 'opacity' ? { alphaTest: 0.35, side: THREE.DoubleSide, roughness: 0.7 } : {}) }), { name: m.name, part });
      };
      n.material = Array.isArray(n.material) ? n.material.map(conv) : conv(n.material);
    });
    a.look = { uBronze: { value: 0 }, uOld: { value: 0 }, uSnow: { value: 0 }, uWet: { value: 0 } };
    for (const m of Object.values(a.mats)) m.onBeforeCompile = (sh) => {
      Object.assign(sh.uniforms, a.look);
      sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute float aEye; attribute float aHair; varying float vEye, vHair; varying vec3 vRest, vWN;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvEye=aEye; vHair=aHair; vRest=position;').replace('#include <defaultnormal_vertex>', '#include <defaultnormal_vertex>\nvWN=normalize((vec4(transformedNormal,0.)*viewMatrix).xyz);');
      sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>
        uniform float uBronze,uOld,uSnow,uWet; varying float vEye,vHair; varying vec3 vRest,vWN;
        float hh(vec3 p){p=fract(p*.3183+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
        float nn(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(hh(i),hh(i+vec3(1,0,0)),f.x),mix(hh(i+vec3(0,1,0)),hh(i+vec3(1,1,0)),f.x),f.y),mix(mix(hh(i+vec3(0,0,1)),hh(i+vec3(1,0,1)),f.x),mix(hh(i+vec3(0,1,1)),hh(i+vec3(1,1,1)),f.x),f.y),f.z);}`)
        .replace('#include <map_fragment>', `#include <map_fragment>
        float lum=dot(diffuseColor.rgb,vec3(.3,.59,.11)); float skin=1.-vEye;
        ${m.part === 'opacity' ? 'float hair=1.;' : 'float hair=vHair;'}
        diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.62,.62,.64)*(.45+1.1*pow(lum,.45)),uOld*hair*skin);
        diffuseColor.rgb=mix(diffuseColor.rgb,mix(vec3(lum),diffuseColor.rgb,.72)*1.02,uOld*(1.-hair)*skin);
        float n1=nn(vRest*vec3(.22,.05,.22)), n2=nn(vRest*.9); float pat=clamp(.62+.75*(n1-.5)+.3*(n2-.5)+vWN.y*.22,0.,1.);
        vec3 bz=mix(vec3(.085,.06,.035),vec3(.17,.35,.28),pat)*(.45+1.05*sqrt(lum)); float B=uBronze*skin; diffuseColor.rgb=mix(diffuseColor.rgb,bz,B);
        float sn=smoothstep(.35,.7,vWN.y+(n2-.5)*.3)*uSnow*skin; diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.88,.92,.97),sn); diffuseColor.rgb*=1.-.3*uWet*skin;`)
        .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor=mix(mix(roughnessFactor,.3,uWet),mix(.42,.75,pat),B); roughnessFactor=mix(roughnessFactor,.16,vEye);')
        .replace('#include <metalnessmap_fragment>', '#include <metalnessmap_fragment>\nmetalnessFactor=mix(0.,mix(.4,.1,pat),B*(1.-sn));');
    };
    // per-vertex masks: eyeballs (never turn to bronze) and hair (turns grey with age)
    o.updateMatrixWorld(true);
    for (const m of a.meshes) {
      const g = m.geometry, N = g.attributes.position.count, eye = new Float32Array(N), hair = new Float32Array(N);
      if (m.isSkinnedMesh) {
        const B = m.skeleton.bones.map((b) => b.name.replace(/^Bip01_?/, '')), si = g.attributes.skinIndex, sw = g.attributes.skinWeight;
        const hi = B.indexOf('Head'), hp = a.bones.Head.getWorldPosition(V()).multiplyScalar(100), ep = a.bones.LEye?.getWorldPosition(V()).multiplyScalar(100) ?? hp, P = g.attributes.position, v = V();
        for (let i = 0; i < N; i++) {
          let e = 0, h = 0; for (let k = 0; k < 4; k++) { const n = B[si.getComponent(i, k)], w = sw.getComponent(i, k); if (n === 'LEye' || n === 'REye') e += w; if (n === 'Head') h += w; }
          eye[i] = e > 0.6 ? 1 : 0; v.fromBufferAttribute(P, i).applyMatrix4(m.matrixWorld).multiplyScalar(100);
          const back = ep.z - v.z; // cm behind the eyes
          const line = ep.y + 6.4 - Math.max(0, back - 1.5) * 1.15; hair[i] = h > 0.3 ? clamp((v.y - line) / 1.2) * (v.y > hp.y - 2 ? 1 : 0) : 0;
        }
      }
      g.setAttribute('aEye', new THREE.BufferAttribute(eye, 1)); g.setAttribute('aHair', new THREE.BufferAttribute(hair, 1));
    }
    a.bind = {}; for (const k in a.bones) a.bind[k] = { p: a.bones[k].position.clone(), q: a.bones[k].quaternion.clone() };
    a.actions = {}; return a;
  }
  // mocap is sampled directly, not through AnimationMixer: the mixer skips unchanged values, which breaks held poses
  async anims(...names) {
    for (const n of names) {
      const c = await clip(n), tr = [];
      for (const t of c.tracks) { const [, node, prop] = t.name.match(/^(.*)\.(\w+)$/) ?? []; const k = node?.replace(/^Bip01_?/, '') || 'Root'; if (/^Bip01/.test(node) && this.bones[k] && (prop === 'quaternion' || (prop === 'position' && (k === 'Root' || k === 'Pelvis')))) tr.push({ k, prop, it: t.createInterpolant() }); }
      this.actions[n] = { dur: c.duration, tr };
    }
    return this;
  }
  // mix: {clip: [seconds, weight = 1]}; clips loop. The hips stay over the root (no travel).
  pose(mix) {
    for (const k in this.bind) { this.bones[k].position.copy(this.bind[k].p); this.bones[k].quaternion.copy(this.bind[k].q); }
    let sum = 0; const q = new THREE.Quaternion();
    for (const n in mix) {
      const [t, w = 1] = mix[n], A = this.actions[n]; if (w <= 0.0001) continue; sum += w; const f = w / sum, tt = ((t % A.dur) + A.dur) % A.dur;
      for (const { k, prop, it } of A.tr) { const v = it.evaluate(tt), o = this.bones[k]; if (prop === 'quaternion') o.quaternion.slerp(q.fromArray(v).normalize(), f); else o.position.lerp(_a.fromArray(v), f); }
    }
    const r = this.bones.Root; r.position.x = this.bind.Root.p.x; r.position.z = this.bind.Root.p.z; this.face({});
    this.root.updateMatrixWorld(true); return this;
  }
  at(x, y, z, yaw = 0) { this.root.position.set(x, y, z); this.root.rotation.y = yaw; this.root.updateMatrixWorld(true); return this; }
  face(w) { for (const m of this.meshes) if (m.morphTargetDictionary) { m.morphTargetInfluences.fill(0); m.short ??= Object.fromEntries(Object.entries(m.morphTargetDictionary).map(([k, i]) => [k.match(/(AK_\d\d|VI_\d\d)/)?.[1] ?? k, i])); for (const k in w) if (m.short[k] !== undefined) m.morphTargetInfluences[m.short[k]] = w[k]; } return this; }
  wpos(b, out = V()) { return this.bones[b].getWorldPosition(out); }
  // apply a world-space rotation to a bone
  turn(b, qWorld) { const n = this.bones[b]; n.parent.getWorldQuaternion(_q2); n.quaternion.premultiply(_q2.clone().invert().multiply(qWorld).multiply(_q2)); n.updateMatrixWorld(true); return this; }
  turnAxis(b, axis, ang) { return this.turn(b, _q.setFromAxisAngle(axis, ang).clone()); }
  // body directions in the world
  fwd(out = V()) { return out.set(0, 0, 1).applyQuaternion(this.root.getWorldQuaternion(_q)); }
  // swing a limb bone so that it points from itself to `target`
  aim(b, child, target, k = 1) { this.wpos(b, _a); this.wpos(child, _b).sub(_a).normalize(); _c.copy(target).sub(_a).normalize(); _q.setFromUnitVectors(_b, _c); if (k < 1) _q.slerp(new THREE.Quaternion(), 1 - k); return this.turn(b, _q.clone()); }
  // two-bone arm reach: hand to target, elbow towards pole
  reach(side, target, pole, k = 1) {
    const U = `${side}_UpperArm`, F = `${side}_Forearm`, H = `${side}_Hand`;
    const keep = [U, F].map((b) => this.bones[b].quaternion.clone());
    const s = this.wpos(U), e = this.wpos(F), h = this.wpos(H), l1 = s.distanceTo(e), l2 = e.distanceTo(h);
    const d = target.clone().sub(s), L = Math.min(d.length(), (l1 + l2) * 0.998); d.normalize();
    const x = (l1 * l1 - l2 * l2 + L * L) / (2 * L), y = Math.sqrt(Math.max(0, l1 * l1 - x * x));
    const p = pole.clone().sub(s); p.addScaledVector(d, -p.dot(d)).normalize();
    this.aim(U, F, s.clone().addScaledVector(d, x).addScaledVector(p, y)); this.aim(F, H, s.clone().addScaledVector(d, L));
    if (k < 1) [U, F].forEach((b, i) => { const n = this.bones[b], q = n.quaternion.clone(); n.quaternion.copy(keep[i]).slerp(q, k); n.updateMatrixWorld(true); });
    return this;
  }
  // head yaw / pitch in radians, relative to the body (yaw + = actor's left)
  head(yaw, pitch = 0) {
    const up = V(0, 1, 0), right = V(1, 0, 0).applyQuaternion(this.root.getWorldQuaternion(new THREE.Quaternion()));
    for (const [b, k] of [['Neck', 0.4], ['Head', 0.6]]) { this.turnAxis(b, up, yaw * k); this.turnAxis(b, right.clone().applyAxisAngle(up, yaw * 0.7), pitch * k); } return this;
  }
  eyes(yaw, pitch = 0) {
    const q = this.bones.Head.getWorldQuaternion(new THREE.Quaternion()).multiply(this.headBindInv ??= this._hb());
    const up = V(0, 1, 0).applyQuaternion(q), right = V(1, 0, 0).applyQuaternion(q);
    for (const b of ['LEye', 'REye', 'L_Eye', 'R_Eye']) if (this.bones[b]) { this.turnAxis(b, up, yaw); this.turnAxis(b, right, pitch); } return this;
  }
  _hb() { // inverse of the head's rest rotation, so head axes become x right, y up, z forward
    const saved = {}; for (const k in this.bind) { saved[k] = [this.bones[k].position.clone(), this.bones[k].quaternion.clone()]; this.bones[k].position.copy(this.bind[k].p); this.bones[k].quaternion.copy(this.bind[k].q); }
    const r = this.root.quaternion.clone(); this.root.quaternion.identity(); this.root.updateMatrixWorld(true);
    const q = this.bones.Head.getWorldQuaternion(new THREE.Quaternion()).invert();
    for (const k in saved) { this.bones[k].position.copy(saved[k][0]); this.bones[k].quaternion.copy(saved[k][1]); } this.root.quaternion.copy(r); this.root.updateMatrixWorld(true); return q;
  }
}

const Film = { uniforms: { tDiffuse: { value: null }, time: { value: 0 }, vig: { value: 0.55 }, grain: { value: 0.035 }, sat: { value: 0.95 }, con: { value: 1.08 }, tint: { value: new THREE.Color(1, 1, 1) } },
  vertexShader: 'varying vec2 u; void main(){u=uv; gl_Position=vec4(position.xy,0.,1.);}',
  fragmentShader: `varying vec2 u; uniform sampler2D tDiffuse; uniform float time,vig,grain,sat,con; uniform vec3 tint;
  float h(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031+time*.37); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z);}
  void main(){ vec3 c=texture2D(tDiffuse,u).rgb*tint; float l=dot(c,vec3(.3,.59,.11)); c=mix(vec3(l),c,sat); c=(c-.45)*con+.45;
  vec2 d=(u-.5)*vec2(1.,1.15); c*=1.-vig*smoothstep(.28,.82,length(d)); c+=(h(gl_FragCoord.xy)-.5)*grain; gl_FragColor=vec4(c,1.);} ` };

export function makeRenderer(w, h) {
  const r = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
  r.setPixelRatio(1); r.setSize(w, h); r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap; r.toneMapping = THREE.AgXToneMapping; document.body.appendChild(r.domElement);
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(35, w / h, 0.05, 400);
  const rt = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, samples: 4 });
  const comp = new EffectComposer(r, rt); comp.addPass(new RenderPass(scene, camera));
  const ao = new GTAOPass(scene, camera, w, h); ao.updateGtaoMaterial({ radius: 0.35, distanceExponent: 1.4, thickness: 1, scale: 1.25, samples: 12 }); ao.blendIntensity = 0.9; comp.addPass(ao);
  const bloom = new UnrealBloomPass(new THREE.Vector2(w / 2, h / 2), 0.12, 0.5, 0.95); comp.addPass(bloom);
  comp.addPass(new OutputPass()); const film = new ShaderPass(Film); comp.addPass(film);
  return { r, scene, camera, comp, film, ao, bloom };
}
