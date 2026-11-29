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

type Boneco = {raiz: THREE.Object3D; cab: THREE.Object3D; L: THREE.Object3D; R: THREE.Object3D; tronco: THREE.Object3D; visor: THREE.MeshStandardMaterial};
function clonarBoneco(base: THREE.Group, n: number): Boneco {
  const raiz = base.clone(true);
  let visor: THREE.MeshStandardMaterial | null = null;
  raiz.traverse((c: any) => {
    if (!c.isMesh) return;
    c.castShadow = true; c.receiveShadow = true; c.frustumCulled = false;
    if (c.material?.name === 'visor') c.visible = false;  // o visor do GLB ficou dentro do capuz fechado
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
  const b = {raiz, cab: o('cabeca'), L: o('braco_L'), R: o('braco_R'), tronco: o('tronco'), visor: visor!};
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
    gl.toneMapping = THREE.ACESFilmicToneMapping; gl.toneMappingExposure = 1.35;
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
  semRotuloDe?: number | null;       // esconde o número de um jogador (câmera por cima do ombro dele)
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
