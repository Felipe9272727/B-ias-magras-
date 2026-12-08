// Cenario 3D principal do video "8 IAs Procurando o Humano (Sem Nenhum Humano)" em Three.js (@remotion/three).
// Suporta os 5 modos de camera 3D com deriva continua: mesa3d, duelo3d, dm3d, voto3d e revelacao3d.
// Zero shadow maps pesados para render rapido e confiavel em headless Chromium / swangle.
import React, {useMemo} from 'react';
import {useThree} from '@react-three/fiber';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {Robo3D, type HumorRobo3D} from './Robos3D';
import {cadeiraPosicao, type ElencoIA, getIA, getIAPorCadeira, type OverFantasma, type VisualFantasma} from './tipos';

const Camera3D: React.FC<{pos: THREE.Vector3; alvo: THREE.Vector3; fov: number}> = ({pos, alvo, fov}) => {
  const camera = useThree((st) => st.camera) as THREE.PerspectiveCamera;
  if (camera.fov !== fov) {
    camera.fov = fov;
    camera.updateProjectionMatrix();
  }
  camera.position.copy(pos);
  camera.lookAt(alvo);
  camera.updateMatrixWorld();
  return null;
};

// Tubo 3D luminoso curvado para representar DMs secretas voando entre cadeiras
const ArcoDM3D: React.FC<{de: number; para: number; destaque: boolean; f: number}> = ({de, para, destaque, f}) => {
  const geom = useMemo(() => {
    const pA = cadeiraPosicao(de, 4.7);
    const pB = cadeiraPosicao(para, 4.7);
    const a = new THREE.Vector3(pA.x, 2.35, pA.z);
    const b = new THREE.Vector3(pB.x, 2.35, pB.z);
    const mid = a.clone().add(b).multiplyScalar(0.5);
    mid.y = destaque ? 4.3 : 3.5;
    const curve = new THREE.QuadraticBezierCurve3(a, mid, b);
    return new THREE.TubeGeometry(curve, 24, destaque ? 0.085 : 0.04, 8, false);
  }, [de, para, destaque]);

  const pulso = 0.8 + 0.6 * Math.abs(Math.sin(f * 0.22));
  return (
    <mesh geometry={geom}>
      <meshStandardMaterial
        color={destaque ? '#fb7185' : '#38bdf8'}
        emissive={destaque ? '#ef4444' : '#0ea5e9'}
        emissiveIntensity={destaque ? 2.1 * pulso : 0.95}
        transparent
        opacity={destaque ? 0.96 : 0.62}
      />
    </mesh>
  );
};

// Barra 3D flutuante de contagem de votos acima da cadeira na fase voto3d
const BarraVoto3D: React.FC<{cadeira: number; votos: number; eliminado: boolean; f: number}> = ({
  cadeira,
  votos,
  eliminado,
  f,
}) => {
  const p = cadeiraPosicao(cadeira, 5.2);
  const alt = 0.4 + votos * 0.38;
  const cor = eliminado ? '#ef4444' : '#f59e0b';
  const blink = eliminado ? 1.2 + 0.8 * Math.abs(Math.sin(f * 0.35)) : 1.0;
  return (
    <group position={[p.x, 2.95 + alt / 2, p.z]}>
      <mesh>
        <boxGeometry args={[0.42, alt, 0.42]} />
        <meshStandardMaterial color={cor} emissive={cor} emissiveIntensity={blink} />
      </mesh>
    </group>
  );
};

