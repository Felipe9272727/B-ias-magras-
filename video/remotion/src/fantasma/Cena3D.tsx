// Cenario 3D persistente do video "8 IAs Procurando o Humano (Sem Nenhum Humano)" em Three.js (@remotion/three).
// Pilares e anel superior em r=13.5, y=8.8 (sempre fora do trajeto da camera), sub-planos de reacao (>240f),
// alvo dinamico #N extraido da fala, fix duelo3d oposto (#6 vs #2), raio de ejecao em voto3d e pulso na revelacao3d.
import React, {useMemo} from 'react';
import {useThree} from '@react-three/fiber';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {Robo3D, type HumorRobo3D} from './Robos3D';
import {
  cadeiraPosicao,
  type CenaFantasma,
  type ElencoIA,
  extrairAlvoCadeira,
  getIA,
  getIAPorCadeira,
  type OverFantasma,
  type VisualFantasma,
} from './tipos';

type PoseCam = {pos: THREE.Vector3; alvo: THREE.Vector3; fov: number; roll: number};
type SegCam = {
  at: number;
  end: number;
  falanteId: string | null;
  ehPensa: boolean;
  texto: string;
  cutawayAlvoCad: number | null;
  estilo: number;
};

const smooth01 = (x: number): number => {
  const t = Math.max(0, Math.min(1, x));
  return t * t * (3 - 2 * t);
};

// Evita colisoes da camera com corpos/pódios das 8 cadeiras (r=5.2) abaixo de y=3.45m
function desviarRobos(pos: THREE.Vector3, raioMin = 1.95): THREE.Vector3 {
  if (pos.y >= 3.45) return pos;
  const out = pos.clone();
  for (let cad = 1; cad <= 8; cad++) {
    const p = cadeiraPosicao(cad, 5.2);
    const dx = out.x - p.x;
    const dz = out.z - p.z;
    const dist = Math.hypot(dx, dz);
    if (dist < raioMin) {
      if (out.y > 2.3) {
        out.y = Math.max(out.y, 3.65);
      } else {
        const push = raioMin / Math.max(0.15, dist);
        out.x = p.x + dx * push;
        out.z = p.z + dz * push;
      }
    }
  }
  return out;
}

// Interpolacao suave com arco orbital e elevacao parabolica em Y ao cruzar a zona das cadeiras
function blendPose(a: PoseCam, b: PoseCam, w: number): PoseCam {
  const s = smooth01(w);
  const pos = a.pos.clone().lerp(b.pos, s);
  const rA = Math.hypot(a.pos.x, a.pos.z);
  const rB = Math.hypot(b.pos.x, b.pos.z);
  const rLerp = Math.hypot(pos.x, pos.z);
  const rAlvo = rA * (1 - s) + rB * s;
  if (rLerp > 0.4 && rAlvo > 1.2 && rLerp < rAlvo * 0.72) {
    const push = (rAlvo * 0.88) / rLerp;
    pos.x *= push;
    pos.z *= push;
  }
  if (Math.min(rA, rB) < 6.4 && Math.max(rA, rB) > 4.0) {
    pos.y += Math.sin(s * Math.PI) * 2.4;
  }
  return {
    pos: desviarRobos(pos),
    alvo: a.alvo.clone().lerp(b.alvo, s),
    fov: a.fov + (b.fov - a.fov) * s,
    roll: a.roll + (b.roll - a.roll) * s,
  };
}

const Camera3D: React.FC<{pose: PoseCam}> = ({pose}) => {
  const camera = useThree((st) => st.camera) as THREE.PerspectiveCamera;
  if (Math.abs(camera.fov - pose.fov) > 0.05) {
    camera.fov = pose.fov;
    camera.updateProjectionMatrix();
  }
  camera.position.copy(pose.pos);
  camera.lookAt(pose.alvo);
  if (Math.abs(pose.roll) > 0.0005) {
    camera.rotateZ(pose.roll);
  }
  camera.updateMatrixWorld();
  return null;
};

// Arco 3D luminoso + 2 pacotes cometa deslizando de `de` -> `para` nas DMs secretas
const ArcoDM3D: React.FC<{de: number; para: number; destaque: boolean; fGlobal: number}> = ({
  de,
  para,
  destaque,
  fGlobal,
}) => {
  const {geom, curve} = useMemo(() => {
    const pA = cadeiraPosicao(de, 4.7);
    const pB = cadeiraPosicao(para, 4.7);
    const a = new THREE.Vector3(pA.x, 2.35, pA.z);
    const b = new THREE.Vector3(pB.x, 2.35, pB.z);
    const mid = a.clone().add(b).multiplyScalar(0.5);
    mid.y = destaque ? 4.35 : 3.55;
    const c = new THREE.QuadraticBezierCurve3(a, mid, b);
    return {geom: new THREE.TubeGeometry(c, 26, destaque ? 0.08 : 0.036, 8, false), curve: c};
  }, [de, para, destaque]);

  const pulso = 0.8 + 0.55 * Math.abs(Math.sin(fGlobal * 0.22));
  const cor = destaque ? '#fb7185' : '#38bdf8';
  return (
    <group>
      <mesh geometry={geom}>
        <meshStandardMaterial
          color={cor}
          emissive={destaque ? '#ef4444' : '#0ea5e9'}
          emissiveIntensity={destaque ? 2.1 * pulso : 0.95}
          transparent
          opacity={destaque ? 0.95 : 0.58}
        />
      </mesh>
      {[0, 0.5].map((off, idx) => {
        const t = ((fGlobal * (destaque ? 0.028 : 0.018)) + off + de * 0.13) % 1;
        const pt = curve.getPoint(t);
        return (
          <mesh key={idx} position={[pt.x, pt.y, pt.z]}>
            <sphereGeometry args={[destaque ? 0.15 : 0.085, 8, 8]} />
            <meshBasicMaterial color={destaque ? '#fef08a' : '#bae6fd'} />
          </mesh>
        );
      })}
    </group>
  );
};

