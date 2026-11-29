// "Quem é o Humano?": a mesa redonda em 3D (humano/blender/mesa.py -> humano/3d/sala.glb e boneco.glb).
// 10 bonecos anônimos de capuz, cada um com o visor numa cor; quem fala acende e mexe os braços, os outros viram a
// cabeça para ele. Votos: raio do votante até o votado. Número J1..J10 flutuando sobre cada um (sprite).
// Tudo vem de t (determinístico). Uma cena só para o vídeo inteiro (Mesa3D guarda as props, MesaPersistente desenha).
import React, {useEffect, useMemo, useState} from 'react';
import {AbsoluteFill, continueRender, delayRender, staticFile, useCurrentFrame} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';

export type Cam = {pos: [number, number, number]; alvo: [number, number, number]; fov?: number};
export const N = 10;
const R_LUG = 2.55, H_MESA = 0.78;
// lugar n (1..10): ângulo do Blender 90° - (n-1)*36°; Blender (x, y, z) -> three (x, z, -y)
const ang = (n: number) => ((90 - (n - 1) * 36) * Math.PI) / 180;
export const posLugar = (n: number, r = R_LUG, y = 0) => new THREE.Vector3(r * Math.cos(ang(n)), y, -r * Math.sin(ang(n)));
export const cabeca = (n: number) => posLugar(n, R_LUG - 0.05, 1.42);
export const CENTRO = new THREE.Vector3(0, H_MESA, 0);
// cores dos visores (fixas por lugar: o espectador decora "o laranja é o J3")
export const CORES = ['#38bdf8', '#f472b6', '#fb923c', '#a3e635', '#c084fc', '#facc15', '#2dd4bf', '#f87171', '#818cf8', '#e5e7eb'];
export const corDe = (n: number) => CORES[(n - 1) % CORES.length];

// ---------------------------------------------------------------- skins: cada IA com cor + acessório da personalidade
export type Skin = {corpo: string; capuz: string; visor: string; acc: string};
export const SKINS: Record<string, Skin> = {
  Haiku: {corpo: '#f3e3cf', capuz: '#e79bb2', visor: '#f9a8d4', acc: 'flor'},          // poeta pequeno: flor de cerejeira
  Sonnet: {corpo: '#d97757', capuz: '#a8492a', visor: '#fdba74', acc: 'boina'},         // laranja Claude, artista de boina
  Opus: {corpo: '#3b2a5a', capuz: '#21162f', visor: '#c4b5fd', acc: 'detetive'},       // detetive: chapéu e monóculo
  DeepSeek: {corpo: '#2f5bd3', capuz: '#1e3a8a', visor: '#7dd3fc', acc: 'fone'},       // baleia azul de fone
  Inkling: {corpo: '#0f766e', capuz: '#0b3b37', visor: '#5eead4', acc: 'tinta'},       // gota de tinta
  Qwen: {corpo: '#7c3aed', capuz: '#4c1d95', visor: '#e9d5ff', acc: 'coroa'},          // coroa
  GLM: {corpo: '#16a34a', capuz: '#14532d', visor: '#bbf7d0', acc: 'oculos'},          // óculos redondos
  HY4: {corpo: '#dc2626', capuz: '#7f1d1d', visor: '#fecaca', acc: 'bone'},            // boné pra trás
  MiniMax: {corpo: '#db2777', capuz: '#831843', visor: '#fbcfe8', acc: 'helice'},      // caos: chapéu de hélice
  Felipe: {corpo: '#1f2937', capuz: '#0b0f17', visor: '#ef4444', acc: 'headset'},      // o humano: moletom preto e headset
};
const SKIN_NEUTRA: Skin = {corpo: '#64748b', capuz: '#334155', visor: '#e2e8f0', acc: ''};

