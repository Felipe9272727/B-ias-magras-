// 8 robos 3D procedurais estilizados em Three.js para o tribunal "8 IAs Procurando o Humano".
// Rastreamento suave de cabeca/pupilas rumo ao falante ativo, gestos de acusacao/susto, sobrancelhas,
// visor OLED, equalizador vocal 3D pulsante, halo flutuante de pensamento e podio numerado #1..#8.
import React, {useMemo} from 'react';
import '@react-three/fiber';
import * as THREE from 'three';

export type HumorRobo3D = 'neutro' | 'falando' | 'pensando' | 'acusado' | 'raiva' | 'choque' | 'eliminado';

type PropsRobo = {
  id: string;
  cadeira: number;
  cor: string;
  pos: [number, number, number];
  rotY: number;
  f: number;
  humor: HumorRobo3D;
  vivo: boolean;
  revelacao?: boolean;
  alvoOlhar?: [number, number, number] | null;
  apontando?: boolean;
};

// Cria textura nitida com o numero #1..#8 para a placa dianteira do podio
function usePlacaTextura(cadeira: number, cor: string, vivo: boolean): THREE.CanvasTexture | null {
  return useMemo(() => {
    if (typeof document === 'undefined') return null;
    const canvas = document.createElement('canvas');
    canvas.width = 256;
    canvas.height = 128;
    const ctx = canvas.getContext('2d');
    if (!ctx) return null;
    ctx.fillStyle = vivo ? '#091022' : '#180c12';
    ctx.fillRect(0, 0, 256, 128);
    ctx.strokeStyle = vivo ? cor : '#ef4444';
    ctx.lineWidth = 10;
    ctx.strokeRect(8, 8, 240, 112);
    ctx.fillStyle = vivo ? '#ffffff' : '#f87171';
    ctx.font = '900 72px sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(`#${cadeira}`, 128, 66);
    const tex = new THREE.CanvasTexture(canvas);
    tex.needsUpdate = true;
    return tex;
  }, [cadeira, cor, vivo]);
}

