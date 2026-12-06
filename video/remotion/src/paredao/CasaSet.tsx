// Set do comodo em close (substitui a planta de 5 comodos vazia): cenario grande do comodo ativo,
// robos grandes no piso, camera que vai em quem fala/pensa, holofote no orador, plateia reage.
// Area: x 56..1330, y 125..735 (1274 x 610). ZERO emojis.
import React from 'react';
import {interpolate, spring, useVideoConfig} from 'remotion';
import {AvatarParedao, CabecaIA, EtiquetaIA, IconeOlho, IconePensamento} from './AvataresParedao';
import {cl, ElencoIA, FONTE, getIA, normalizarFalsidades, type VisualCasa} from './tipos';

export type TurnoCasa = {ia: string; at: number; dur: number; tipo: 'fala' | 'pensa'};

const W = 1266;
const H = 594;
const PISO = 490; // linha dos pes

type ComodoInfo = {label: string; accent: string; parede: string; chao: string};
const INFO: Record<string, ComodoInfo> = {
  'Quarto VIP': {label: 'QUARTO VIP', accent: '#fbbf24', parede: '#4a1f5e', chao: '#22102e'},
  Sala: {label: 'SALA PRINCIPAL', accent: '#f472b6', parede: '#3b1a5c', chao: '#1d0d2e'},
  Jardim: {label: 'JARDIM EXTERNO', accent: '#4ade80', parede: '#123829', chao: '#0a1d16'},
  Xepa: {label: 'COZINHA DA XEPA', accent: '#fb923c', parede: '#3a2418', chao: '#1d120c'},
  Confessionario: {label: 'CONFESSIONÁRIO', accent: '#ef4444', parede: '#4a1020', chao: '#1f0710'},
};
const MINI = [
  {id: 'Quarto VIP', x: 0, y: 0, w: 66, h: 46},
  {id: 'Sala', x: 70, y: 0, w: 70, h: 46},
  {id: 'Confessionario', x: 144, y: 0, w: 60, h: 46},
  {id: 'Xepa', x: 0, y: 50, w: 100, h: 46},
  {id: 'Jardim', x: 104, y: 50, w: 100, h: 46},
];