// Barra 3D animada atras do podio (r=6.15m) saindo do piso, sem colidir com o topo dos robos nem HUD
const BarraVoto3D: React.FC<{cadeira: number; votos: number; eliminado: boolean; fLocal: number; fGlobal: number}> = ({
  cadeira,
  votos,
  eliminado,
  fLocal,
  fGlobal,
}) => {
  const p = cadeiraPosicao(cadeira, 6.15);
  const cresc = smooth01(fLocal / 20);
  const altAlvo = Math.min(3.25, 1.15 + votos * 0.42);
  const alt = Math.max(0.08, altAlvo * cresc);
  const cor = eliminado ? '#ef4444' : '#f59e0b';
  const blink = eliminado ? 1.2 + 0.8 * Math.abs(Math.sin(fGlobal * 0.35)) : 1.0;
  return (
    <group position={[p.x, 0.05 + alt / 2, p.z]}>
      <mesh>
        <boxGeometry args={[0.38, alt, 0.38]} />
        <meshStandardMaterial color={cor} emissive={cor} emissiveIntensity={blink} />
      </mesh>
    </group>
  );
};

// Laser fino de acusacao ligando acusador -> acusado
const LaserAcusacao3D: React.FC<{dePos: [number, number, number]; paraPos: [number, number, number]; cor: string; fGlobal: number}> = ({
  dePos,
  paraPos,
  cor,
  fGlobal,
}) => {
  const {mid, quat, len} = useMemo(() => {
    const a = new THREE.Vector3(dePos[0], 2.05, dePos[2]);
    const b = new THREE.Vector3(paraPos[0], 2.05, paraPos[2]);
    const dir = b.clone().sub(a);
    const l = dir.length();
    const m = a.clone().add(b).multiplyScalar(0.5);
    const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir.normalize());
    return {mid: m, quat: q, len: l};
  }, [dePos, paraPos]);
  if (len < 0.2) return null;
  const op = 0.28 + 0.22 * Math.abs(Math.sin(fGlobal * 0.32));
  return (
    <mesh position={[mid.x, mid.y, mid.z]} quaternion={quat}>
      <cylinderGeometry args={[0.025, 0.025, len, 6]} />
      <meshBasicMaterial color={cor} transparent opacity={op} depthWrite={false} blending={THREE.AdditiveBlending} />
    </mesh>
  );
};

// Gera segmentos de camera com subdivisao de falas > 240f em sub-planos e cutaways de reacao no #N acusado
function segmentosCamera(cena: CenaFantasma, elencoMap: Record<string, ElencoIA>): SegCam[] {
  const visual = cena.visual;
  const focoBase = 'foco' in visual && visual.foco ? visual.foco : null;
  const vivos = new Set<number>('vivos' in visual && Array.isArray(visual.vivos) ? visual.vivos : [1, 2, 3, 4, 5, 6, 7, 8]);
  const falas = (cena.over || []).filter(
    (o): o is Extract<OverFantasma, {tipo: 'fala' | 'pensa' | 'dm'}> =>
      o.tipo === 'fala' || o.tipo === 'pensa' || o.tipo === 'dm',
  );
  if (falas.length === 0) {
    return [{at: 0, end: cena.dur, falanteId: focoBase, ehPensa: false, texto: '', cutawayAlvoCad: null, estilo: 0}];
  }
  const segs: SegCam[] = [];
  if (falas[0].at > 0) {
    segs.push({
      at: 0,
      end: falas[0].at,
      falanteId: focoBase ?? (falas[0].tipo === 'dm' ? falas[0].de : falas[0].ia),
      ehPensa: false,
      texto: '',
      cutawayAlvoCad: null,
      estilo: 99,
    });
  }
  let sCount = 0;
  falas.forEach((ov, i) => {
    const fim = i + 1 < falas.length ? falas[i + 1].at : cena.dur;
    const span = Math.max(1, fim - ov.at);
    const fid = ov.tipo === 'dm' ? ov.de : ov.ia;
    const fCad = getIA(fid, elencoMap).cadeira;
    const fallbackCad = 'acusado' in visual ? visual.acusado ?? null : null;
    const citedCad = extrairAlvoCadeira(ov.texto, fCad, vivos, fallbackCad);

    if (span > 240) {
      const partes = span > 440 ? 3 : 2;
      const step = Math.round(span / partes);
      for (let p = 0; p < partes; p++) {
        const a = ov.at + p * step;
        const b = p === partes - 1 ? fim : ov.at + (p + 1) * step;
        // No sub-plano do meio, faz cutaway para a reacao do citado/acusado se existir!
        const cutCad = p === 1 && citedCad && vivos.has(citedCad) ? citedCad : null;
        segs.push({
          at: a,
          end: Math.max(a + 1, b),
          falanteId: fid,
          ehPensa: ov.tipo === 'pensa',
          texto: ov.texto,
          cutawayAlvoCad: cutCad,
          estilo: sCount++,
        });
      }
    } else {
      segs.push({
        at: ov.at,
        end: fim,
        falanteId: fid,
        ehPensa: ov.tipo === 'pensa',
        texto: ov.texto,
        cutawayAlvoCad: null,
        estilo: sCount++,
      });
    }
  });
  return segs;
}