const M = (cor: string, o: any = {}) => new THREE.MeshStandardMaterial({color: cor, roughness: 0.55, ...o});
function acessorios(): Record<string, THREE.Group> {
  // posições relativas ao nó 'cabeca' (pivô no pescoço): centro da cabeça (0, 0.19, 0.035), raio ~0.22, frente = -Z
  const r: Record<string, THREE.Group> = {};
  const g = (nome: string) => (r[nome] = new THREE.Group());
  const add = (gr: THREE.Group, geo: THREE.BufferGeometry, mat: THREE.Material, p: [number, number, number], rot: [number, number, number] = [0, 0, 0], sc: [number, number, number] = [1, 1, 1]) => {
    const m = new THREE.Mesh(geo, mat); m.position.set(...p); m.rotation.set(...rot); m.scale.set(...sc); m.castShadow = true; gr.add(m); return m;
  };
  // flor (Haiku)
  { const f = g('flor'); const pet = M('#fbcfe8'); for (let i = 0; i < 5; i++) { const a = (i / 5) * Math.PI * 2; add(f, new THREE.SphereGeometry(0.035, 12, 8), pet, [0.17 + Math.cos(a) * 0.04, 0.36 + Math.sin(a) * 0.04, 0.0], [0, 0, 0], [1, 1, 0.5]); } add(f, new THREE.SphereGeometry(0.025, 10, 8), M('#facc15'), [0.17, 0.36, 0.01]); }
  // boina (Sonnet)
  { const b = g('boina'); add(b, new THREE.CylinderGeometry(0.2, 0.22, 0.06, 32), M('#1f2937'), [0.03, 0.41, 0.06], [0.1, 0, -0.25]); add(b, new THREE.SphereGeometry(0.025, 8, 6), M('#1f2937'), [0.05, 0.45, 0.06]); }
  // detetive (Opus): fedora + monóculo
  { const d = g('detetive'); const cp = M('#5b4636'); add(d, new THREE.CylinderGeometry(0.33, 0.33, 0.02, 40), cp, [0, 0.37, 0.035]); add(d, new THREE.CylinderGeometry(0.17, 0.2, 0.17, 32), cp, [0, 0.46, 0.035]); add(d, new THREE.CylinderGeometry(0.205, 0.205, 0.04, 32), M('#111'), [0, 0.4, 0.035]);
    add(d, new THREE.TorusGeometry(0.045, 0.009, 8, 24), M('#facc15', {metalness: 0.8, roughness: 0.3}), [0.075, 0.19, -0.225]); }
  // fone (DeepSeek)
  { const f = g('fone'); const pr = M('#111827'); add(f, new THREE.TorusGeometry(0.235, 0.022, 10, 32, Math.PI), pr, [0, 0.19, 0.035], [0, Math.PI / 2, 0]); for (const sx of [-1, 1]) add(f, new THREE.CylinderGeometry(0.07, 0.07, 0.06, 20), M('#38bdf8'), [sx * 0.235, 0.17, 0.035], [0, 0, Math.PI / 2]); }
  // tinta (Inkling)
  { const t = g('tinta'); const pr = M('#020617', {roughness: 0.1}); add(t, new THREE.SphereGeometry(0.075, 16, 12), pr, [0, 0.46, 0.035]); add(t, new THREE.ConeGeometry(0.06, 0.13, 16), pr, [0, 0.55, 0.035]); }
  // coroa (Qwen)
  { const c = g('coroa'); const ou = M('#facc15', {metalness: 0.9, roughness: 0.25}); add(c, new THREE.CylinderGeometry(0.15, 0.15, 0.07, 24, 1, true), ou, [0, 0.42, 0.035]); for (let i = 0; i < 6; i++) { const a = (i / 6) * Math.PI * 2; add(c, new THREE.ConeGeometry(0.03, 0.08, 8), ou, [Math.cos(a) * 0.15, 0.49, 0.035 + Math.sin(a) * 0.15]); } }
  // óculos (GLM)
  { const o = g('oculos'); const ar = M('#0f172a'); for (const sx of [-1, 1]) add(o, new THREE.TorusGeometry(0.055, 0.011, 8, 24), ar, [sx * 0.075, 0.19, -0.25]); add(o, new THREE.BoxGeometry(0.05, 0.012, 0.012), ar, [0, 0.2, -0.25]); }
  // boné pra trás (HY4)
  { const b = g('bone'); const cp = M('#f8fafc'); add(b, new THREE.SphereGeometry(0.225, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2), cp, [0, 0.3, 0.035], [0, 0, 0], [1, 0.75, 1]); add(b, new THREE.BoxGeometry(0.22, 0.015, 0.16), cp, [0, 0.31, 0.3]); }
  // hélice (MiniMax): girada por quadro em pose()
  { const h = g('helice'); add(h, new THREE.SphereGeometry(0.2, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2), M('#22d3ee'), [0, 0.32, 0.035], [0, 0, 0], [1, 0.6, 1]); add(h, new THREE.CylinderGeometry(0.012, 0.012, 0.08, 8), M('#e5e7eb'), [0, 0.47, 0.035]);
    const pa = new THREE.Group(); pa.name = 'pas'; pa.position.set(0, 0.51, 0.035); h.add(pa); for (const [i, cor] of [[0, '#ef4444'], [1, '#facc15'], [2, '#3b82f6']] as [number, string][]) { const m = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.008, 0.05), M(cor)); m.position.x = 0.11; const piv = new THREE.Group(); piv.rotation.y = (i / 3) * Math.PI * 2; piv.add(m); pa.add(piv); } }
  // headset com microfone (Felipe)
  { const f = g('headset'); const pr = M('#111827'); add(f, new THREE.TorusGeometry(0.235, 0.025, 10, 32, Math.PI), pr, [0, 0.19, 0.035], [0, Math.PI / 2, 0]); for (const sx of [-1, 1]) add(f, new THREE.CylinderGeometry(0.075, 0.075, 0.07, 20), M('#ef4444', {emissive: '#ef4444', emissiveIntensity: 0.6}), [sx * 0.235, 0.17, 0.035], [0, 0, Math.PI / 2]);
    add(f, new THREE.CylinderGeometry(0.01, 0.01, 0.2, 8), pr, [-0.2, 0.09, -0.12], [Math.PI / 2.4, 0, 0.5]); add(f, new THREE.SphereGeometry(0.025, 10, 8), pr, [-0.12, 0.06, -0.21]); }
  for (const x of Object.values(r)) x.visible = false;
  return r;
}