export const Robo3D: React.FC<PropsRobo> = ({
  id,
  cadeira,
  cor,
  pos,
  rotY,
  f,
  humor,
  vivo,
  revelacao = false,
  alvoOlhar,
  apontando = false,
}) => {
  const corObj = useMemo(() => new THREE.Color(cor), [cor]);
  const corEscura = useMemo(() => corObj.clone().multiplyScalar(0.32), [corObj]);
  const placaTex = usePlacaTextura(cadeira, cor, vivo);

  const fase = cadeira * 1.37;
  const falando = humor === 'falando';
  const pensando = humor === 'pensando';
  const choque = humor === 'choque' || revelacao;
  const eliminado = !vivo || humor === 'eliminado';
  const raivaOuAcusado = humor === 'raiva' || humor === 'acusado';

  // Calculo de angulo da cabeca/pupilas rumo ao falante/alvo ativo
  let headYaw = 0;
  let pupilShiftX = 0;
  if (!eliminado && alvoOlhar) {
    const dx = alvoOlhar[0] - pos[0];
    const dz = alvoOlhar[2] - pos[2];
    if (dx * dx + dz * dz > 0.25) {
      const angMundo = Math.atan2(dx, dz);
      let rel = angMundo - rotY;
      while (rel > Math.PI) rel -= Math.PI * 2;
      while (rel < -Math.PI) rel += Math.PI * 2;
      headYaw = Math.max(-0.58, Math.min(0.58, rel * 0.68));
      pupilShiftX = Math.max(-0.04, Math.min(0.04, rel * 0.045));
    }
  }

  // Animacoes deterministicas ligadas ao frame `f`
  const bobY = eliminado
    ? -0.14
    : Math.sin(f * 0.1 + fase) * (falando ? 0.068 : 0.028) - (humor === 'acusado' ? 0.04 : 0);
  const nodX = eliminado ? 0.42 : falando ? Math.sin(f * 0.45) * 0.09 : pensando ? -0.12 : 0;
  const leanZ = falando
    ? Math.sin(f * 0.16) * 0.055
    : humor === 'acusado'
    ? Math.sin(f * 0.95) * 0.032
    : choque
    ? Math.sin(f * 0.7) * 0.045
    : 0;

  // Piscar deterministicamente a cada ~95 frames
  const blinkCycle = (f + cadeira * 19) % 95;
  const eyeScaleY = eliminado
    ? 0.08
    : blinkCycle >= 91
    ? 0.12
    : raivaOuAcusado
    ? 0.62
    : choque
    ? 1.32
    : 1.0;

  const eyeColor = eliminado
    ? '#52525b'
    : raivaOuAcusado
    ? '#ef4444'
    : pensando
    ? '#38bdf8'
    : choque
    ? '#fde047'
    : cor;

  const emissiveIntensity = eliminado ? 0.08 : falando ? 1.85 : choque ? 1.65 : 0.95;

  return (
    <group position={pos} rotation={[0, rotY, 0]}>
      {/* Halo luminoso na base do podio quando fala ou eliminado */}
      {(falando || eliminado) && (
        <mesh position={[0, 0.04, 0]} rotation={[Math.PI / 2, 0, 0]}>
          <ringGeometry args={[0.92, 1.08 + (falando ? Math.sin(f * 0.25) * 0.06 : 0), 28]} />
          <meshBasicMaterial
            color={eliminado ? '#ef4444' : cor}
            transparent
            opacity={eliminado ? 0.38 : 0.55}
            depthWrite={false}
          />
        </mesh>
      )}

      {/* Bancada / Podio cilindrico dianteiro */}
      <mesh position={[0, 0.45, 0]}>
        <cylinderGeometry args={[0.72, 0.86, 0.9, 20]} />
        <meshStandardMaterial color={eliminado ? '#18141c' : '#121a30'} metalness={0.55} roughness={0.35} />
      </mesh>
      {/* Anel LED na borda superior do podio */}
      <mesh position={[0, 0.91, 0]} rotation={[Math.PI / 2, 0, 0]}>
        <torusGeometry args={[0.74, 0.04, 8, 28]} />
        <meshStandardMaterial
          color={eliminado ? '#991b1b' : cor}
          emissive={eliminado ? '#991b1b' : cor}
          emissiveIntensity={eliminado ? 0.65 : falando ? 2.2 : 1.0}
        />
      </mesh>

      {/* Placa frontal com numero #1..#8 */}
      {placaTex && (
        <mesh position={[0, 0.5, 0.81]}>
          <planeGeometry args={[0.78, 0.39]} />
          <meshBasicMaterial map={placaTex} />
        </mesh>
      )}

      {/* Grupo do corpo do robo */}
      <group position={[0, 0.96 + bobY, -0.05]} rotation={[nodX * 0.25, headYaw * 0.28, leanZ]}>
        {/* Torso */}
        <mesh position={[0, 0.55, 0]}>
          <cylinderGeometry args={[0.42, 0.34, 0.86, 16]} />
          <meshStandardMaterial
            color={eliminado ? '#343442' : cor}
            metalness={0.35}
            roughness={0.38}
            emissive={eliminado ? '#1e1b2e' : corEscura}
            emissiveIntensity={eliminado ? 0.22 : 0.35}
          />
        </mesh>

        {/* Nucleo / Gravata luminosa no peito */}
        <mesh position={[0, 0.62, 0.38]}>
          <boxGeometry args={[0.32, 0.18, 0.1]} />
          <meshStandardMaterial
            color="#0b1020"
            emissive={eyeColor}
            emissiveIntensity={eliminado ? 0.1 : falando ? 1.75 : 0.7}
          />
        </mesh>

        {/* Barras do equalizador vocal quando fala */}
        {falando && !eliminado && (
          <group position={[0, 0.62, 0.45]}>
            {[-0.09, -0.03, 0.03, 0.09].map((bx, i) => {
              const bh = 0.04 + 0.1 * Math.abs(Math.sin(f * 0.6 + i * 1.4));
              return (
                <mesh key={i} position={[bx, 0, 0]}>
                  <boxGeometry args={[0.035, bh, 0.03]} />
                  <meshStandardMaterial color="#ffffff" emissive="#fef08a" emissiveIntensity={2.0} />
                </mesh>
              );
            })}
          </group>
        )}

        {/* Ombros / Bracos estilizados (braco direito aponta em acusacao) */}
        {[-0.5, 0.5].map((sx, idx) => {
          const rotBracoX = eliminado
            ? 0.25
            : apontando && idx === 1
            ? -1.25 + Math.sin(f * 0.4) * 0.14
            : falando
            ? Math.sin(f * 0.32 + idx * 2) * 0.34 - 0.25
            : choque
            ? -0.78
            : humor === 'acusado'
            ? -0.45 + Math.sin(f * 0.8 + idx) * 0.08
            : 0.1;
          return (
            <group
              key={idx}
              position={[sx, 0.78, 0]}
              rotation={[rotBracoX, 0, sx > 0 ? -0.18 : 0.18]}
            >
              <mesh position={[0, -0.22, 0]}>
                <capsuleGeometry args={[0.11, 0.32, 6, 10]} />
                <meshStandardMaterial
                  color={eliminado ? '#343442' : cor}
                  metalness={0.35}
                  roughness={0.42}
                  emissive={eliminado ? '#1e1b2e' : '#000000'}
                  emissiveIntensity={eliminado ? 0.22 : 0}
                />
              </mesh>
            </group>
          );
        })}

        {/* Pescoco */}
        <mesh position={[0, 1.04, 0]}>
          <cylinderGeometry args={[0.13, 0.16, 0.16, 12]} />
          <meshStandardMaterial color="#1f2937" metalness={0.7} roughness={0.3} />
        </mesh>

        {/* CABECA + VISOR + OLHOS + SOBRANCELHAS + ACESSORIO */}
        <group position={[0, 1.42, 0]} rotation={[nodX, headYaw * 0.72, 0]}>
          <mesh>
            <boxGeometry args={[0.92, 0.68, 0.76]} />
            <meshStandardMaterial
              color={eliminado ? '#343442' : cor}
              metalness={0.32}
              roughness={0.32}
              emissive={eliminado ? '#1e1b2e' : corEscura}
              emissiveIntensity={eliminado ? 0.22 : 0.3}
            />
          </mesh>

          {/* Visor escuro frontal */}
          <mesh position={[0, 0, 0.37]}>
            <boxGeometry args={[0.76, 0.44, 0.06]} />
            <meshStandardMaterial color="#050814" metalness={0.8} roughness={0.15} />
          </mesh>

          {/* Olhos LED 3D */}
          {[-0.18, 0.18].map((ex, i) => (
            <mesh
              key={i}
              position={[ex, 0.03, 0.41]}
              scale={[1, eyeScaleY, 1]}
              rotation={[0, 0, raivaOuAcusado ? (i === 0 ? -0.28 : 0.28) : 0]}
            >
              <boxGeometry args={[0.16, 0.16, 0.04]} />
              <meshStandardMaterial color="#ffffff" emissive={eyeColor} emissiveIntensity={emissiveIntensity} />
            </mesh>
          ))}

          {/* Sobrancelhas expressivas 3D */}
          {!eliminado && [-0.18, 0.18].map((ex, i) => {
            const browY = choque || pensando ? 0.17 : raivaOuAcusado ? 0.12 : 0.145;
            const browTilt = raivaOuAcusado ? (i === 0 ? -0.34 : 0.34) : pensando ? (i === 0 ? 0.18 : -0.06) : 0;
            return (
              <mesh key={i} position={[ex, browY, 0.425]} rotation={[0, 0, browTilt]}>
                <boxGeometry args={[0.19, 0.032, 0.03]} />
                <meshBasicMaterial color={raivaOuAcusado ? '#fca5a5' : '#e2e8f0'} />
              </mesh>
            );
          })}

          {/* Pupilas / Brilho nos olhos acompanhando alvo */}
          {!eliminado && eyeScaleY > 0.3 && [-0.18, 0.18].map((ex, i) => (
            <mesh key={i} position={[ex + 0.015 + pupilShiftX, 0.055, 0.435]}>
              <sphereGeometry args={[0.032, 8, 8]} />
              <meshBasicMaterial color="#ffffff" />
            </mesh>
          ))}

          {/* Boca expressiva */}
          <mesh position={[0, -0.14, 0.41]}>
            <boxGeometry
              args={[
                falando ? 0.24 + 0.08 * Math.abs(Math.sin(f * 0.55)) : choque ? 0.16 : 0.2,
                falando ? 0.06 + 0.05 * Math.abs(Math.cos(f * 0.55)) : choque ? 0.1 : 0.035,
                0.03,
              ]}
            />
            <meshStandardMaterial color="#ffffff" emissive={eyeColor} emissiveIntensity={emissiveIntensity} />
          </mesh>

          {/* Acessorios exclusivos por IA */}
          {id === 'neon' && (
            <mesh position={[0, 0.52, 0]} rotation={[0, f * 0.06, 0]}>
              <octahedronGeometry args={[0.2, 0]} />
              <meshStandardMaterial color="#67e8f9" emissive="#22d3ee" emissiveIntensity={1.6} />
            </mesh>
          )}
          {id === 'luna' && (
            <group position={[0, 0.44, 0]}>
              <mesh>
                <cylinderGeometry args={[0.26, 0.22, 0.16, 6]} />
                <meshStandardMaterial color="#fde047" emissive="#eab308" emissiveIntensity={0.85} metalness={0.8} roughness={0.2} />
              </mesh>
            </group>
          )}
          {id === 'deepseek' && (
            <mesh position={[0, 0.46, -0.04]}>
              <coneGeometry args={[0.14, 0.34, 4]} />
              <meshStandardMaterial color="#60a5fa" emissive="#3b82f6" emissiveIntensity={1.1} />
            </mesh>
          )}
          {id === 'qwen' && (
            <group position={[0, 0.46, 0]}>
              {[-0.2, 0.2].map((ax, i) => (
                <mesh key={i} position={[ax, 0.1, 0]} rotation={[0, 0, i === 0 ? 0.25 : -0.25]}>
                  <cylinderGeometry args={[0.03, 0.04, 0.32, 8]} />
                  <meshStandardMaterial color="#c084fc" emissive="#a855f7" emissiveIntensity={1.2} />
                </mesh>
              ))}
            </group>
          )}
          {id === 'mimo' && (
            <group>
              {[-0.53, 0.53].map((ox, i) => (
                <mesh key={i} position={[ox, 0.1, 0]} rotation={[0, 0, Math.PI / 2]}>
                  <cylinderGeometry args={[0.16, 0.16, 0.1, 12]} />
                  <meshStandardMaterial color="#fca5a5" emissive="#ef4444" emissiveIntensity={1.0} />
                </mesh>
              ))}
            </group>
          )}
          {id === 'inkling' && (
            <mesh position={[0, 0.48, 0]} rotation={[0.2, 0, 0]}>
              <coneGeometry args={[0.16, 0.32, 12]} />
              <meshStandardMaterial color="#f472b6" emissive="#ec4899" emissiveIntensity={1.1} />
            </mesh>
          )}
          {id === 'haiku' && (
            <mesh position={[0, 0.41, 0]}>
              <boxGeometry args={[0.72, 0.12, 0.48]} />
              <meshStandardMaterial color="#fbbf24" emissive="#d97706" emissiveIntensity={0.8} />
            </mesh>
          )}
          {id === 'glm' && (
            <mesh position={[0, 0.48, 0]} rotation={[0, f * 0.05, Math.PI / 4]}>
              <boxGeometry args={[0.22, 0.22, 0.22]} />
              <meshStandardMaterial color="#34d399" emissive="#10b981" emissiveIntensity={1.1} />
            </mesh>
          )}

          {/* Halo flutuante quando em pensamento secreto (eco) */}
          {pensando && !eliminado && (
            <mesh position={[0, 0.72 + Math.sin(f * 0.18) * 0.06, 0]} rotation={[Math.PI / 2, 0, f * 0.08]}>
              <torusGeometry args={[0.42, 0.045, 8, 24]} />
              <meshStandardMaterial color="#a855f7" emissive="#38bdf8" emissiveIntensity={1.8} />
            </mesh>
          )}
        </group>
      </group>
    </group>
  );
};