// Calcula pose de camera 100% deterministica (pilares agora em r=13.5 garantem arena livre ate r=12)
function poseSegmento(
  visual: VisualFantasma,
  seg: SegCam,
  tSeg: number,
  fLocal: number,
  durCena: number,
  fGlobal: number,
  elencoMap: Record<string, ElencoIA>,
): PoseCam {
  const p = poseSegmentoBruta(visual, seg, tSeg, fLocal, durCena, fGlobal, elencoMap);
  return {...p, pos: desviarRobos(p.pos)};
}

function poseSegmentoBruta(
  visual: VisualFantasma,
  seg: SegCam,
  tSeg: number,
  fLocal: number,
  durCena: number,
  fGlobal: number,
  elencoMap: Record<string, ElencoIA>,
): PoseCam {
  const progCena = Math.min(1, Math.max(0, fLocal / Math.max(1, durCena)));
  const ease = smooth01(tSeg);
  const drift = Math.sin(fGlobal * 0.032 + seg.estilo * 1.7) * 0.35;
  const handheldX = Math.sin(fGlobal * 0.071) * 0.045;
  const handheldY = Math.cos(fGlobal * 0.057) * 0.035;

  if (visual.tipo === 'duelo3d') {
    const iaA = getIA(visual.esq, elencoMap);
    const iaB = getIA(visual.dir, elencoMap);
    const pA = cadeiraPosicao(iaA.cadeira, 5.2);
    const pB = cadeiraPosicao(iaB.cadeira, 5.2);
    const midX = (pA.x + pB.x) * 0.5;
    const midZ = (pA.z + pB.z) * 0.5;
    const midVec = new THREE.Vector3(midX, 0, midZ);
    const falante = seg.falanteId ? getIA(seg.falanteId, elencoMap) : iaA;
    const pf = cadeiraPosicao(falante.cadeira, 5.2);

    // Cutaway no citado funciona em QUALQUER configuracao de duelo3d (oposto ou adjacente)
    if (seg.cutawayAlvoCad) {
      const pc = cadeiraPosicao(seg.cutawayAlvoCad, 5.2);
      const normC = new THREE.Vector3(pc.x, 0, pc.z).normalize();
      const perpC = new THREE.Vector3(-normC.z, 0, normC.x);
      const camC = normC.clone().multiplyScalar(-2.75 + ease * 0.5).add(perpC.multiplyScalar(1.15));
      camC.x += handheldX;
      camC.y = 2.62 + handheldY;
      return {pos: camC, alvo: new THREE.Vector3(pc.x * 0.86, 2.04, pc.z * 0.86), fov: 44 - ease * 3, roll: 0.025};
    }

    // Plano aberto elevado de contexto/estabelecimento do duelo
    if (seg.estilo === 99) {
      const ang = fGlobal * 0.014;
      const dir = midVec.length() < 2.2
        ? new THREE.Vector3(Math.sin(ang), 0, Math.cos(ang))
        : midVec.clone().normalize().negate().applyAxisAngle(new THREE.Vector3(0, 1, 0), 0.25);
      const camA = dir.multiplyScalar(8.6);
      camA.y = 4.3 + drift * 0.4;
      return {pos: camA, alvo: new THREE.Vector3(midX * 0.35, 1.85, midZ * 0.35), fov: 50, roll: 0};
    }

    let baseDir: THREE.Vector3;
    let camDist: number;
    let extraY = 0;
    let fovDuelo = 48 - ease * 4;
    let alvoX = midX * 0.7 + pf.x * 0.24;
    let alvoZ = midZ * 0.7 + pf.z * 0.24;

    if (midVec.length() < 2.2) {
      // Cadeiras opostas (#6 vs #2): orbita levemente se um 3o falante (ex: DeepSeek #7) intervir
      const terceiroInterviu = falante.cadeira !== iaA.cadeira && falante.cadeira !== iaB.cadeira;
      const dueloVec = new THREE.Vector3(pB.x - pA.x, 0, pB.z - pA.z).normalize();
      const perpBruto = new THREE.Vector3(-dueloVec.z, 0, dueloVec.x);
      baseDir = perpBruto.applyAxisAngle(new THREE.Vector3(0, 1, 0), 0.36 + (terceiroInterviu ? 0.25 : 0));
      camDist = 8.8 - ease * 0.5;
      extraY = 0.65;
      fovDuelo = 54 - ease * 3;
      alvoX = pf.x * (terceiroInterviu ? 0.16 : 0.08);
      alvoZ = pf.z * (terceiroInterviu ? 0.16 : 0.08);
    } else if (seg.estilo % 2 === 1 && seg.falanteId) {
      // Plano medio focado no falante ativo (evita estatica de camera no mesmo eixo)
      const normF = new THREE.Vector3(pf.x, 0, pf.z).normalize();
      const perpF = new THREE.Vector3(-normF.z, 0, normF.x);
      const lado = (seg.estilo % 4 === 1 ? 1 : -1) * 1.1;
      const camF = normF.clone().multiplyScalar(-2.85 + ease * 0.55).add(perpF.multiplyScalar(lado));
      camF.x += handheldX;
      camF.y = 2.55 + handheldY;
      return {
        pos: camF,
        alvo: new THREE.Vector3(pf.x * 0.86, 2.04, pf.z * 0.86),
        fov: 45 - ease * 4,
        roll: seg.ehPensa ? 0.045 : (falante.id === iaA.id ? -0.022 : 0.022),
      };
    } else {
      // 2-shot no miolo livre interno (r <= 3.05m) para nenhum terceiro robo tampar por tras
      baseDir = midVec.clone().normalize().negate();
      camDist = 2.85 - ease * 0.45;
    }

    const slide = ((seg.estilo % 2 === 0 ? 1 : -1) * (ease - 0.5) * 0.65) + drift * 0.3;
    const cam = baseDir.clone().multiplyScalar(camDist);
    cam.x += (-baseDir.z * slide) + (midVec.length() < 2.2 ? 0 : pf.x * 0.14) + handheldX;
    cam.z += (baseDir.x * slide) + (midVec.length() < 2.2 ? 0 : pf.z * 0.14);
    cam.y = (seg.estilo % 3 === 1 ? 2.25 : 2.95) + extraY + handheldY;

    return {
      pos: cam,
      alvo: new THREE.Vector3(alvoX, 1.95, alvoZ),
      fov: fovDuelo,
      roll: seg.ehPensa ? 0.045 : (falante.id === iaA.id ? -0.022 : 0.022),
    };
  }

  if (visual.tipo === 'dm3d') {
    // r = 9.6 -> 8.2 e y = 6.9 -> 5.9, bem dentro do anel externo de pilares (r=13.5, y=8.8)!
    const ang = 0.25 + progCena * 0.72;
    const zoom = progCena * 1.3;
    const dst = getIAPorCadeira(visual.destaque_de, elencoMap);
    const pd = cadeiraPosicao(dst.cadeira, 5.2);
    const pull = seg.estilo === 99 ? 0 : 0.28 * ease;
    return {
      pos: new THREE.Vector3(
        Math.sin(ang) * (9.6 - zoom) + pd.x * pull * 0.35 + handheldX,
        6.8 - zoom * 0.75 + handheldY,
        Math.cos(ang) * (9.6 - zoom) + pd.z * pull * 0.35,
      ),
      alvo: new THREE.Vector3(pd.x * pull * 0.5, 2.0, pd.z * pull * 0.5),
      fov: 48 - ease * 3,
      roll: Math.sin(fGlobal * 0.025) * 0.02,
    };
  }

  if (visual.tipo === 'voto3d') {
    const elim = getIAPorCadeira(visual.eliminado, elencoMap);
    const pe = cadeiraPosicao(elim.cadeira, 5.2);
    const norm = new THREE.Vector3(pe.x, 0, pe.z).normalize();
    const perp = new THREE.Vector3(-norm.z, 0, norm.x);
    const orbit = (progCena - 0.5) * 2.1;
    const push = progCena * 1.2;
    const cam = norm
      .clone()
      .multiplyScalar(-3.7 + push)
      .add(perp.multiplyScalar(orbit));
    cam.y = 3.45 - progCena * 0.85 + handheldY;
    cam.x += handheldX;
    return {
      pos: cam,
      alvo: new THREE.Vector3(pe.x * 0.88, 2.15, pe.z * 0.88),
      fov: 49 - progCena * 7,
      roll: Math.sin(progCena * Math.PI) * 0.04,
    };
  }

  if (visual.tipo === 'revelacao3d') {
    const foc = seg.cutawayAlvoCad
      ? getIAPorCadeira(seg.cutawayAlvoCad, elencoMap)
      : seg.falanteId
      ? getIA(seg.falanteId, elencoMap)
      : null;
    if (seg.estilo !== 99 && foc) {
      // Close medio no robo que esta falando ou sendo citado em vez de manter plano distante fixo
      const pf = cadeiraPosicao(foc.cadeira, 5.2);
      const normR = new THREE.Vector3(pf.x, 0, pf.z).normalize();
      const perpR = new THREE.Vector3(-normR.z, 0, normR.x);
      const ladoR = (seg.estilo % 2 === 0 ? 1 : -1) * 1.25;
      const camR = normR.clone().multiplyScalar(-3.15 + ease * 0.6).add(perpR.multiplyScalar(ladoR));
      camR.x += handheldX;
      camR.y = 2.7 + handheldY;
      return {
        pos: camR,
        alvo: new THREE.Vector3(pf.x * 0.86, 2.04, pf.z * 0.86),
        fov: 44 - ease * 3,
        roll: seg.ehPensa ? 0.038 : 0.015 * (seg.estilo % 2 === 0 ? 1 : -1),
      };
    }
    // Orbita ampla dentro dos pilares r=13.5 -> r=10.2..8.6 na narracao geral
    const ang = -0.65 + progCena * 1.45;
    return {
      pos: new THREE.Vector3(
        Math.sin(ang) * (10.2 - progCena * 1.5) + handheldX,
        5.1 - progCena * 1.2 + Math.sin(progCena * Math.PI) * 0.4,
        Math.cos(ang) * (10.2 - progCena * 1.5),
      ),
      alvo: new THREE.Vector3(0, 1.92, 0),
      fov: 48 - ease * 3,
      roll: 0,
    };
  }

  // 'mesa3d' ou palco de fundo: cutaway se seg.cutawayAlvoCad != null, ou 4 modos no falante
  const focoIA = seg.cutawayAlvoCad
    ? getIAPorCadeira(seg.cutawayAlvoCad, elencoMap)
    : seg.falanteId
    ? getIA(seg.falanteId, elencoMap)
    : getIAPorCadeira(6, elencoMap);
  const pf = cadeiraPosicao(focoIA.cadeira, 5.2);
  const norm = new THREE.Vector3(pf.x, 0, pf.z).normalize();
  const perp = new THREE.Vector3(-norm.z, 0, norm.x);

  if (seg.estilo === 99 || visual.tipo === 'elenco' || visual.tipo === 'comentarios' || visual.tipo === 'placar') {
    const ang = fGlobal * 0.012;
    return {
      pos: new THREE.Vector3(Math.sin(ang) * 9.2, 4.4 + drift * 0.5, Math.cos(ang) * 9.2),
      alvo: new THREE.Vector3(0, 1.75, 0),
      fov: 48,
      roll: 0,
    };
  }

  if (seg.cutawayAlvoCad) {
    // Cutaway dramatico no rosto do acusado citado (#N)!
    const cam = norm.clone().multiplyScalar(-2.45 + ease * 0.65).add(perp.multiplyScalar(-0.95 + ease * 0.35));
    cam.y = 2.35 + handheldY;
    cam.x += handheldX;
    return {
      pos: cam,
      alvo: new THREE.Vector3(pf.x * 0.90, 2.22, pf.z * 0.90),
      fov: 42 - ease * 3,
      roll: 0.032,
    };
  }

  const modo = (seg.estilo + focoIA.cadeira) % 4;
  if (modo === 0) {
    const cam = norm.clone().multiplyScalar(-2.9 + ease * 1.05).add(perp.multiplyScalar(1.35 - ease * 0.45));
    cam.y = 2.75 - ease * 0.25 + handheldY;
    cam.x += handheldX;
    return {
      pos: cam,
      alvo: new THREE.Vector3(pf.x * 0.86, 2.08, pf.z * 0.86),
      fov: 47 - ease * 6,
      roll: seg.ehPensa ? 0.05 : 0.012,
    };
  }
  if (modo === 1) {
    const cam = norm.clone().multiplyScalar(-2.45 + ease * 0.55).add(perp.multiplyScalar(-1.15 + ease * 0.55));
    cam.y = 1.62 + handheldY;
    cam.x += handheldX;
    return {
      pos: cam,
      alvo: new THREE.Vector3(pf.x * 0.88, 2.28, pf.z * 0.88),
      fov: 44 - ease * 4,
      roll: seg.ehPensa ? -0.048 : -0.02,
    };
  }
  if (modo === 2) {
    const lat = (ease - 0.5) * 2.4;
    const cam = norm.clone().multiplyScalar(-3.2).add(perp.multiplyScalar(lat));
    cam.y = 2.95 + Math.sin(ease * Math.PI) * 0.25 + handheldY;
    cam.x += handheldX;
    return {
      pos: cam,
      alvo: new THREE.Vector3(pf.x * 0.84, 2.02, pf.z * 0.84),
      fov: 46,
      roll: 0.015 * Math.sin(ease * Math.PI),
    };
  }
  const cadViz = ((focoIA.cadeira + 3) % 8) + 1;
  const pv = cadeiraPosicao(cadViz, 5.2);
  const otsDir = new THREE.Vector3(pf.x - pv.x, 0, pf.z - pv.z).normalize();
  const otsPerp = new THREE.Vector3(-otsDir.z, 0, otsDir.x);
  const cam = new THREE.Vector3(pv.x, 3.30, pv.z).add(otsDir.multiplyScalar(-2.7 + ease * 0.85)).add(otsPerp.multiplyScalar(0.95));
  cam.y += handheldY;
  cam.x += handheldX;
  return {
    pos: cam,
    alvo: new THREE.Vector3(pf.x * 0.88, 2.06, pf.z * 0.88),
    fov: 44 - ease * 3,
    roll: seg.ehPensa ? 0.045 : -0.015,
  };
}