const cache: Record<string, Promise<THREE.Group>> = {};
const carregar = (arq: string) => (cache[arq] ??= new GLTFLoader().loadAsync(staticFile(`humano/3d/${arq}`)).then((g) => g.scene));

function prepararSala(g: THREE.Group) {
  if (g.userData.pronto) return g;
  g.userData.pronto = true;
  g.traverse((c: any) => {
    if (!c.isMesh) return;
    c.receiveShadow = true; c.castShadow = !/parede|piso|faixa|lustre/.test(c.name); c.frustumCulled = false;
    if (/placa_txt/.test(c.name)) c.visible = false;  // número vira sprite (o texto 3D ficava ilegível)
    if (/parede/.test(c.name) && c.material) { c.material = c.material.clone(); c.material.side = THREE.DoubleSide; }
    if (/^luz_\d+/.test(c.name) && c.material) c.material = c.material.clone();
    if (/feltro/.test(c.name) && c.material) { c.material = c.material.clone(); c.material.polygonOffset = true; c.material.polygonOffsetFactor = -2; c.position.y += 0.004; c.receiveShadow = false; }
  });
  return g;
}

type Boneco = {raiz: THREE.Object3D; cab: THREE.Object3D; L: THREE.Object3D; R: THREE.Object3D; tronco: THREE.Object3D; visor: THREE.MeshStandardMaterial; roupa: THREE.MeshStandardMaterial; capuz: THREE.MeshStandardMaterial; acc: Record<string, THREE.Group>; skin?: string};
function clonarBoneco(base: THREE.Group, n: number): Boneco {
  const raiz = base.clone(true);
  let visor: THREE.MeshStandardMaterial | null = null;
  const roupa = M('#64748b', {roughness: 0.8}), capuz = M('#334155', {roughness: 0.9});
  raiz.traverse((c: any) => {
    if (!c.isMesh) return;
    c.castShadow = true; c.receiveShadow = true; c.frustumCulled = false;
    if (c.material?.name === 'visor') c.visible = false;  // o visor do GLB ficou dentro do capuz fechado
    if (c.material?.name === 'roupa') c.material = roupa;
    if (c.material?.name === 'capuz') c.material = capuz;
  });
  // visor novo: faixa curva brilhante na frente do capuz (frente do boneco = -Z), presa na cabeça
  visor = new THREE.MeshStandardMaterial({color: new THREE.Color(corDe(n)).multiplyScalar(0.3), emissive: corDe(n), emissiveIntensity: 1, roughness: 0.3, side: THREE.DoubleSide});
  const cabN = raiz.getObjectByName('cabeca')!;
  const faixa = new THREE.Mesh(new THREE.CylinderGeometry(0.236, 0.236, 0.07, 32, 1, true, Math.PI - 0.95, 1.9), visor);
  faixa.position.set(0, 0.19, 0.035); faixa.scale.set(1, 1, 1.07); cabN.add(faixa);
  // dois "olhos" mais claros dentro da faixa
  const olhoMat = new THREE.MeshBasicMaterial({color: '#ffffff', toneMapped: false});
  for (const sx of [-1, 1]) {
    const o = new THREE.Mesh(new THREE.SphereGeometry(0.022, 12, 8), olhoMat);
    o.scale.set(1.4, 0.7, 0.4); o.position.set(sx * 0.075, 0.19, 0.035 - 0.247); cabN.add(o);
  }
  visor!.color.set(corDe(n)); visor!.emissive.set(corDe(n));
  const o = (nome: string) => raiz.getObjectByName(nome)!;
  const acc = acessorios();
  for (const x of Object.values(acc)) cabN.add(x);
  const b: Boneco = {raiz, cab: o('cabeca'), L: o('braco_L'), R: o('braco_R'), tronco: o('tronco'), visor: visor!, roupa, capuz, acc};
  for (const x of [b.cab, b.L, b.R, b.tronco]) x.userData.rest = x.quaternion.clone();
  return b;
}

