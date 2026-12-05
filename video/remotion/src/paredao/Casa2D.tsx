// Cenario 1: Planta 2D/2.5D da Casa do Paredao (5 comodos) + Painel lateral Grafo da Falsidade / VIP-Xepa.
// Safe Zones (direcao_visual_r2.md):
// - Planta 5 comodos: x: 56..1330, y: 125..735
// - Painel Grafo / VIP-Xepa: topo direito x: 1355..1864, y: 125..470
// - Safe Zone inferior direita (LIVRE para MemeSafe & Selo): x: 1355..1864, y: 485..730
// - Z4 Balao baixo (LIVRE): y: 745..1015
// ZERO emojis.
import React from 'react';
import {AbsoluteFill, interpolate, spring, useVideoConfig} from 'remotion';
import {AvatarParedao, CabecaIA, EtiquetaIA, IconeAlvo, IconeCoroa, IconeMala, IconeOlho} from './AvataresParedao';
import {
  cl,
  CONTORNO,
  ElencoIA,
  FONTE,
  FONTE_MONO,
  getIA,
  normalizarFalsidades,
  PAINEL,
  type VisualCasa,
} from './tipos';

type RoomDef = {
  id: string;
  label: string;
  x: number;
  y: number;
  w: number;
  h: number;
  accent: string;
  bg: string;
};

const COMODOS: RoomDef[] = [
  {id: 'Quarto VIP', label: 'QUARTO VIP', x: 0, y: 0, w: 420, h: 296, accent: '#fbbf24', bg: 'linear-gradient(155deg, #2b1d3f, #151029)'},
  {id: 'Sala', label: 'SALA PRINCIPAL', x: 432, y: 0, w: 444, h: 296, accent: '#38bdf8', bg: 'linear-gradient(155deg, #162442, #0d152a)'},
  {id: 'Confessionario', label: 'CONFESSIONARIO', x: 888, y: 0, w: 386, h: 296, accent: '#ef4444', bg: 'linear-gradient(155deg, #3b1320, #1a0910)'},
  {id: 'Xepa', label: 'COZINHA · XEPA', x: 0, y: 310, w: 628, h: 300, accent: '#94a3b8', bg: 'linear-gradient(155deg, #1d2633, #10161f)'},
  {id: 'Jardim', label: 'JARDIM EXTERNO', x: 642, y: 310, w: 632, h: 300, accent: '#22c55e', bg: 'linear-gradient(155deg, #0e2e24, #071914)'},
];

// Decoracao arquitetonica leve em SVG para cada comodo
const MobiliaComodo: React.FC<{id: string}> = ({id}) => {
  if (id === 'Quarto VIP') {
    return (
      <svg width="100%" height="100%" viewBox="0 0 420 296" style={{position: 'absolute', inset: 0, opacity: 0.35, pointerEvents: 'none'}}>
        <rect x={24} y={56} width={118} height={74} rx={12} fill="#581c87" stroke="#fbbf24" strokeWidth={2.5} />
        <rect x={34} y={64} width={44} height={22} rx={6} fill="#fef08a" />
        <rect x={86} y={64} width={44} height={22} rx={6} fill="#fef08a" />
        <circle cx={366} cy={78} r={26} fill="none" stroke="#fbbf24" strokeWidth={2} strokeDasharray="6 4" />
        <rect x={28} y={226} width={364} height={46} rx={14} fill="rgba(251,191,36,0.12)" stroke="#fbbf24" strokeWidth={1.5} />
      </svg>
    );
  }
  if (id === 'Sala') {
    return (
      <svg width="100%" height="100%" viewBox="0 0 444 296" style={{position: 'absolute', inset: 0, opacity: 0.32, pointerEvents: 'none'}}>
        <rect x={110} y={48} width={224} height={14} rx={4} fill="#38bdf8" />
        <rect x={68} y={190} width={308} height={68} rx={18} fill="#1e3a5f" stroke="#7dd3fc" strokeWidth={2.5} />
        <rect x={148} y={118} width={148} height={48} rx={12} fill="rgba(56,189,248,0.16)" stroke="#38bdf8" strokeWidth={2} />
      </svg>
    );
  }
  if (id === 'Confessionario') {
    return (
      <svg width="100%" height="100%" viewBox="0 0 386 296" style={{position: 'absolute', inset: 0, opacity: 0.36, pointerEvents: 'none'}}>
        <circle cx={193} cy={160} r={76} fill="rgba(239,68,68,0.14)" stroke="#ef4444" strokeWidth={2.5} strokeDasharray="8 6" />
        <rect x={138} y={120} width={110} height={84} rx={22} fill="#7f1d1d" stroke="#fca5a5" strokeWidth={2.5} />
      </svg>
    );
  }
  if (id === 'Xepa') {
    return (
      <svg width="100%" height="100%" viewBox="0 0 628 300" style={{position: 'absolute', inset: 0, opacity: 0.3, pointerEvents: 'none'}}>
        <rect x={36} y={62} width={180} height={54} rx={8} fill="#334155" stroke="#94a3b8" strokeWidth={2} />
        <rect x={390} y={76} width={196} height={86} rx={12} fill="#1e293b" stroke="#64748b" strokeWidth={2.5} />
        {[0, 1, 2, 3].map((k) => (
          <circle key={k} cx={418 + k * 46} cy={62} r={10} fill="#475569" />
        ))}
      </svg>
    );
  }
  return (
    <svg width="100%" height="100%" viewBox="0 0 632 300" style={{position: 'absolute', inset: 0, opacity: 0.34, pointerEvents: 'none'}}>
      <rect x={36} y={176} width={220} height={96} rx={26} fill="#0c4a6e" stroke="#38bdf8" strokeWidth={3} />
      <path d="M56 210 Q110 198 164 210 T236 210" stroke="#7dd3fc" strokeWidth={2.5} fill="none" />
      <circle cx={545} cy={92} r={34} fill="#14532d" stroke="#4ade80" strokeWidth={2} />
      <circle cx={506} cy={126} r={24} fill="#166534" stroke="#4ade80" strokeWidth={2} />
      <rect x={338} y={214} width={186} height={36} rx={10} fill="#365314" stroke="#84cc16" strokeWidth={2} />
    </svg>
  );
};