const MioloCena3D: React.FC<{
  cenas: CenaFantasma[];
  fGlobal: number;
  elencoMap: Record<string, ElencoIA>;
}> = ({cenas, fGlobal, elencoMap}) => {
  const {cena, fLocal, poseFinal, falanteId, ehPensa, falanteTexto} = useMemo(() => {
    let acc = 0;
    let cIdx = 0;
    for (let i = 0; i < cenas.length; i++) {
      if (fGlobal < acc + cenas[i].dur || i === cenas.length - 1) {
        cIdx = i;
        break;
      }
      acc += cenas[i].dur;
    }
    const cAtual = cenas[cIdx];
    const fl = Math.max(0, fGlobal - acc);

    const segs = segmentosCamera(cAtual, elencoMap);
    let sIdx = segs.length - 1;
    for (let i = 0; i < segs.length; i++) {
      if (fl < segs[i].end || i === segs.length - 1) {
        sIdx = i;
        break;
      }
    }
    const segAtual = segs[sIdx];
    const segDur = Math.max(1, segAtual.end - segAtual.at);
    const tSeg = (fl - segAtual.at) / segDur;
    let pose = poseSegmento(cAtual.visual, segAtual, tSeg, fl, cAtual.dur, fGlobal, elencoMap);

    const BLEND_FR = 16;
    const idadeSeg = fl - segAtual.at;
    if (sIdx > 0 && idadeSeg < BLEND_FR) {
      const segAnt = segs[sIdx - 1];
      const poseAnt = poseSegmento(cAtual.visual, segAnt, 1, segAtual.at, cAtual.dur, fGlobal - idadeSeg, elencoMap);
      pose = blendPose(poseAnt, pose, idadeSeg / BLEND_FR);
    } else if (cIdx > 0 && fl < BLEND_FR) {
      const cAnt = cenas[cIdx - 1];
      const vAnt = cAnt.visual.tipo;
      if (vAnt !== 'comentarios' && vAnt !== 'elenco' && vAnt !== 'placar' && cAtual.entrada !== 'porta') {
        const segsAnt = segmentosCamera(cAnt, elencoMap);
        const segAnt = segsAnt[segsAnt.length - 1];
        const poseAnt = poseSegmento(cAnt.visual, segAnt, 1, cAnt.dur - 1, cAnt.dur, fGlobal - fl - 1, elencoMap);
        const rAnt = Math.hypot(poseAnt.pos.x, poseAnt.pos.z);
        const rCur = Math.hypot(pose.pos.x, pose.pos.z);
        // So faz blend cross-scene se nao houver salto radial > 4.0 (deixa TransicaoEntrada cortar limpo em dm3d/voto3d)
        if (Math.abs(rAnt - rCur) <= 4.0) {
          pose = blendPose(poseAnt, pose, fl / BLEND_FR);
        }
      }
    }

    let shake = 0;
    for (const o of cAtual.over || []) {
      if (o.tipo === 'selo' || o.tipo === 'numero') {
        const dt = fl - o.at;
        if (dt >= 0 && dt < 12) {
          shake = Math.max(shake, (o.tipo === 'numero' ? 0.14 : 0.085) * (1 - dt / 12));
        }
      }
    }
    if (cAtual.visual.tipo === 'voto3d') {
      const atNum = cAtual.over?.find((o) => o.tipo === 'numero')?.at ?? Math.round(cAtual.dur * 0.52);
      const dtV = fl - atNum;
      if (dtV >= 0 && dtV < 14) shake = Math.max(shake, 0.13 * (1 - dtV / 14));
    }
    if (shake > 0.001) {
      pose = {
        ...pose,
        pos: pose.pos.clone().add(new THREE.Vector3(Math.sin(fGlobal * 2.5) * shake, Math.cos(fGlobal * 3.1) * shake * 0.75, 0)),
        roll: pose.roll + Math.sin(fGlobal * 2.8) * shake * 0.18,
      };
    }

    return {
      cena: cAtual,
      fLocal: fl,
      poseFinal: pose,
      falanteId: segAtual.falanteId,
      ehPensa: segAtual.ehPensa,
      falanteTexto: segAtual.texto,
    };
  }, [cenas, fGlobal, elencoMap]);

  const visual = cena.visual;
  const vivosSet = new Set<number>(
    'vivos' in visual && Array.isArray(visual.vivos) ? visual.vivos : [1, 2, 3, 4, 5, 6, 7, 8],
  );
  const ehRevelacao = visual.tipo === 'revelacao3d';
  const ehVoto = visual.tipo === 'voto3d';
  const ehDM = visual.tipo === 'dm3d';

  // Instante exato da ejecao no voto3d
  const atNumeroVoto = ehVoto
    ? cena.over?.find((o) => o.tipo === 'numero')?.at ?? Math.round(cena.dur * 0.52)
    : 999999;
  const votoEjetadoAgora = ehVoto && fLocal >= atNumeroVoto;

  const corMesa = ehRevelacao ? '#fbbf24' : ehVoto ? '#ef4444' : ehDM ? '#a855f7' : ehPensa ? '#c084fc' : '#06b6d4';

  const iaFalante = falanteId ? getIA(falanteId, elencoMap) : null;
  const posFalante = iaFalante ? cadeiraPosicao(iaFalante.cadeira, 5.2) : null;
  const alvoOlharFalante: [number, number, number] | null = posFalante ? [posFalante.x, 2.2, posFalante.z] : null;

  // Alvo dinamico extraido do #N citado na fala atual!
  const fallbackAlvo =
    'acusado' in visual && visual.acusado
      ? visual.acusado
      : visual.tipo === 'duelo3d' && iaFalante
      ? getIA(iaFalante.id === visual.esq ? visual.dir : visual.esq, elencoMap).cadeira
      : null;
  const cadAcusado = extrairAlvoCadeira(falanteTexto, iaFalante?.cadeira ?? null, vivosSet, fallbackAlvo);
  const posAcusado = cadAcusado ? cadeiraPosicao(cadAcusado, 5.2) : null;

  return (
    <>
      <color attach="background" args={[ehRevelacao ? '#180d28' : '#070b1a']} />
      <fog attach="fog" args={[ehRevelacao ? '#180d28' : '#070b1a', 17, 42]} />
      <Camera3D pose={poseFinal} />

      <hemisphereLight args={['#c7d2fe', '#0f172a', 1.35]} />
      <directionalLight position={[6, 12, 8]} intensity={1.75} color="#ffffff" />
      <directionalLight position={[-8, 7, -6]} intensity={1.05} color={corMesa} />
      <pointLight position={[0, 4.4, 0]} intensity={2.6} distance={22} color={corMesa} />

      {/* Chao amplo r=22 + aneis concentricos */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, 0]}>
        <circleGeometry args={[22, 48]} />
        <meshStandardMaterial color="#090f20" metalness={0.62} roughness={0.42} />
      </mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.02, 0]}>
        <ringGeometry args={[5.85, 6.02, 48]} />
        <meshBasicMaterial color={corMesa} />
      </mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.018, 0]}>
        <ringGeometry args={[3.65, 3.74, 48]} />
        <meshBasicMaterial color={corMesa} transparent opacity={0.28} />
      </mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.016, 0]}>
        <ringGeometry args={[7.8, 7.92, 48]} />
        <meshBasicMaterial color={corMesa} transparent opacity={0.22} />
      </mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.02, 0]}>
        <ringGeometry args={[2.35, 2.52, 40]} />
        <meshBasicMaterial color={corMesa} />
      </mesh>

      {/* Mesa central + holograma compacto rebaixado */}
      <group position={[0, 0, 0]}>
        <mesh position={[0, 0.22, 0]}>
          <cylinderGeometry args={[2.1, 2.45, 0.44, 32]} />
          <meshStandardMaterial color="#0f172a" metalness={0.65} roughness={0.28} />
        </mesh>
        <mesh position={[0, 0.46, 0]} rotation={[Math.PI / 2, 0, 0]}>
          <torusGeometry args={[2.12, 0.055, 8, 36]} />
          <meshStandardMaterial color={corMesa} emissive={corMesa} emissiveIntensity={1.6} />
        </mesh>
        <group position={[0, 1.18 + Math.sin(fGlobal * 0.08) * 0.08, 0]} rotation={[0.2, fGlobal * 0.032, 0]}>
          <mesh>
            <octahedronGeometry args={[0.35, 0]} />
            <meshStandardMaterial color={corMesa} emissive={corMesa} emissiveIntensity={1.45} wireframe transparent opacity={0.78} />
          </mesh>
          <mesh rotation={[Math.PI / 2.2, 0, fGlobal * 0.045]}>
            <torusGeometry args={[0.56, 0.026, 8, 30]} />
            <meshStandardMaterial color="#fde047" emissive={corMesa} emissiveIntensity={1.15} transparent opacity={0.55} />
          </mesh>
        </group>
      </group>

      {/* 8 Pilares externos em r=13.5 + Anel superior y=8.8 (fora de qualquer rota da camera) */}
      <mesh position={[0, 8.8, 0]} rotation={[Math.PI / 2, 0, 0]}>
        <torusGeometry args={[13.5, 0.16, 8, 48]} />
        <meshStandardMaterial color="#1e293b" emissive={corMesa} emissiveIntensity={0.95} metalness={0.6} roughness={0.3} />
      </mesh>
      <mesh position={[0, 8.8, 0]} rotation={[Math.PI / 2, 0, 0]}>
        <torusGeometry args={[9.2, 0.055, 6, 40]} />
        <meshBasicMaterial color={corMesa} transparent opacity={0.35} />
      </mesh>
      {Array.from({length: 8}).map((_, i) => {
        const ang = (i / 8) * Math.PI * 2 + 0.39;
        const px = Math.cos(ang) * 13.5;
        const pz = Math.sin(ang) * 13.5;
        return (
          <group key={i} position={[px, 0, pz]}>
            <mesh position={[0, 4.6, 0]}>
              <cylinderGeometry args={[0.22, 0.28, 9.2, 8]} />
              <meshStandardMaterial color="#111827" metalness={0.7} roughness={0.3} />
            </mesh>
            <mesh position={[0, 4.6, 0]}>
              <boxGeometry args={[0.1, 8.8, 0.1]} />
              <meshStandardMaterial color={corMesa} emissive={corMesa} emissiveIntensity={0.95} />
            </mesh>
          </group>
        );
      })}

      {/* 20 Particulas orbitantes leves */}
      {Array.from({length: 20}).map((_, i) => {
        const a = i * 1.15 + fGlobal * (0.012 + (i % 3) * 0.004);
        const r = 3.2 + (i % 5) * 1.25;
        const y = ehRevelacao
          ? 6.6 - ((fGlobal * 0.045 + i * 0.65) % 5.8)
          : 1.4 + ((i * 0.7 + fGlobal * 0.022) % 5.4);
        return (
          <mesh key={i} position={[Math.cos(a) * r, y, Math.sin(a) * r]} rotation={[fGlobal * 0.05, a, 0]}>
            <octahedronGeometry args={[ehRevelacao ? 0.075 : 0.055, 0]} />
            <meshBasicMaterial color={ehRevelacao ? '#fde047' : i % 2 === 0 ? corMesa : '#e0f2fe'} transparent opacity={0.72} />
          </mesh>
        );
      })}

      {/* Pulso dourado expansivo no chao ao iniciar revelacao3d */}
      {ehRevelacao && fLocal < 38 && (
        <mesh position={[0, 0.05, 0]} rotation={[-Math.PI / 2, 0, 0]}>
          <ringGeometry args={[2.2 + fLocal * 0.22, 2.55 + fLocal * 0.22, 36]} />
          <meshBasicMaterial color="#fde047" transparent opacity={Math.max(0, 0.75 * (1 - fLocal / 38))} depthWrite={false} />
        </mesh>
      )}

      {/* Holofote translucido no falante ativo */}
      {posFalante && (
        <mesh position={[posFalante.x, 3.6, posFalante.z]}>
          <cylinderGeometry args={[0.25, 1.55, 7.2, 16, 1, true]} />
          <meshBasicMaterial
            color={iaFalante?.cor ?? corMesa}
            transparent
            opacity={0.075}
            depthWrite={false}
            side={THREE.DoubleSide}
            blending={THREE.AdditiveBlending}
          />
        </mesh>
      )}

      {/* Holofote vermelho + onda + Raio de Ejecao no voto3d ao atingir atNumeroVoto */}
      {ehVoto && (() => {
        const pe = cadeiraPosicao(visual.eliminado, 5.2);
        const rShock = 0.8 + ((fLocal * 0.095) % 2.9);
        const opShock = Math.max(0, 0.58 * (1 - (rShock - 0.8) / 2.9));
        const ageEj = Math.max(0, fLocal - atNumeroVoto);
        return (
          <>
            <mesh position={[pe.x, 3.6, pe.z]}>
              <cylinderGeometry args={[0.28, 1.65, 7.2, 16, 1, true]} />
              <meshBasicMaterial
                color="#ef4444"
                transparent
                opacity={votoEjetadoAgora ? 0.19 : 0.08}
                depthWrite={false}
                side={THREE.DoubleSide}
                blending={THREE.AdditiveBlending}
              />
            </mesh>
            <mesh position={[pe.x, 0.05, pe.z]} rotation={[-Math.PI / 2, 0, 0]}>
              <ringGeometry args={[rShock, rShock + 0.14, 28]} />
              <meshBasicMaterial color="#ef4444" transparent opacity={opShock} depthWrite={false} />
            </mesh>
            {votoEjetadoAgora && (
              <>
                <mesh position={[pe.x, 4.5, pe.z]}>
                  <cylinderGeometry args={[0.52, 0.85, 9.0, 16, 1, true]} />
                  <meshBasicMaterial
                    color="#fca5a5"
                    transparent
                    opacity={Math.max(0.08, 0.34 * Math.exp(-ageEj * 0.03))}
                    depthWrite={false}
                    side={THREE.DoubleSide}
                    blending={THREE.AdditiveBlending}
                  />
                </mesh>
                {Array.from({length: 10}).map((_, k) => {
                  const sy = 0.9 + ((ageEj * 0.18 + k * 0.65) % 6.2);
                  const angK = k * 0.63 + ageEj * 0.08;
                  return (
                    <mesh key={k} position={[pe.x + Math.cos(angK) * 0.55, sy, pe.z + Math.sin(angK) * 0.55]}>
                      <octahedronGeometry args={[0.07, 0]} />
                      <meshBasicMaterial color={k % 2 === 0 ? '#ef4444' : '#fde047'} />
                    </mesh>
                  );
                })}
              </>
            )}
          </>
        );
      })()}

      {/* Laser dinamico de acusacao entre falante -> alvo citado */}
      {posFalante && posAcusado && iaFalante && cadAcusado !== iaFalante.cadeira && (
        <LaserAcusacao3D
          dePos={[posFalante.x, 0, posFalante.z]}
          paraPos={[posAcusado.x, 0, posAcusado.z]}
          cor={iaFalante.cor}
          fGlobal={fGlobal}
        />
      )}

      {/* Os 8 robos 3D */}
      {Array.from({length: 8}, (_, idx) => idx + 1).map((cad) => {
        const ia = getIAPorCadeira(cad, elencoMap);
        const {x, z, rotY} = cadeiraPosicao(cad, 5.2);
        const ejetadoAgora = votoEjetadoAgora && visual.eliminado === cad;
        const vivo = vivosSet.has(cad) && !ejetadoAgora;
        const ehFalante = falanteId === ia.id;
        let humor: HumorRobo3D = 'neutro';
        if (!vivo) humor = 'eliminado';
        else if (ehRevelacao) humor = ehFalante ? 'falando' : 'choque';
        else if (ehVoto && visual.eliminado === cad) humor = 'choque';
        else if (ehFalante) humor = ehPensa ? 'pensando' : 'falando';
        else if (cadAcusado === cad) humor = 'acusado';
        else if (visual.tipo === 'duelo3d' && (visual.esq === ia.id || visual.dir === ia.id)) humor = 'raiva';

        const alvoParaEste: [number, number, number] | null = ehFalante
          ? posAcusado
            ? [posAcusado.x, 2.2, posAcusado.z]
            : null
          : alvoOlharFalante;

        return (
          <Robo3D
            key={cad}
            id={ia.id}
            cadeira={cad}
            cor={ia.cor}
            pos={[x, 0, z]}
            rotY={rotY}
            f={fGlobal}
            humor={humor}
            vivo={vivo}
            revelacao={ehRevelacao}
            alvoOlhar={alvoParaEste}
            apontando={ehFalante && !ehPensa && Boolean(posAcusado)}
          />
        );
      })}

      {/* Arcos 3D + pacotes de DM */}
      {visual.tipo === 'dm3d' &&
        visual.dms.map((dm, i) => (
          <ArcoDM3D
            key={i}
            de={dm.de}
            para={dm.para}
            destaque={dm.de === visual.destaque_de && dm.para === visual.destaque_para}
            fGlobal={fGlobal}
          />
        ))}

      {/* Barras 3D animadas e limitadas */}
      {visual.tipo === 'voto3d' &&
        Object.entries(visual.votos).map(([cadS, qtd]) => {
          const cad = Number(cadS);
          return (
            <BarraVoto3D
              key={cad}
              cadeira={cad}
              votos={qtd}
              eliminado={cad === visual.eliminado}
              fLocal={fLocal}
              fGlobal={fGlobal}
            />
          );
        })}
    </>
  );
};

export const Cena3D: React.FC<{
  cenas: CenaFantasma[];
  fGlobal: number;
  width: number;
  height: number;
  elencoMap: Record<string, ElencoIA>;
}> = ({cenas, fGlobal, width, height, elencoMap}) => {
  return (
    <ThreeCanvas
      width={width}
      height={height}
      dpr={1}
      shadows={false}
      camera={{fov: 46, near: 0.1, far: 95}}
      gl={{antialias: true, preserveDrawingBuffer: true}}
    >
      <MioloCena3D cenas={cenas} fGlobal={fGlobal} elencoMap={elencoMap} />
    </ThreeCanvas>
  );
};