// número J1..J10 sobre a cabeça
const rotulos: Record<string, THREE.SpriteMaterial> = {};
function rotulo(n: number, humano: boolean) {
  const k = `${n}:${humano}`;
  if (rotulos[k]) return rotulos[k];
  const cv = document.createElement('canvas'); cv.width = 256; cv.height = 128;
  const x = cv.getContext('2d')!;
  x.fillStyle = humano ? '#ef4444' : 'rgba(10,14,28,0.85)';
  x.beginPath(); x.roundRect(8, 14, 240, 100, 30); x.fill();
  x.lineWidth = 8; x.strokeStyle = humano ? '#fff' : corDe(n); x.stroke();
  x.fillStyle = '#fff'; x.font = '900 72px Arial'; x.textAlign = 'center'; x.textBaseline = 'middle';
  x.fillText(`J${n}`, 128, 68);
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace;
  return (rotulos[k] = new THREE.SpriteMaterial({map: t, depthTest: false, transparent: true}));
}

const sen = Math.sin;
const _q = new THREE.Quaternion(), _e = new THREE.Euler();
function vestir(b: Boneco, n: number, nome: string | undefined, t: number) {
  const sk = (nome && SKINS[nome]) || null;
  const k = sk ? nome! : '';
  if (b.skin !== k) {
    b.skin = k;
    const s = sk ?? {...SKIN_NEUTRA, visor: corDe(n)};
    b.roupa.color.set(s.corpo); b.capuz.color.set(s.capuz);
    b.visor.color.set(new THREE.Color(s.visor).multiplyScalar(0.3)); b.visor.emissive.set(s.visor);
    for (const [nm, g] of Object.entries(b.acc)) g.visible = nm === s.acc;
  }
  const pas = b.acc.helice?.getObjectByName('pas');
  if (pas) pas.rotation.y = t * 0.35;
}
function pose(b: Boneco, n: number, t: number, falando: number | null, olhar: number | null, gesto: string, vota: number | null) {
  const fase = n * 1.7;
  // corpo: respiração
  b.tronco.quaternion.copy(b.tronco.userData.rest).multiply(_q.setFromEuler(_e.set(sen(t / 40 + fase) * 0.02, 0, sen(t / 53 + fase) * 0.015)));
  // cabeça: olha para o alvo (quem fala, ou o votado), calculado no plano do boneco
  let yaw = sen(t / 70 + fase) * 0.12, pitch = sen(t / 45 + fase) * 0.03, roll = 0;
  const alvo = vota ?? olhar;
  if (alvo && alvo !== n) {
    // direção do alvo no espaço do boneco (frente = -Z): yaw tal que R_y(yaw)·(0,0,-1) aponte para ele
    const para = posLugar(alvo).sub(posLugar(n)).applyAxisAngle(new THREE.Vector3(0, 1, 0), -(ang(n) + Math.PI / 2));
    yaw = THREE.MathUtils.clamp(Math.atan2(-para.x, -para.z), -1.1, 1.1) + sen(t / 60 + fase) * 0.04;
  }
  let aL = 0, aR = 0;  // giro dos braços (para a frente/cima)
  if (falando === n) {
    pitch += sen(t / 3.4) * 0.07; yaw += sen(t / 13) * 0.15;
    aL = 0.35 + sen(t / 5 + 1) * 0.3; aR = 0.45 + sen(t / 4.3) * 0.35;
  }
  if (gesto === 'pensar') { roll = 0.18; pitch = -0.12; aR = 1.25; yaw += 0.2; }
  if (gesto === 'susto') { pitch = -0.25; aL = 1.4; aR = 1.4; }
  if (gesto === 'comemorar') { pitch = -0.3; aL = 2.6 + sen(t / 3) * 0.2; aR = 2.6 + sen(t / 3 + 1) * 0.2; }
  if (gesto === 'derrota') { pitch = 0.45; aL = -0.1; aR = -0.1; }
  if (gesto === 'apontar' && vota) aR = 1.5;
  b.cab.quaternion.copy(b.cab.userData.rest).multiply(_q.setFromEuler(_e.set(-pitch, yaw, roll, 'YXZ')));
  b.L.quaternion.copy(b.L.userData.rest).multiply(_q.setFromEuler(_e.set(aL, 0, 0)));
  b.R.quaternion.copy(b.R.userData.rest).multiply(_q.setFromEuler(_e.set(aR, gesto === 'apontar' && vota ? yaw * 0.7 : 0, 0)));
  // visor: brilha mais quando fala
  b.visor.emissiveIntensity = falando === n ? 1.8 + sen(t / 2.2) * 0.8 : 0.7;
}