const MioloCena3D: React.FC<{
  visual: VisualFantasma;
  f: number;
  dur: number;
  overAtivo?: OverFantasma | null;
  elencoMap: Record<string, ElencoIA>;
}> = ({visual, f, dur, overAtivo, elencoMap}) => {
  const prog = Math.min(1, Math.max(0, f / Math.max(1, dur)));

  // Quem esta falando/pensando neste quadro?
  let falanteId: string | null = null;
  let ehPensa = false;
  if (overAtivo?.tipo === 'fala') {
    falanteId = overAtivo.ia;
  } else if (overAtivo?.tipo === 'pensa') {
    falanteId = overAtivo.ia;
    ehPensa = true;
  } else if (overAtivo?.tipo === 'dm') {
    falanteId = overAtivo.de;
    ehPensa = true;
  } else if ('foco' in visual && visual.foco) {
    falanteId = visual.foco;
  }

  const vivosSet = new Set<number>(
    'vivos' in visual && Array.isArray(visual.vivos) ? visual.vivos : [1, 2, 3, 4, 5, 6, 7, 8],
  );
  const ehRevelacao = visual.tipo === 'revelacao3d';
  const ehVoto = visual.tipo === 'voto3d';
  const ehDM = visual.tipo === 'dm3d';

  const corMesa = ehRevelacao
    ? '#fbbf24'
    : ehVoto
    ? '#ef4444'
    : ehDM
    ? '#a855f7'
    : '#06b6d4';

  // Calcula posicao + alvo de camera com deriva suave continua (sem cortes secos estaticos)
  const {camPos, camAlvo, fov} = useMemo(() => {
    const drift = Math.sin(prog * Math.PI * 1.4) * 0.9;
    const zoomShift = prog * 0.9;

    if (visual.tipo === 'duelo3d') {
      const iaA = getIA(visual.esq, elencoMap);
      const iaB = getIA(visual.dir, elencoMap);
      const pA = cadeiraPosicao(iaA.cadeira, 5.2);
      const pB = cadeiraPosicao(iaB.cadeira, 5.2);
      const alvoX = (pA.x + pB.x) * 0.5;
      const alvoZ = (pA.z + pB.z) * 0.5;
      const dirAlvo = new THREE.Vector3(alvoX, 0, alvoZ);
      const norm = dirAlvo.length() > 0.1 ? dirAlvo.clone().normalize() : new THREE.Vector3(0, 0, -1);
      // Camera posicionada dentro do anel olhando pros dois rivais
      const cam = norm.clone().multiplyScalar(-3.2 + zoomShift * 0.7);
      cam.y = 2.65 + drift * 0.22;
      cam.x += Math.cos(f * 0.025) * 0.55;
      return {
        camPos: cam,
        camAlvo: new THREE.Vector3(alvoX, 1.95, alvoZ),
        fov: 46,
      };
    }

    if (visual.tipo === 'dm3d') {
      // Vista aerea angular mostrando toda a teia 3D de DMs
      const ang = 0.35 + prog * 0.45;
      return {
        camPos: new THREE.Vector3(Math.sin(ang) * 9.8, 7.6 - zoomShift * 0.7, Math.cos(ang) * 9.8),
        camAlvo: new THREE.Vector3(0, 2.0, 0),
        fov: 48,
      };
    }

    if (visual.tipo === 'voto3d') {
      const elim = getIAPorCadeira(visual.eliminado, elencoMap);
      const pe = cadeiraPosicao(elim.cadeira, 5.2);
      const norm = new THREE.Vector3(pe.x, 0, pe.z).normalize();
      const cam = norm.clone().multiplyScalar(-3.4 + zoomShift * 0.6);
      cam.y = 3.2;
      cam.x += drift * 0.5;
      return {
        camPos: cam,
        camAlvo: new THREE.Vector3(pe.x * 0.85, 2.15, pe.z * 0.85),
        fov: 47,
      };
    }

    if (visual.tipo === 'revelacao3d') {
      // Orbita cinematica celebratoria ao redor das 8 cadeiras iluminadas
      const ang = -0.5 + prog * 1.15;
      return {
        camPos: new THREE.Vector3(Math.sin(ang) * (10.6 - zoomShift), 4.8 + drift * 0.35, Math.cos(ang) * (10.6 - zoomShift)),
        camAlvo: new THREE.Vector3(0, 1.9, 0),
        fov: 48,
      };
    }

    // Padrao 'mesa3d' ou fallback ao fundo (para telas comments/elenco/placar)
    const focoIA = falanteId ? getIA(falanteId, elencoMap) : getIAPorCadeira(6, elencoMap);
    const pf = cadeiraPosicao(focoIA.cadeira, 5.2);
    const norm = new THREE.Vector3(pf.x, 0, pf.z).normalize();
    const perp = new THREE.Vector3(-norm.z, 0, norm.x);
    const cam = norm
      .clone()
      .multiplyScalar(-2.4 + zoomShift * 0.6)
      .add(perp.multiplyScalar(1.4 + drift * 0.7));
    cam.y = 2.85;
    return {
      camPos: cam,
      camAlvo: new THREE.Vector3(pf.x * 0.82, 2.05, pf.z * 0.82),
      fov: 46,
    };
  }, [visual, falanteId, prog, f, elencoMap]);

  return (
    <>
      <color attach="background" args={[ehRevelacao ? '#160d24' : '#060916']} />
      <fog attach="fog" args={[ehRevelacao ? '#160d24' : '#060916', 14, 34]} />
      <Camera3D pos={camPos} alvo={camAlvo} fov={fov} />

      {/* Iluminacao de estudio rapida para swangle */}
      <hemisphereLight args={['#a5b4fc', '#0f172a', 1.25]} />
      <directionalLight position={[6, 12, 8]} intensity={1.7} color="#ffffff" />
      <directionalLight position={[-8, 7, -6]} intensity={0.95} color={corMesa} />
      <pointLight position={[0, 4.2, 0]} intensity={2.4} distance={18} color={corMesa} />

      {/* Chao escuro + anel neon do tribunal */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, 0]}>
        <circleGeometry args={[18, 48]} />
        <meshStandardMaterial color="#090e1d" metalness={0.6} roughness={0.45} />
      </mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.02, 0]}>
        <ringGeometry args={[5.85, 6.02, 48]} />
        <meshBasicMaterial color={corMesa} />
      </mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.02, 0]}>
        <ringGeometry args={[2.35, 2.52, 40]} />
        <meshBasicMaterial color={corMesa} />
      </mesh>

      {/* Mesa / Nucleo holografico central */}
      <group position={[0, 0, 0]}>
        <mesh position={[0, 0.22, 0]}>
          <cylinderGeometry args={[2.1, 2.45, 0.44, 32]} />
          <meshStandardMaterial color="#0f172a" metalness={0.65} roughness={0.28} />
        </mesh>
        <mesh position={[0, 0.46, 0]} rotation={[Math.PI / 2, 0, 0]}>
          <torusGeometry args={[2.12, 0.055, 8, 36]} />
          <meshStandardMaterial color={corMesa} emissive={corMesa} emissiveIntensity={1.6} />
        </mesh>
        {/* Holograma rotativo central */}
        <group position={[0, 1.85 + Math.sin(f * 0.08) * 0.14, 0]} rotation={[0.25, f * 0.03, 0]}>
          <mesh>
            <octahedronGeometry args={[0.58, 0]} />
            <meshStandardMaterial color={corMesa} emissive={corMesa} emissiveIntensity={1.45} wireframe />
          </mesh>
          <mesh rotation={[Math.PI / 2.2, 0, f * 0.04]}>
            <torusGeometry args={[0.92, 0.035, 8, 32]} />
            <meshStandardMaterial color="#fde047" emissive={corMesa} emissiveIntensity={1.2} />
          </mesh>
        </group>
      </group>

      {/* 8 Pilares de luz de cenario ao redor */}
      {Array.from({length: 8}).map((_, i) => {
        const ang = (i / 8) * Math.PI * 2 + 0.39;
        const px = Math.cos(ang) * 9.5;
        const pz = Math.sin(ang) * 9.5;
        return (
          <group key={i} position={[px, 0, pz]}>
            <mesh position={[0, 4.5, 0]}>
              <cylinderGeometry args={[0.18, 0.24, 9, 8]} />
              <meshStandardMaterial color="#111827" metalness={0.7} roughness={0.3} />
            </mesh>
            <mesh position={[0, 4.5, 0]}>
              <boxGeometry args={[0.08, 8.2, 0.08]} />
              <meshStandardMaterial color={corMesa} emissive={corMesa} emissiveIntensity={0.8} />
            </mesh>
          </group>
        );
      })}

      {/* As 8 cadeiras / robos 3D */}
      {Array.from({length: 8}, (_, idx) => idx + 1).map((cad) => {
        const ia = getIAPorCadeira(cad, elencoMap);
        const {x, z, rotY} = cadeiraPosicao(cad, 5.2);
        const vivo = vivosSet.has(cad);
        const ehFalante = falanteId === ia.id;
        let humor: HumorRobo3D = 'neutro';
        if (!vivo) humor = 'eliminado';
        else if (ehRevelacao) humor = ehFalante ? 'falando' : 'choque';
        else if (ehVoto && visual.eliminado === cad) humor = 'choque';
        else if (ehFalante) humor = ehPensa ? 'pensando' : 'falando';
        else if ('acusado' in visual && visual.acusado === cad) humor = 'acusado';
        else if (visual.tipo === 'duelo3d' && (visual.esq === ia.id || visual.dir === ia.id)) humor = 'raiva';

        return (
          <Robo3D
            key={cad}
            id={ia.id}
            cadeira={cad}
            cor={ia.cor}
            pos={[x, 0, z]}
            rotY={rotY}
            f={f}
            humor={humor}
            vivo={vivo}
            revelacao={ehRevelacao}
          />
        );
      })}

      {/* Arcos 3D luminosos das DMs secretas */}
      {visual.tipo === 'dm3d' &&
        visual.dms.map((dm, i) => (
          <ArcoDM3D
            key={i}
            de={dm.de}
            para={dm.para}
            destaque={dm.de === visual.destaque_de && dm.para === visual.destaque_para}
            f={f}
          />
        ))}

      {/* Barras 3D de votos na cena voto3d */}
      {visual.tipo === 'voto3d' &&
        Object.entries(visual.votos).map(([cadS, qtd]) => {
          const cad = Number(cadS);
          return <BarraVoto3D key={cad} cadeira={cad} votos={qtd} eliminado={cad === visual.eliminado} f={f} />;
        })}
    </>
  );
};

export const Cena3D: React.FC<{
  visual: VisualFantasma;
  f: number;
  dur: number;
  width: number;
  height: number;
  overAtivo?: OverFantasma | null;
  elencoMap: Record<string, ElencoIA>;
}> = ({visual, f, dur, width, height, overAtivo, elencoMap}) => {
  return (
    <ThreeCanvas
      width={width}
      height={height}
      dpr={1}
      shadows={false}
      camera={{fov: 46, near: 0.1, far: 80}}
      gl={{antialias: true, preserveDrawingBuffer: true}}
    >
      <MioloCena3D visual={visual} f={f} dur={dur} overAtivo={overAtivo} elencoMap={elencoMap} />
    </ThreeCanvas>
  );
};