export const Casa2D: React.FC<{
  visual: VisualCasa;
  f: number;
  dur: number;
  falandoIa?: string | null;
  pensandoIa?: string | null;
  elencoMap: Record<string, ElencoIA>;
}> = ({visual, f, dur, falandoIa, pensandoIa, elencoMap}) => {
  const {fps} = useVideoConfig();
  const comodoAtivo = visual.comodo || 'Sala';
  const grafoVivo = Boolean(visual.grafo_vivo);
  const falsidades = normalizarFalsidades(visual.falsidades);
  const vip = Array.isArray(visual.vip) ? visual.vip : [];
  const xepa = Array.isArray(visual.xepa) ? visual.xepa : [];

  // Participantes em destaque no comodo ativo
  const focoLista = React.useMemo(() => {
    const s = new Set<string>();
    if (Array.isArray(visual.foco)) {
      for (const id of visual.foco) s.add(id);
    }
    for (const fa of falsidades) {
      s.add(fa.autor);
      s.add(fa.receptor);
    }
    if (!s.size && comodoAtivo === 'Sala') {
      for (const id of [...vip, ...xepa].slice(0, 6)) s.add(id);
    }
    if (falandoIa && !s.has(falandoIa)) s.add(falandoIa);
    if (pensandoIa && !s.has(pensandoIa)) s.add(pensandoIa);
    return Array.from(s);
  }, [visual.foco, falsidades, comodoAtivo, vip, xepa, falandoIa, pensandoIa]);

  const activeRoom = COMODOS.find((r) => r.id === comodoAtivo) ?? COMODOS[1];
  const pulso = 0.55 + 0.45 * Math.sin(f / 7);

  // Calcula posicoes dos avatares dentro do comodo ativo (para desenhar arcos do grafo sobre a planta!)
  const posAvataresAtivo: Record<string, {x: number; y: number}> = {};
  const nFoco = Math.max(1, focoLista.length);
  focoLista.forEach((id, idx) => {
    const cols = nFoco <= 3 ? nFoco : Math.ceil(nFoco / 2);
    const rows = Math.ceil(nFoco / cols);
    const col = idx % cols;
    const row = Math.floor(idx / cols);
    const px = activeRoom.x + ((col + 1) / (cols + 1)) * activeRoom.w;
    const py = activeRoom.y + 52 + ((row + 0.58) / rows) * (activeRoom.h - 68);
    posAvataresAtivo[id] = {x: px, y: py};
  });

  // Ocupacao secundaria de VIP/Xepa quando estamos na Sala mostrando a divisao
  const ocupacaoSecundaria = (roomId: string): string[] => {
    if (roomId === comodoAtivo) return [];
    if (roomId === 'Quarto VIP' && vip.length) return vip;
    if (roomId === 'Xepa' && xepa.length) return xepa;
    return [];
  };

  return (
    <AbsoluteFill style={{background: 'radial-gradient(ellipse at 35% 30%, #14203b 0%, #060a18 75%)'}}>
      {/* Grade arquitetonica sutil no fundo */}
      <AbsoluteFill
        style={{
          backgroundImage:
            'linear-gradient(rgba(56,189,248,0.045) 1px, transparent 1px), linear-gradient(90deg, rgba(56,189,248,0.045) 1px, transparent 1px)',
          backgroundSize: '48px 48px',
          pointerEvents: 'none',
        }}
      />

      {/* PLANTA DOS 5 COMODOS — rigorosamente em x: 56..1330, y: 125..735 */}
      <div
        style={{
          position: 'absolute',
          left: 56,
          top: 125,
          width: 1274,
          height: 610,
          borderRadius: 22,
          padding: 0,
          boxShadow: '0 24px 64px rgba(0,0,0,0.65)',
          // Camera aproxima do comodo ativo (zoom lento + leve balanco) para a acao ocupar a tela
          transformOrigin: `${activeRoom.x + activeRoom.w / 2}px ${activeRoom.y + activeRoom.h / 2}px`,
          transform: `scale(${(1 + (grafoVivo ? 0.38 : 0.05) * spring({frame: f - 4, fps, config: {damping: 30, stiffness: 40}})).toFixed(4)}) translate(${(Math.sin(f / 50) * 6).toFixed(2)}px, ${(Math.cos(f / 63) * 4).toFixed(2)}px)`,
        }}
      >
        {COMODOS.map((room) => {
          const ativo = room.id === comodoAtivo;
          const extras = ocupacaoSecundaria(room.id);
          return (
            <div
              key={room.id}
              style={{
                position: 'absolute',
                left: room.x,
                top: room.y,
                width: room.w,
                height: room.h,
                borderRadius: 18,
                background: room.bg,
                border: ativo ? `4px solid ${room.accent}` : '2px solid rgba(148,163,184,0.22)',
                boxShadow: ativo
                  ? `0 0 ${28 + pulso * 16}px ${room.accent}55, inset 0 0 42px ${room.accent}22`
                  : 'inset 0 0 24px rgba(0,0,0,0.5)',
                opacity: ativo ? 1 : 0.56,
                overflow: 'hidden',
              }}
            >
              <MobiliaComodo id={room.id} />

              {/* Tag do comodo */}
              <div
                style={{
                  position: 'absolute',
                  left: 14,
                  top: 10,
                  display: 'inline-flex',
                  alignItems: 'center',
                  gap: 7,
                  background: ativo ? room.accent : 'rgba(15,23,42,0.84)',
                  color: ativo ? '#070b14' : '#cbd5e1',
                  borderRadius: 8,
                  padding: '3px 12px',
                  fontFamily: FONTE,
                  fontWeight: 900,
                  fontSize: 15,
                  letterSpacing: 1.4,
                  zIndex: 4,
                }}
              >
                {ativo ? (
                  <span style={{width: 8, height: 8, borderRadius: 99, background: '#070b14', opacity: 0.4 + 0.6 * pulso}} />
                ) : null}
                <span>{room.label}</span>
              </div>

              {ativo && grafoVivo ? (
                <div
                  style={{
                    position: 'absolute',
                    right: 12,
                    top: 10,
                    display: 'inline-flex',
                    alignItems: 'center',
                    gap: 6,
                    background: 'rgba(127,29,29,0.9)',
                    border: '2px solid #f87171',
                    borderRadius: 8,
                    padding: '2px 10px',
                    fontFamily: FONTE,
                    fontWeight: 900,
                    fontSize: 13,
                    color: '#fecaca',
                    letterSpacing: 1,
                    zIndex: 4,
                  }}
                >
                  <IconeOlho size={15} cor="#fca5a5" />
                  <span>GRAFO VIVO</span>
                </div>
              ) : null}

              {/* Mini-ocupantes nos comodos secundarios (ex.: VIP / Xepa) */}
              {extras.length > 0 ? (
                <div
                  style={{
                    position: 'absolute',
                    left: 16,
                    right: 16,
                    bottom: 18,
                    top: 52,
                    display: 'flex',
                    flexWrap: 'wrap',
                    alignItems: 'center',
                    justifyContent: 'center',
                    gap: 10,
                  }}
                >
                  {extras.map((id) => (
                    <div key={id} style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 3}}>
                      <CabecaIA id={id} size={52} f={f} elencoMap={elencoMap} />
                      <span style={{fontFamily: FONTE, fontWeight: 800, fontSize: 13, color: '#e2e8f0'}}>
                        {getIA(id, elencoMap).apelido}
                      </span>
                    </div>
                  ))}
                </div>
              ) : null}
            </div>
          );
        })}

        {/* Arcos animados do Grafo da Falsidade sobre os avatares do comodo ativo */}
        {grafoVivo && falsidades.length > 0 ? (
          <svg
            width={1274}
            height={610}
            viewBox="0 0 1274 610"
            style={{position: 'absolute', inset: 0, pointerEvents: 'none', zIndex: 5}}
          >
            <defs>
              <marker id="arrowGreen" markerWidth="8" markerHeight="8" refX="6" refY="4" orient="auto">
                <path d="M0,0 L8,4 L0,8 Z" fill="#4ade80" />
              </marker>
              <marker id="arrowRed" markerWidth="8" markerHeight="8" refX="6" refY="4" orient="auto">
                <path d="M0,0 L8,4 L0,8 Z" fill="#ef4444" />
              </marker>
            </defs>
            {falsidades.map((fa, idx) => {
              const p1 = posAvataresAtivo[fa.autor];
              const p2 = posAvataresAtivo[fa.receptor];
              if (!p1 || !p2) return null;
              const mx = (p1.x + p2.x) / 2;
              const my = (p1.y + p2.y) / 2 - 48 - idx * 14;
              const dashOffset = -(f * 1.8) % 24;
              const pAlvo = posAvataresAtivo[fa.alvo_real];
              return (
                <g key={`${fa.autor}-${fa.receptor}-${idx}`}>
                  {/* Linha verde: o que jurou na cara */}
                  <path
                    d={`M ${p1.x} ${p1.y - 18} Q ${mx} ${my} ${p2.x} ${p2.y - 18}`}
                    fill="none"
                    stroke="#4ade80"
                    strokeWidth={3.5}
                    strokeDasharray="10 6"
                    strokeDashoffset={dashOffset}
                    markerEnd="url(#arrowGreen)"
                    opacity={0.9}
                  />
                  {/* Linha vermelha: alvo real se tambem estiver no comodo */}
                  {pAlvo && fa.alvo_real !== fa.autor ? (
                    <path
                      d={`M ${p1.x} ${p1.y + 18} Q ${mx} ${(p1.y + pAlvo.y) / 2 + 52} ${pAlvo.x} ${pAlvo.y + 18}`}
                      fill="none"
                      stroke="#ef4444"
                      strokeWidth={3.5}
                      strokeDasharray="6 5"
                      strokeDashoffset={-dashOffset}
                      markerEnd="url(#arrowRed)"
                      opacity={0.85}
                    />
                  ) : null}
                </g>
              );
            })}
          </svg>
        ) : null}

        {/* Avatares no comodo ativo */}
        {focoLista.map((id, idx) => {
          const p = posAvataresAtivo[id];
          if (!p) return null;
          const e = spring({frame: f - idx * 3, fps, config: {damping: 13, stiffness: 165}});
          const fala = falandoIa === id;
          const pensa = pensandoIa === id;
          const ehVip = vip.includes(id);
          const ehXepa = xepa.includes(id);
          const avatarSize = focoLista.length <= 2 ? 128 : focoLista.length <= 4 ? 106 : 86;
          return (
            <div
              key={id}
              style={{
                position: 'absolute',
                left: p.x,
                top: p.y,
                transform: `translate(-50%, -50%) scale(${(0.75 + 0.25 * e) * (fala ? 1.09 : 1)})`,
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                gap: 4,
                zIndex: fala ? 12 : 8,
              }}
            >
              <AvatarParedao
                id={id}
                size={avatarSize}
                f={f}
                falando={fala}
                humor={pensa ? 'pensando' : fala ? 'falando' : grafoVivo ? 'desconfiado' : 'neutro'}
                vip={ehVip}
                xepa={ehXepa}
                elencoMap={elencoMap}
              />
              <EtiquetaIA id={id} tamanho={focoLista.length > 4 ? 'sm' : 'md'} destaque={fala || pensa} elencoMap={elencoMap} />
            </div>
          );
        })}
      </div>

      {/* PAINEL LATERAL TOPO DIREITO — rigorosamente em x: 1355..1864, y: 125..470 */}
      <div
        style={{
          position: 'absolute',
          left: 1355,
          top: 125,
          width: 509,
          height: 345,
          ...PAINEL,
          border: `3.5px solid ${grafoVivo ? '#ef4444' : '#fbbf24'}`,
          padding: '14px 18px',
          boxSizing: 'border-box',
          display: 'flex',
          flexDirection: 'column',
          gap: 10,
          overflow: 'hidden',
        }}
      >
        {grafoVivo ? (
          <>
            <div style={{display: 'flex', alignItems: 'center', justifyContent: 'space-between', borderBottom: '2px solid rgba(255,255,255,0.12)', paddingBottom: 8}}>
              <div style={{display: 'flex', alignItems: 'center', gap: 9}}>
                <IconeAlvo size={22} cor="#ef4444" />
                <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 21, color: '#fecaca', letterSpacing: 1}}>
                  GRAFO DA FALSIDADE
                </span>
              </div>
              <span style={{fontFamily: FONTE_MONO, fontWeight: 700, fontSize: 13, color: '#f87171', background: 'rgba(239,68,68,0.16)', borderRadius: 6, padding: '2px 8px'}}>
                {comodoAtivo.toUpperCase()}
              </span>
            </div>

            <div style={{display: 'flex', gap: 14, fontFamily: FONTE, fontWeight: 800, fontSize: 12, letterSpacing: 0.8}}>
              <span style={{color: '#4ade80'}}>--- DISSE NA CARA</span>
              <span style={{color: '#f87171'}}>--- ALVO REAL SECRETO</span>
            </div>

            <div style={{display: 'flex', flexDirection: 'column', gap: 9, flex: 1, justifyContent: 'center'}}>
              {falsidades.slice(0, 3).map((fa, i) => {
                const ent = spring({frame: f - 6 - i * 8, fps, config: {damping: 14, stiffness: 150}});
                const autor = getIA(fa.autor, elencoMap);
                const rec = getIA(fa.receptor, elencoMap);
                const alvo = getIA(fa.alvo_real, elencoMap);
                const mentiuNaCara = fa.alvo_real === fa.receptor;
                return (
                  <div
                    key={`${fa.autor}_${fa.receptor}_${i}`}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'space-between',
                      gap: 8,
                      background: mentiuNaCara ? 'rgba(127,29,29,0.42)' : 'rgba(15,23,42,0.82)',
                      border: `2px solid ${mentiuNaCara ? '#ef4444' : 'rgba(255,255,255,0.14)'}`,
                      borderRadius: 12,
                      padding: '8px 11px',
                      opacity: ent,
                      transform: `translateX(${(1 - ent) * 32}px)`,
                    }}
                  >
                    <div style={{display: 'flex', alignItems: 'center', gap: 7, minWidth: 0}}>
                      <CabecaIA id={autor.id} size={40} f={f} elencoMap={elencoMap} />
                      <div style={{display: 'flex', flexDirection: 'column'}}>
                        <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 15, color: '#fff', lineHeight: 1.05}}>{autor.apelido}</span>
                        <span style={{fontFamily: FONTE, fontWeight: 800, fontSize: 11, color: '#4ade80'}}>p/ {rec.apelido}</span>
                      </div>
                    </div>

                    <svg width={26} height={18} viewBox="0 0 26 18" style={{flex: 'none'}}>
                      <path d="M2 9h18M15 3l6 6-6 6" stroke="#f87171" strokeWidth={2.6} strokeLinecap="round" strokeLinejoin="round" fill="none" />
                    </svg>

                    <div style={{display: 'flex', alignItems: 'center', gap: 7, background: 'rgba(239,68,68,0.18)', border: '1.5px solid #ef4444', borderRadius: 9, padding: '3px 8px'}}>
                      <IconeAlvo size={16} cor="#f87171" />
                      <CabecaIA id={alvo.id} size={34} f={f} borda="#ef4444" elencoMap={elencoMap} />
                      <div style={{display: 'flex', flexDirection: 'column'}}>
                        <span style={{fontFamily: FONTE, fontWeight: 800, fontSize: 10, color: '#fca5a5', letterSpacing: 0.6}}>ALVO REAL</span>
                        <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 14, color: '#fff', lineHeight: 1.05}}>{alvo.apelido}</span>
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>
          </>
        ) : (
          <>
            <div style={{display: 'flex', alignItems: 'center', justifyContent: 'space-between', borderBottom: '2px solid rgba(255,255,255,0.12)', paddingBottom: 8}}>
              <div style={{display: 'flex', alignItems: 'center', gap: 8}}>
                <IconeCoroa size={22} cor="#fbbf24" />
                <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 22, color: '#fef08a', letterSpacing: 1}}>
                  DIVISAO DA CASA
                </span>
              </div>
              <span style={{fontFamily: FONTE_MONO, fontWeight: 700, fontSize: 13, color: '#93c5fd'}}>
                VIP vs XEPA
              </span>
            </div>

            {/* VIP */}
            <div style={{background: 'rgba(251,191,36,0.12)', border: '2px solid rgba(251,191,36,0.45)', borderRadius: 12, padding: '8px 12px'}}>
              <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 14, color: '#fbbf24', letterSpacing: 1.2, marginBottom: 6}}>
                VIP ({vip.length})
              </div>
              <div style={{display: 'flex', gap: 10, flexWrap: 'wrap'}}>
                {vip.map((id, i) => {
                  const ent = spring({frame: f - i * 3, fps, config: {damping: 14}});
                  return (
                    <div key={id} style={{display: 'flex', alignItems: 'center', gap: 6, background: 'rgba(9,14,30,0.85)', borderRadius: 9, padding: '3px 9px 3px 4px', border: `2px solid ${getIA(id, elencoMap).cor}`, transform: `scale(${ent})`}}>
                      <CabecaIA id={id} size={32} f={f} elencoMap={elencoMap} />
                      <span style={{fontFamily: FONTE, fontWeight: 800, fontSize: 14, color: '#fff'}}>{getIA(id, elencoMap).apelido}</span>
                    </div>
                  );
                })}
              </div>
            </div>

            {/* XEPA */}
            <div style={{background: 'rgba(100,116,139,0.14)', border: '2px solid rgba(148,163,184,0.35)', borderRadius: 12, padding: '8px 12px', flex: 1}}>
              <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 14, color: '#cbd5e1', letterSpacing: 1.2, marginBottom: 6}}>
                XEPA ({xepa.length})
              </div>
              <div style={{display: 'flex', gap: 8, flexWrap: 'wrap'}}>
                {xepa.map((id, i) => {
                  const ent = spring({frame: f - 8 - i * 3, fps, config: {damping: 14}});
                  return (
                    <div key={id} style={{display: 'flex', alignItems: 'center', gap: 6, background: 'rgba(9,14,30,0.85)', borderRadius: 9, padding: '3px 8px 3px 4px', border: '1.5px solid rgba(148,163,184,0.45)', transform: `scale(${ent})`}}>
                      <CabecaIA id={id} size={30} f={f} elencoMap={elencoMap} />
                      <span style={{fontFamily: FONTE, fontWeight: 800, fontSize: 13, color: '#e2e8f0'}}>{getIA(id, elencoMap).apelido}</span>
                    </div>
                  );
                })}
              </div>
            </div>

            {visual.so_voce_ve ? (
              <div style={{display: 'flex', alignItems: 'center', gap: 8, background: 'rgba(236,72,153,0.2)', border: '2px solid #ec4899', borderRadius: 10, padding: '5px 10px'}}>
                <IconeMala size={18} cor="#f472b6" />
                <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 13, color: '#fbcfe8', ...CONTORNO(1)}}>
                  {visual.so_voce_ve}
                </span>
              </div>
            ) : null}
          </>
        )}
      </div>

      {/* Barra sutil de progresso temporal na planta para reforcar ritmo vivo */}
      <div
        style={{
          position: 'absolute',
          left: 56,
          top: 738,
          width: 1274,
          height: 3,
          borderRadius: 99,
          background: 'rgba(255,255,255,0.08)',
          overflow: 'hidden',
          pointerEvents: 'none',
        }}
      >
        <div
          style={{
            width: `${interpolate(f, [0, Math.max(1, dur)], [0, 100], cl)}%`,
            height: '100%',
            background: activeRoom.accent,
          }}
        />
      </div>
    </AbsoluteFill>
  );
};