const Camera: React.FC<{c: Cam}> = ({c}) => {
  const {camera} = useThree();
  camera.position.set(...c.pos);
  camera.lookAt(...c.alvo);
  const pc = camera as THREE.PerspectiveCamera;
  if (pc.fov !== (c.fov ?? 45)) { pc.fov = c.fov ?? 45; pc.updateProjectionMatrix(); }
  return null;
};

const Ambiente: React.FC<{t: number; falando: number | null; tensao: number}> = ({t, falando, tensao}) => {
  const {gl, scene} = useThree();
  useMemo(() => {
    const pm = new THREE.PMREMGenerator(gl);
    scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture;
    scene.environmentIntensity = 0.8;
    scene.background = new THREE.Color('#05070d');
    scene.fog = new THREE.Fog('#05070d', 7, 16);
    gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = 1.12;
  }, [gl, scene]);
  const foco = falando ? cabeca(falando) : CENTRO;
  return (
    <>
      <ambientLight intensity={0.5 - tensao * 0.25} color="#b8c6ff" />
      <hemisphereLight args={['#9fb8ff', '#1a1020', 0.6 - tensao * 0.3]} />
      <spotLight position={[0, 5.2, 0]} angle={0.85} penumbra={0.6} intensity={420 - tensao * 180} decay={2} distance={16} castShadow shadow-mapSize={[2048, 2048]} shadow-bias={-0.0004} shadow-normalBias={0.03} color="#e6edff" />
      {falando ? <spotLight position={[foco.x * 0.2, 4.4, foco.z * 0.2]} target-position={[foco.x, foco.y - 0.3, foco.z]} angle={0.3} penumbra={0.5} intensity={260} decay={2} distance={10} color={corDe(falando)} /> : null}
      <pointLight position={[0, 1.6, 0]} intensity={30 + sen(t / 25) * 6} decay={2} distance={6} color="#7dd3fc" />
      {tensao > 0 ? <pointLight position={[0, 3, 0]} intensity={tensao * 18} distance={12} color="#ef4444" /> : null}
    </>
  );
};

const Raios: React.FC<{votos: Record<number, number>; k: number}> = ({votos, k}) => {
  const linhas = useMemo(() => Object.entries(votos).map(([a, b]) => ({a: +a, b: +b})), [votos]);
  return (
    <group>
      {linhas.map(({a, b}, i) => {
        const kk = THREE.MathUtils.clamp(k * linhas.length - i * 0.6, 0, 1);
        if (kk <= 0) return null;
        const de = cabeca(a).add(new THREE.Vector3(0, -0.15, 0)), para = cabeca(b).add(new THREE.Vector3(0, -0.15, 0));
        const meio = de.clone().lerp(para, 0.5).add(new THREE.Vector3(0, 0.6, 0));
        const curva = new THREE.QuadraticBezierCurve3(de, meio, para);
        const pts = curva.getPoints(40).slice(0, Math.max(2, Math.round(40 * kk) + 1));
        const geo = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 40, 0.018, 6, false);
        return (
          <mesh key={i} geometry={geo}>
            <meshBasicMaterial color={corDe(a)} toneMapped={false} />
          </mesh>
        );
      })}
    </group>
  );
};