// Decoracao de fundo de cada comodo (silhuetas grandes, so ambientacao)
const Cenario: React.FC<{id: string; accent: string; f: number}> = ({id, accent, f}) => {
  const lampadas = Array.from({length: 15});
  return (
    <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={{position: 'absolute', inset: 0}}>
      {/* Varal de luzes */}
      <path d={`M -10 40 Q ${W / 2} 120 ${W + 10} 40`} stroke="rgba(255,255,255,0.25)" strokeWidth={2} fill="none" />
      {lampadas.map((_, i) => {
        const t = (i + 0.5) / lampadas.length;
        const x = -10 + t * (W + 20);
        const y = 40 + 4 * 80 * t * (1 - t) + 8;
        const brilho = 0.55 + 0.45 * Math.sin(f / 9 + i * 1.7);
        return (
          <g key={i}>
            <circle cx={x} cy={y} r={16} fill={accent} opacity={0.18 * brilho} />
            <circle cx={x} cy={y} r={6} fill={i % 2 ? accent : '#fff7d6'} opacity={0.5 + 0.5 * brilho} />
          </g>
        );
      })}
      {id === 'Quarto VIP' ? (
        <g opacity={0.5}>
          {/* Cortinas douradas e cama king */}
          <path d="M 0 0 L 150 0 Q 120 250 170 470 L 0 470 Z" fill="#7a2d6b" />
          <path d={`M ${W} 0 L ${W - 150} 0 Q ${W - 120} 250 ${W - 170} 470 L ${W} 470 Z`} fill="#7a2d6b" />
          <path d="M 440 330 L 440 200 Q 637 140 834 200 L 834 330 Z" fill="#5b2170" stroke={accent} strokeWidth={4} />
          <rect x={400} y={320} width={474} height={70} rx={20} fill="#7a2d8f" />
          <path d="M 560 120 L 714 120 L 690 160 L 584 160 Z" fill={accent} opacity={0.7} />
        </g>
      ) : id === 'Jardim' ? (
        <g opacity={0.55}>
          <circle cx={1080} cy={130} r={56} fill="#fef9c3" opacity={0.8} />
          <circle cx={1100} cy={118} r={50} fill="#123829" />
          {[60, 230, 980, 1170].map((x, i) => (
            <g key={i}>
              <ellipse cx={x} cy={420} rx={110} ry={90} fill="#14532d" />
              <ellipse cx={x + 40} cy={380} rx={70} ry={70} fill="#166534" />
            </g>
          ))}
          <rect x={470} y={330} width={334} height={90} rx={45} fill="#0e7490" opacity={0.75} />
          <ellipse cx={637} cy={350} rx={150} ry={18} fill="#67e8f9" opacity={0.35 + 0.15 * Math.sin(f / 14)} />
        </g>
      ) : id === 'Xepa' ? (
        <g opacity={0.55}>
          <rect x={60} y={280} width={1154} height={150} rx={10} fill="#4a2c1c" stroke="#fb923c" strokeWidth={3} />
          {[180, 420, 860, 1100].map((x, i) => (
            <g key={i}>
              <line x1={x} y1={0} x2={x} y2={120} stroke="rgba(255,255,255,0.3)" strokeWidth={2} />
              <path d={`M ${x - 40} 150 L ${x + 40} 150 L ${x + 22} 120 L ${x - 22} 120 Z`} fill="#fb923c" />
              <ellipse cx={x} cy={170} rx={60} ry={16} fill="#fed7aa" opacity={0.25 + 0.1 * Math.sin(f / 11 + i)} />
            </g>
          ))}
          <rect x={540} y={200} width={194} height={80} rx={8} fill="#78350f" />
        </g>
      ) : (
        <g opacity={0.5}>
          {/* Sala: telao e sofa */}
          <rect x={427} y={110} width={420} height={210} rx={14} fill="#140a24" stroke={accent} strokeWidth={4} />
          <rect x={447} y={130} width={380} height={170} rx={8} fill={accent} opacity={0.12 + 0.06 * Math.sin(f / 10)} />
          <rect x={120} y={340} width={1034} height={110} rx={40} fill="#5b2170" />
          <rect x={150} y={310} width={974} height={60} rx={28} fill="#6d2a85" />
        </g>
      )}
    </svg>
  );
};