const Pronto: React.FC<{ok: boolean; h: number}> = ({ok, h}) => {
  const {advance, gl, scene, camera} = useThree();
  useEffect(() => {
    if (!ok) return;
    gl.compile(scene, camera);
    advance(performance.now());
    requestAnimationFrame(() => { advance(performance.now()); requestAnimationFrame(() => { advance(performance.now()); continueRender(h); }); });
  }, [ok, h, advance, gl, scene, camera]);
  return null;
};

export type Mesa3DProps = {
  camera: Cam; t: number; width: number; height: number;
  falando?: number | null;            // quem está falando (acende, mexe)
  olhar?: number | null;              // para onde todos olham (padrão: quem fala)
  gestos?: Record<number, string>;    // pensar | susto | comemorar | derrota | apontar
  votos?: Record<number, number>;     // votante -> votado (raios + cabeças viradas)
  kVotos?: number;                    // 0..1 progresso dos raios
  humano?: number | null;             // revelado: rótulo vermelho
  apagados?: number[];                // lugares vazios (P1: eliminados)
  tensao?: number;                    // 0..1 luz vermelha
  semRotulos?: boolean;
  semRotuloDe?: number | null;
  elenco?: Record<number, string>;    // cadeira -> IA (skin); 'Felipe' = o humano       // esconde o número de um jogador (câmera por cima do ombro dele)
};

const Mesa3DReal: React.FC<Mesa3DProps> = (pr) => {
  const [g, setG] = useState<{sala: THREE.Group; b: Boneco[]} | null>(null);
  const [h] = useState(() => delayRender('mesa 3D humano', {timeoutInMilliseconds: 120000}));
  useEffect(() => {
    Promise.all([carregar('sala.glb'), carregar('boneco.glb')]).then(([sala, bon]) => {
      const bs = Array.from({length: N}, (_, i) => {
        const n = i + 1, b = clonarBoneco(bon, n);
        const p = posLugar(n); b.raiz.position.set(p.x, 0.54, p.z);
        b.raiz.rotation.set(0, ang(n) + Math.PI / 2, 0);
        return b;
      });
      setG({sala: prepararSala(sala), b: bs});
    });
  }, [h]);
  const falando = pr.falando ?? null;
  const olhar = pr.olhar ?? falando;
  if (g) {
    g.b.forEach((b, i) => {
      const n = i + 1;
      b.raiz.visible = !(pr.apagados ?? []).includes(n);
      vestir(b, n, pr.elenco?.[n], pr.t);
      pose(b, n, pr.t, falando, olhar, pr.gestos?.[n] ?? '', pr.votos && (pr.kVotos ?? 0) > 0 ? pr.votos[n] ?? null : null);
    });
    g.sala.traverse((c: any) => {
      const m = /^luz_(\d+)/.exec(c.name);
      if (m && c.material) {
        const n = +m[1];
        const cor = pr.humano === n ? '#ef4444' : falando === n ? corDe(n) : '#1e3a5f';
        c.material.color.set(cor); c.material.emissive.set(cor);
        c.material.emissiveIntensity = falando === n || pr.humano === n ? 4 : 0.6;
      }
    });
  }
  return (
    <ThreeCanvas width={pr.width} height={pr.height} shadows camera={{fov: 45, near: 0.05, far: 40}} gl={{antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance'}}>
      <Ambiente t={pr.t} falando={falando} tensao={pr.tensao ?? 0} />
      <Camera c={pr.camera} />
      <Pronto ok={!!g} h={h} />
      {g ? (
        <>
          <primitive object={g.sala} />
          {g.b.map((b, i) => <primitive key={i} object={b.raiz} />)}
          {pr.semRotulos ? null : g.b.map((_, i) => {
            const n = i + 1;
            if ((pr.apagados ?? []).includes(n) || pr.semRotuloDe === n) return null;
            const p = cabeca(n).add(new THREE.Vector3(0, 0.42, 0));
            const s = falando === n ? 0.5 : 0.36;
            return <sprite key={'r' + n} position={[p.x, p.y, p.z]} scale={[s, s / 2, 1]} material={rotulo(n, pr.humano === n)} renderOrder={10} />;
          })}
          {pr.votos && (pr.kVotos ?? 0) > 0 ? <Raios votos={pr.votos} k={pr.kVotos ?? 0} /> : null}
        </>
      ) : null}
    </ThreeCanvas>
  );
};

// ---------------------------------------------------------------- câmeras prontas
const tr = (v: THREE.Vector3): [number, number, number] => [v.x, v.y, v.z];
export function camPadrao(nome: string, t = 0): Cam {
  const orbita = (graus: number, r: number, y: number, fov = 45): Cam => {
    const a = (graus * Math.PI) / 180;
    return {pos: [Math.cos(a) * r, y, -Math.sin(a) * r], alvo: [0, H_MESA + 0.3, 0], fov};
  };
  switch (nome) {
    case 'geral': return orbita(-90 + sen(t / 300) * 25, 6.4, 3.6, 46);
    case 'orbita': return orbita(-90 + t * 0.12, 6.0, 3.1, 48);
    case 'cima': return {pos: [0.01, 8.2, 0.6], alvo: [0, 0, 0], fov: 50};
    case 'baixo': return orbita(-90 + sen(t / 200) * 30, 4.6, 1.0, 55);
  }
  const [tipo, ns] = nome.split(':');
  const n = +ns || 1;
  const cab = cabeca(n);
  const dentro = CENTRO.clone().setY(cab.y).sub(cab).normalize();   // do boneco para o centro
  const lado = new THREE.Vector3(-dentro.z, 0, dentro.x);
  const d = sen(t / 90) * 0.06;
  if (tipo === 'close') {  // de frente, do outro lado da mesa (rosto + placa)
    const pos = cab.clone().add(dentro.clone().multiplyScalar(1.5)).add(lado.clone().multiplyScalar(0.25 + d)).add(new THREE.Vector3(0, 0.05, 0));
    return {pos: tr(pos), alvo: tr(cab.clone().add(new THREE.Vector3(0, -0.12, 0))), fov: 34};
  }
  if (tipo === 'meio') {
    const pos = cab.clone().add(dentro.clone().multiplyScalar(2.6)).add(lado.clone().multiplyScalar(0.6 + d)).add(new THREE.Vector3(0, 0.5, 0));
    return {pos: tr(pos), alvo: tr(cab.clone().add(new THREE.Vector3(0, -0.35, 0))), fov: 44};
  }
  if (tipo === 'ombro') {  // atrás do boneco, olhando a mesa (visão "do Felipe")
    const pos = cab.clone().sub(dentro.clone().multiplyScalar(0.9)).add(new THREE.Vector3(0, 0.55, 0)).add(lado.clone().multiplyScalar(0.35 + d));
    return {pos: tr(pos), alvo: tr(CENTRO.clone().add(dentro.clone().multiplyScalar(0.8)).add(new THREE.Vector3(0, 0.2, 0))), fov: 55};
  }
  return orbita(-90, 6.4, 3.6);
}
export const misturarCam = (a: Cam, b: Cam, k: number): Cam => {
  const e = k * k * (3 - 2 * k);
  const L = (x: number[], y: number[]) => x.map((v, i) => v + (y[i] - v) * e) as [number, number, number];
  return {pos: L(a.pos, b.pos), alvo: L(a.alvo, b.alvo), fov: (a.fov ?? 45) + ((b.fov ?? 45) - (a.fov ?? 45)) * e};
};

const SLOT: {p: (Mesa3DProps & {estilo?: React.CSSProperties}) | null} = {p: null};
export const Mesa3D: React.FC<Mesa3DProps & {estilo?: React.CSSProperties}> = (pr) => { SLOT.p = pr; return null; };
export const MesaPersistente: React.FC = () => {
  useCurrentFrame();
  const p = SLOT.p;
  if (!p) return null;
  const {estilo, ...resto} = p;
  return <AbsoluteFill style={estilo}><Mesa3DReal {...resto} /></AbsoluteFill>;
};