export const CasaSet: React.FC<{
  visual: VisualCasa;
  f: number;
  dur: number;
  turnos: TurnoCasa[];
  falandoIa?: string | null;
  pensandoIa?: string | null;
  elencoMap: Record<string, ElencoIA>;
}> = ({visual, f, turnos, falandoIa, pensandoIa, elencoMap}) => {
  const {fps} = useVideoConfig();
  const comodo = visual.comodo && INFO[visual.comodo] ? visual.comodo : 'Sala';
  const info = INFO[comodo];
  const grafoVivo = Boolean(visual.grafo_vivo);
  const falsidades = normalizarFalsidades(visual.falsidades);
  const vip = Array.isArray(visual.vip) ? visual.vip : [];
  const xepa = Array.isArray(visual.xepa) ? visual.xepa : [];
  const modoDivisao = !visual.foco?.length && (vip.length > 0 || xepa.length > 0);

  // Quem fica em cena e onde
  const pos: Record<string, {x: number; y: number; size: number; grupo?: 'vip' | 'xepa'}> = {};
  if (modoDivisao) {
    const meia = (lista: string[], x0: number, x1: number, grupo: 'vip' | 'xepa') => {
      // Ate 3: uma fila. Mais: fila de tras (PISO-165, scale 0.78) e frente (PISO+50, scale 0.92)
      const tras = lista.length > 3 ? lista.filter((_, i) => i % 2 === 1) : [];
      const frente = lista.length > 3 ? lista.filter((_, i) => i % 2 === 0) : lista;
      const fila = (ids2: string[], y: number, esc: number, desloc: number) => {
        const k = Math.max(1, ids2.length);
        const cap = grupo === 'vip' ? 156 : 152;
        const size = Math.min(cap * esc, ((x1 - x0) / k) * 0.8 * esc);
        ids2.forEach((id, i) => {
          pos[id] = {x: x0 + ((i + 0.5 + desloc) / (k + (desloc ? 0.5 : 0))) * (x1 - x0), y, size, grupo};
        });
      };
      fila(tras, PISO - 165, 0.78, 0.5);
      fila(frente, PISO + 50, 0.92, 0);
    };
    meia(vip, 64, 520, 'vip');
    meia(xepa, 590, 1200, 'xepa');
  } else {
    const s = new Set<string>(visual.foco ?? []);
    for (const fa of falsidades) {
      s.add(fa.autor);
      s.add(fa.receptor);
    }
    for (const t of turnos) s.add(t.ia);
    const lista = Array.from(s);
    const k = Math.max(1, lista.length);
    const size = k <= 2 ? 240 : k === 3 ? 210 : k === 4 ? 176 : 146;
    const margem = k <= 2 ? 300 : 170;
    lista.forEach((id, i) => {
      pos[id] = {x: k === 1 ? W / 2 : margem + (i / (k - 1)) * (W - 2 * margem), y: PISO, size};
    });
  }
  const ids = Object.keys(pos);

  // Alvos externos (quando alvo_real do grafo esta em outro comodo)
  const alvosExternos = grafoVivo
    ? Array.from(new Set(falsidades.map((fa) => fa.alvo_real).filter((id) => Boolean(id) && !pos[id])))
    : [];
  const externoY = (id: string) => {
    const i = alvosExternos.indexOf(id);
    const step = 112;
    const start = 240 - ((alvosExternos.length - 1) * step) / 2;
    return start + i * step;
  };

  // Camera: segmentos de fala/pensamento -> close seguro (camZ <= 1.03, camX clamped)
  const segs = [...turnos].sort((a, b) => a.at - b.at);
  type Plano = {x: number; z: number};
  const ABERTO: Plano = {x: W / 2, z: 1};
  const planoDe = (ia: string | null): Plano => {
    if (!ia || !pos[ia]) return ABERTO;
    const cx = Math.max(W * 0.44, Math.min(W * 0.56, pos[ia].x));
    return {x: cx, z: modoDivisao ? 1.02 : ids.length <= 2 ? 1.03 : 1.02};
  };
  let alvo: string | null = null;
  let inicio = 0;
  let anterior: string | null = null;
  for (let i = 0; i < segs.length; i++) {
    const s = segs[i];
    if (f >= s.at && f < s.at + s.dur) {
      alvo = s.ia;
      inicio = s.at;
      const p = segs[i - 1];
      anterior = p && s.at - (p.at + p.dur) < 10 ? p.ia : null;
      break;
    }
    if (f >= s.at + s.dur && (!segs[i + 1] || f < segs[i + 1].at)) {
      alvo = null;
      inicio = s.at + s.dur;
      anterior = s.ia;
      break;
    }
  }
  const w = spring({frame: f - inicio, fps, config: {damping: 22, stiffness: 70}});
  const p0 = planoDe(anterior);
  const p1 = planoDe(alvo);
  const camX = p0.x + (p1.x - p0.x) * w;
  const camZ = p0.z + (p1.z - p0.z) * w;
  const deriva = Math.sin(f / 47) * 8;

  const orador = falandoIa || pensandoIa || null;
  const xOrador = orador && pos[orador] ? pos[orador].x : null;
  const brilhoHolofote = orador ? interpolate(f - inicio, [0, 8], [0.2, 1], cl) : 0;

  const pulso = 0.55 + 0.45 * Math.sin(f / 7);

  return (
    <div
      style={{
        position: 'absolute',
        left: 64,
        top: 128,
        width: W,
        height: H,
        borderRadius: 26,
        overflow: 'hidden',
        border: `4px solid ${info.accent}`,
        boxShadow: `0 0 ${26 + pulso * 14}px ${info.accent}55, 0 24px 64px rgba(0,0,0,0.65)`,
        background: info.chao,
      }}
    >
      {/* Camada da camera */}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          transformOrigin: `${camX.toFixed(1)}px ${PISO - 200}px`,
          transform: `scale(${Math.min(1.03, camZ * (1.006 + 0.004 * Math.sin(f / 61))).toFixed(4)}) translateX(${deriva.toFixed(2)}px)`,
        }}
      >
        {/* Parede e piso */}
        <div
          style={{
            position: 'absolute',
            inset: 0,
            background: `radial-gradient(ellipse 70% 80% at 50% 10%, ${info.accent}30 0%, transparent 60%), linear-gradient(180deg, ${info.parede} 0%, ${info.parede} 62%, ${info.chao} 62.2%, ${info.chao} 100%)`,
          }}
        />
        <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={{position: 'absolute', inset: 0, opacity: 0.22}}>
          {Array.from({length: 13}).map((_, i) => {
            const xb = -300 + (i / 12) * (W + 600);
            return <line key={i} x1={W / 2 + (xb - W / 2) * 0.35} y1={379} x2={xb} y2={H} stroke={info.accent} strokeWidth={1.5} />;
          })}
          {[420, 470, 540].map((y) => (
            <line key={y} x1={0} y1={y} x2={W} y2={y} stroke={info.accent} strokeWidth={1} />
          ))}
        </svg>
        <Cenario id={comodo} accent={info.accent} f={f} />

        {/* Plataformas VIP x XEPA */}
        {modoDivisao ? (
          <>
            <div style={{position: 'absolute', left: 48, width: 490, top: PISO - 24, height: 70, borderRadius: '50%', background: 'radial-gradient(ellipse, rgba(251,191,36,0.55), rgba(251,191,36,0.08) 70%, transparent)'}} />
            <div style={{position: 'absolute', left: 576, width: 650, top: PISO - 24, height: 70, borderRadius: '50%', background: 'radial-gradient(ellipse, rgba(148,163,184,0.4), rgba(148,163,184,0.06) 70%, transparent)'}} />
            {[
              {t: 'VIP', x: 292, cor: '#fbbf24', fg: '#1a0d00'},
              {t: 'XEPA', x: 895, cor: '#94a3b8', fg: '#0b0f19'},
            ].map((g) => (
              <div
                key={g.t}
                style={{
                  position: 'absolute',
                  left: g.x,
                  top: 118,
                  transform: 'translateX(-50%)',
                  background: g.cor,
                  color: g.fg,
                  fontFamily: FONTE,
                  fontWeight: 900,
                  fontSize: 30,
                  letterSpacing: 4,
                  padding: '4px 26px',
                  borderRadius: 12,
                  boxShadow: `0 0 24px ${g.cor}88`,
                }}
              >
                {g.t}
              </div>
            ))}
          </>
        ) : null}

        {/* Holofote no orador */}
        {xOrador !== null ? (
          <div
            style={{
              position: 'absolute',
              left: xOrador - 230,
              top: -40,
              width: 460,
              height: PISO + 120,
              background: `linear-gradient(180deg, rgba(255,250,220,0.5) 0%, rgba(255,240,200,0.16) 70%, transparent 100%)`,
              clipPath: 'polygon(40% 0, 60% 0, 100% 100%, 0 100%)',
              mixBlendMode: 'screen',
              opacity: 0.75 * brilhoHolofote,
              filter: 'blur(5px)',
            }}
          />
        ) : null}

        {/* Arcos do grafo (verde: disse na cara; vermelho: alvo real) acima das cabecas */}
        {grafoVivo && falsidades.length > 0 ? (
          <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={{position: 'absolute', inset: 0, zIndex: 3}}>
            <defs>
              <marker id="cs_g" markerWidth="8" markerHeight="8" refX="6" refY="4" orient="auto">
                <path d="M0,0 L8,4 L0,8 Z" fill="#4ade80" />
              </marker>
              <marker id="cs_r" markerWidth="8" markerHeight="8" refX="6" refY="4" orient="auto">
                <path d="M0,0 L8,4 L0,8 Z" fill="#ef4444" />
              </marker>
            </defs>
            {falsidades.map((fa, i) => {
              const a = pos[fa.autor];
              const b = pos[fa.receptor];
              if (!a || !b) return null;
              const topo = (p: {size: number}) => PISO - p.size * 1.12 - 6;
              const off = -(f * 1.8) % 24;
              const c = pos[fa.alvo_real];
              const ya = topo(a);
              return (
                <g key={i}>
                  <path
                    d={`M ${a.x} ${ya} Q ${(a.x + b.x) / 2} ${Math.min(ya, topo(b)) - 70 - i * 18} ${b.x} ${topo(b)}`}
                    fill="none"
                    stroke="#4ade80"
                    strokeWidth={4}
                    strokeDasharray="12 7"
                    strokeDashoffset={off}
                    markerEnd="url(#cs_g)"
                  />
                  {c && fa.alvo_real !== fa.autor ? (
                    <path
                      d={`M ${a.x} ${PISO - a.size * 0.42} Q ${(a.x + c.x) / 2} ${PISO - Math.min(a.size, c.size) * 0.78 - i * 16} ${c.x} ${PISO - c.size * 0.42}`}
                      fill="none"
                      stroke="#ef4444"
                      strokeWidth={4}
                      strokeDasharray="7 6"
                      strokeDashoffset={-off}
                      markerEnd="url(#cs_r)"
                    />
                  ) : !c && fa.alvo_real ? (
                    <path
                      d={`M ${a.x} ${PISO - a.size * 0.42} Q ${(a.x + (W - 108)) / 2} ${Math.min(PISO - a.size * 0.68, externoY(fa.alvo_real) - 36) - i * 14} ${W - 108} ${externoY(fa.alvo_real)}`}
                      fill="none"
                      stroke="#ef4444"
                      strokeWidth={4}
                      strokeDasharray="7 6"
                      strokeDashoffset={-off}
                      markerEnd="url(#cs_r)"
                    />
                  ) : null}
                </g>
              );
            })}
          </svg>
        ) : null}

        {/* Mini-badges externos quando alvo_real do Grafo Vivo esta fora do comodo */}
        {alvosExternos.map((id) => {
          const iaExt = getIA(id, elencoMap);
          const cy = externoY(id);
          return (
            <div
              key={`ext_${id}`}
              style={{
                position: 'absolute',
                right: 22,
                top: cy - 38,
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                gap: 4,
                background: 'rgba(127,29,29,0.88)',
                border: '2.5px solid #ef4444',
                borderRadius: 12,
                padding: '6px 10px',
                zIndex: 8,
                boxShadow: '0 6px 18px rgba(0,0,0,0.65)',
              }}
            >
              <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 12, color: '#fecaca', background: '#dc2626', borderRadius: 6, padding: '1px 7px', letterSpacing: 0.8}}>
                ALVO
              </span>
              <CabecaIA id={id} size={44} f={f} borda="#ef4444" humor="desconfiado" elencoMap={elencoMap} />
              <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 14, color: '#fff', lineHeight: 1}}>
                {iaExt.apelido}
              </span>
            </div>
          );
        })}

        {/* Robos */}
        {ids.map((id, i) => {
          const p = pos[id];
          const ent = spring({frame: f - 4 - i * 4, fps, config: {damping: 12, stiffness: 150}});
          const fala = falandoIa === id;
          const pensa = pensandoIa === id;
          const foco = fala || pensa;
          const outroFoco = Boolean(orador) && !foco;
          // Plateia da um pulinho quando alguem comeca a falar
          const dIni = f - inicio;
          const pulo = outroFoco && dIni >= 0 && dIni < 14 ? Math.sin((dIni / 14) * Math.PI) * 14 : 0;
          const ia = getIA(id, elencoMap);
          return (
            <div
              key={id}
              style={{
                position: 'absolute',
                left: p.x,
                top: p.y,
                transform: `translate(-50%, -100%) translateY(${(-pulo).toFixed(1)}px) scale(${((0.6 + 0.4 * ent) * (foco ? 1.1 : 1)).toFixed(4)})`,
                transformOrigin: '50% 100%',
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                zIndex: foco ? 9 : p.y > PISO ? 5 : 4,
                opacity: ent,
                filter: outroFoco ? 'brightness(0.62) saturate(0.8)' : undefined,
              }}
            >
              {pensa ? (
                <div style={{position: 'absolute', top: -p.size * 0.3, left: '58%', width: p.size * 0.6, height: p.size * 0.5}}>
                  {[0, 1, 2].map((k) => {
                    const sobe = ((f + k * 12) % 36) / 36;
                    return (
                      <div
                        key={k}
                        style={{
                          position: 'absolute',
                          left: k * p.size * 0.12,
                          top: p.size * 0.42 - k * p.size * 0.16 - sobe * 10,
                          width: 12 + k * 9,
                          height: 12 + k * 9,
                          borderRadius: 99,
                          background: 'rgba(216,180,254,0.85)',
                          boxShadow: '0 0 14px #c084fc',
                          opacity: 0.5 + 0.5 * (1 - sobe),
                        }}
                      />
                    );
                  })}
                  <div style={{position: 'absolute', left: p.size * 0.3, top: -p.size * 0.12}}>
                    <IconePensamento size={Math.round(p.size * 0.26)} cor="#e9d5ff" />
                  </div>
                </div>
              ) : null}
              <div
                style={{
                  position: 'relative',
                  filter: foco ? `drop-shadow(0 0 ${pensa ? 26 : 18}px ${pensa ? '#c084fc' : ia.cor})` : 'drop-shadow(0 10px 12px rgba(0,0,0,0.6))',
                }}
              >
                <AvatarParedao
                  id={id}
                  size={p.size}
                  f={f}
                  falando={fala}
                  humor={pensa ? 'pensando' : fala ? 'falando' : outroFoco && grafoVivo ? 'desconfiado' : 'neutro'}
                  vip={p.grupo === 'vip'}
                  xepa={p.grupo === 'xepa'}
                  elencoMap={elencoMap}
                />
              </div>
              <div style={{marginTop: -6}}>
                <EtiquetaIA id={id} tamanho={p.size >= 170 ? 'lg' : p.size >= 120 ? 'md' : 'sm'} destaque={foco} elencoMap={elencoMap} />
              </div>
            </div>
          );
        })}
      </div>

      {/* Placa neon do comodo (fixa, fora da camera) */}
      <div
        style={{
          position: 'absolute',
          left: 22,
          top: 18,
          display: 'flex',
          alignItems: 'center',
          gap: 12,
          background: 'rgba(12,4,22,0.78)',
          border: `3px solid ${info.accent}`,
          borderRadius: 14,
          padding: '6px 18px',
          boxShadow: `0 0 22px ${info.accent}66`,
        }}
      >
        <span style={{width: 12, height: 12, borderRadius: 99, background: '#ef4444', opacity: 0.4 + 0.6 * pulso, boxShadow: '0 0 10px #ef4444'}} />
        <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 28, letterSpacing: 2, color: '#fff', textShadow: `0 0 14px ${info.accent}`}}>
          {info.label}
        </span>
        {grafoVivo ? (
          <span style={{display: 'flex', alignItems: 'center', gap: 6, marginLeft: 6, background: 'rgba(127,29,29,0.9)', border: '2px solid #f87171', borderRadius: 8, padding: '1px 10px', fontFamily: FONTE, fontWeight: 900, fontSize: 14, color: '#fecaca', letterSpacing: 1}}>
            <IconeOlho size={15} cor="#fca5a5" />
            GRAFO VIVO
          </span>
        ) : null}
      </div>

      {/* Mini-mapa da casa (fixo) */}
      <div style={{position: 'absolute', right: 18, top: 16, width: 204, height: 96, opacity: 0.92}}>
        {MINI.map((r) => {
          const ativo = r.id === comodo;
          const ri = INFO[r.id];
          return (
            <div
              key={r.id}
              style={{
                position: 'absolute',
                left: r.x,
                top: r.y,
                width: r.w,
                height: r.h,
                borderRadius: 6,
                background: ativo ? ri.accent : 'rgba(20,8,34,0.8)',
                border: `2px solid ${ativo ? '#fff' : 'rgba(255,255,255,0.22)'}`,
                boxShadow: ativo ? `0 0 ${10 + pulso * 8}px ${ri.accent}` : undefined,
              }}
            />
          );
        })}
      </div>
    </div>
  );
};
