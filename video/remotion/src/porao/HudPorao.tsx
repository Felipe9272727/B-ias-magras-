// HUD do "Porão" (canto superior esquerdo), grande e com rótulos claros em português.
// Linha 1 (placa de madeira): "DIA 3 de 7" · cadeado "NÚMEROS DA PORTA" (dígitos achados grandes, "?" nos que faltam)
//   · "VAGAS 4" · "RÁDIOS DO ESPIÃO 6".
// Linha 2 (faixa escura): rostinhos com o nome embaixo (morto riscado, líder com coroa).
// Quando um dígito novo aparece (na hora da pista daquele cômodo, se a cena tiver) ou o contador de rádio sobe
// (na hora do primeiro rádio da cena), o HUD pisca e dá um pulinho. Geometria em tiposPorao (HUD_*, ZONAS_HUD).
import React from 'react';
import {TRACO} from './estilo';
import {Coroa, pulso, Rosto} from './AtoresPorao';
import {clamp, FONTE, FONTE_T, HUD_L1, HUD_L2, HUD_X, HUD_Y, HudPorao, nomeIA, OverPorao, pop, prog, TINTA} from './tiposPorao';

const AREAS_DIG = ['adega', 'deposito', 'caldeira', 'lavanderia'];

const digitosDe = (s?: string): (string | null)[] => {
  const c = (s ?? '____').padEnd(4, '_').slice(0, 4).split('');
  return c.map((x) => (/[0-9]/.test(x) ? x : null));
};

// quadro (da cena) em que cada mudança do HUD acontece
export const tempoDigito = (i: number, over: OverPorao[]) => {
  const p = over.find((o) => o.tipo === 'pista' && !o.falsa && o.area === AREAS_DIG[i]);
  return p ? p.at + 22 : 8;
};
export const tempoRadio = (over: OverPorao[]) => {
  const r = over.filter((o) => o.tipo === 'radio').sort((a, b) => a.at - b.at)[0];
  return r ? r.at + 8 : 8;
};

const Rotulo: React.FC<{texto: string}> = ({texto}) => (
  <div style={{fontFamily: FONTE, fontWeight: 800, fontSize: 23, lineHeight: 1, letterSpacing: 1, color: '#ffe9b8', textShadow: `0 2px 0 ${TINTA}, 0 0 6px rgba(0,0,0,0.6)`, whiteSpace: 'nowrap'}}>{texto}</div>
);

const Divisor: React.FC = () => <div style={{width: 4, alignSelf: 'stretch', margin: '6px 12px', borderRadius: 2, background: 'linear-gradient(90deg, rgba(30,14,4,0.75) 50%, rgba(255,210,150,0.35) 50%)'}} />;

// plaquinha de um dígito do cadeado (gira quando chega um dígito novo)
const Plaquinha: React.FC<{dig: string | null; t: number; f: number; i: number}> = ({dig, t, f, i}) => {
  const d = f - t;
  const gira = !!dig && d >= 0 && d < 14;
  const mostra = !dig || d < 0 ? null : gira ? String(Math.floor((f * 1.9 + i * 3) % 10)) : dig;
  const brilho = dig && d >= 0 ? Math.max(0, 1 - Math.max(0, d - 14) / 26) : 0;
  const pisca = brilho > 0 && Math.floor(d / 3) % 2 === 0 ? 1 : 0.55;
  const off = gira ? ((f * 1.9) % 1) * 72 : 0;
  return (
    <div
      style={{
        position: 'relative', width: 60, height: 82, borderRadius: 10, overflow: 'hidden', border: `4px solid ${TINTA}`, boxSizing: 'border-box',
        background: mostra ? 'linear-gradient(#9a7a48, #fff4d6 28%, #fffaf0 50%, #fff4d6 72%, #9a7a48)' : 'linear-gradient(#5a4a36, #8a7656 50%, #5a4a36)',
        boxShadow: brilho > 0 ? `0 0 ${20 * brilho}px ${8 * brilho * pisca}px rgba(255,214,90,${0.95 * brilho})` : 'inset 0 3px 0 rgba(255,255,255,0.15)',
      }}
    >
      <div style={{position: 'absolute', left: 0, right: 0, top: 3 - off, textAlign: 'center', fontFamily: FONTE_T, fontSize: 72, lineHeight: 1.05, color: mostra ? '#24140a' : '#e8d6a8', opacity: mostra ? 1 : 0.85}}>
        {mostra ?? '?'}
      </div>
      <div style={{position: 'absolute', inset: 0, background: 'linear-gradient(rgba(0,0,0,0.3), transparent 26%, transparent 74%, rgba(0,0,0,0.3))'}} />
    </div>
  );
};

const Cadeado: React.FC = () => (
  <svg width={42} height={58} viewBox="0 0 42 58" style={{display: 'block', flex: 'none'}}>
    <path d="M9 26 V16 Q9 4 21 4 Q33 4 33 16 V26" fill="none" stroke={TINTA} strokeWidth={10} />
    <path d="M9 26 V16 Q9 4 21 4 Q33 4 33 16 V26" fill="none" stroke="#b8bec8" strokeWidth={5} />
    <rect x={3} y={24} width={36} height={31} rx={6} fill="#c99a3b" stroke={TINTA} strokeWidth={4} />
    <circle cx={21} cy={37} r={4.5} fill={TINTA} />
    <path d="M21 39 V47" stroke={TINTA} strokeWidth={4} strokeLinecap="round" />
  </svg>
);

const Porta: React.FC = () => (
  <svg width={32} height={50} viewBox="0 0 32 50" style={{display: 'block', flex: 'none'}}>
    <rect x={3} y={3} width={26} height={44} rx={3} fill="#5a3620" stroke={TINTA} strokeWidth={4} />
    <rect x={8} y={8} width={16} height={34} fill="#ffd37a" opacity={0.9} />
    <circle cx={21} cy={26} r={3} fill={TRACO} />
  </svg>
);

const IconeRadio: React.FC<{aceso: boolean}> = ({aceso}) => (
  <svg width={32} height={50} viewBox="0 0 34 50" style={{display: 'block', flex: 'none'}}>
    <line x1={22} y1={14} x2={28} y2={2} stroke={TINTA} strokeWidth={4} strokeLinecap="round" />
    <rect x={4} y={12} width={24} height={36} rx={5} fill="#3f4a3a" stroke={TINTA} strokeWidth={4} />
    <rect x={9} y={18} width={14} height={9} rx={2} fill={aceso ? '#ff6a2a' : '#ffcf5a'} />
    <circle cx={16} cy={37} r={4} fill="#9aa0aa" />
  </svg>
);

const Valor: React.FC<{texto: string | number; cor: string; escala?: number}> = ({texto, cor, escala = 1}) => (
  <div style={{fontFamily: FONTE_T, fontSize: 80, lineHeight: 1, color: cor, WebkitTextStroke: `3.5px ${TINTA}`, paintOrder: 'stroke fill', textShadow: `0 4px 0 ${TINTA}`, transform: `scale(${escala})`, minWidth: 40, textAlign: 'center'}}>
    {texto}
  </div>
);

export const HudPoraoView: React.FC<{hud: HudPorao; prev: HudPorao | null; elenco: string[]; f: number; over?: OverPorao[]}> = ({hud, prev, elenco, f, over = []}) => {
  const dig = digitosDe(hud.digitos);
  const digAnt = prev ? digitosDe(prev.digitos) : dig;
  const tDig = dig.map((d, i) => (d && !digAnt[i] ? tempoDigito(i, over) : -999));
  const vivos = new Set(hud.vivos ?? elenco);
  const vivosAnt = new Set(prev?.vivos ?? hud.vivos ?? elenco);
  const vagas = typeof hud.vagas === 'number' ? hud.vagas : 4;
  const vagasAnt = typeof prev?.vagas === 'number' ? prev.vagas : vagas;
  const temRadio = typeof hud.radios === 'number';
  const nRad = hud.radios ?? 0;
  const nRad0 = prev && typeof prev.radios === 'number' ? prev.radios : nRad;
  const tRad = nRad > nRad0 ? tempoRadio(over) : -999;
  const radMostra = f >= tRad ? nRad : nRad0;
  const liderNovo = !!hud.lider && !!prev && prev.lider !== hud.lider;

  // pulinho + piscada do HUD inteiro a cada novidade
  const eventos = [...tDig.filter((t) => t > -999), tRad, vagas !== vagasAnt ? 8 : -999].filter((t) => t > -999);
  let pulo = 0;
  let flash = 0;
  for (const t of eventos) {
    pulo = Math.max(pulo, pulso(f - t, 4, 10));
    const d = f - t;
    if (d >= 0 && d < 26) flash = Math.max(flash, (1 - d / 26) * (Math.floor(d / 3) % 2 === 0 ? 1 : 0.4));
  }
  const dRad = f - tRad;
  const radPisca = dRad >= 0 && dRad < 26;

  return (
    <div
      style={{
        position: 'absolute', left: HUD_X, top: HUD_Y, pointerEvents: 'none', display: 'flex', flexDirection: 'column', alignItems: 'flex-start', gap: HUD_L2.top - HUD_L1.h,
        transform: `translateY(${-8 * pulo}px) scale(${1 + 0.035 * pulo})`, transformOrigin: '0 0',
      }}
    >
      {/* linha 1: placa de madeira */}
      <div
        style={{
          position: 'relative', zIndex: 2, display: 'flex', alignItems: 'stretch', height: HUD_L1.h, boxSizing: 'border-box', padding: '10px 18px 10px 20px', flex: 'none',
          background: 'repeating-linear-gradient(0deg, rgba(0,0,0,0) 0 20px, rgba(60,30,10,0.28) 20px 22px), linear-gradient(#a86d3c, #74431f)',
          border: `5px solid ${TINTA}`, borderRadius: 14,
          boxShadow: `0 8px 0 rgba(0,0,0,0.45), inset 0 4px 0 rgba(255,210,150,0.3)${flash > 0 ? `, 0 0 ${26 * flash}px ${10 * flash}px rgba(255,214,90,${0.85 * flash})` : ''}`,
        }}
      >
        {/* DIA */}
        <div style={{display: 'flex', flexDirection: 'column', justifyContent: 'space-between', alignItems: 'flex-start'}}>
          <Rotulo texto="DIA" />
          <div style={{display: 'flex', alignItems: 'baseline', gap: 6}}>
            <Valor texto={hud.dia && hud.dia > 0 ? hud.dia : '-'} cor="#fff1c4" />
            <div style={{fontFamily: FONTE, fontWeight: 800, fontSize: 32, color: '#ffe9b8', textShadow: `0 2px 0 ${TINTA}`, whiteSpace: 'nowrap'}}>de 7</div>
          </div>
        </div>
        <Divisor />
        {/* NÚMEROS DA PORTA */}
        <div data-hud="numeros" style={{display: 'flex', flexDirection: 'column', justifyContent: 'space-between'}}>
          <Rotulo texto="NÚMEROS DA PORTA" />
          <div style={{display: 'flex', alignItems: 'center', gap: 6}}>
            <Cadeado />
            {dig.map((d, i) => {
              const ant = digAnt[i];
              const atual = d && f >= tDig[i] ? d : ant;
              return <Plaquinha key={i} dig={atual} t={d && !ant ? tDig[i] : -999} f={f} i={i} />;
            })}
          </div>
        </div>
        <Divisor />
        {/* VAGAS */}
        <div data-hud="vagas" style={{display: 'flex', flexDirection: 'column', justifyContent: 'space-between', alignItems: 'center'}}>
          <Rotulo texto="VAGAS" />
          <div style={{display: 'flex', alignItems: 'center', gap: 8}}>
            <Porta />
            <Valor texto={vagas} cor="#7bff9a" escala={vagas !== vagasAnt ? 1 + 0.35 * pulso(f - 8, 3, 10) : 1} />
          </div>
        </div>
        {temRadio ? (
          <>
            <Divisor />
            <div data-hud="radios" style={{display: 'flex', flexDirection: 'column', justifyContent: 'space-between', alignItems: 'center', flex: 'none'}}>
              <Rotulo texto="RÁDIOS DO ESPIÃO" />
              <div style={{display: 'flex', alignItems: 'center', gap: 8}}>
                <IconeRadio aceso={radPisca && Math.floor(dRad / 3) % 2 === 0} />
                <Valor texto={radMostra} cor={radPisca && Math.floor(dRad / 3) % 2 === 0 ? '#fff1c4' : '#ffb04a'} escala={1 + 0.4 * pulso(dRad, 3, 10)} />
              </div>
            </div>
          </>
        ) : null}
        {[{l: 6, t: 6}, {r: 6, t: 6}, {l: 6, b: 6}, {r: 6, b: 6}].map((q, i) => (
          <div key={i} style={{position: 'absolute', left: q.l, right: q.r, top: q.t, bottom: q.b, width: 9, height: 9, borderRadius: '50%', background: '#4b4f58', border: `2px solid ${TINTA}`}} />
        ))}
      </div>
      {/* linha 2: rostinhos com nome */}
      <div
        style={{
          position: 'relative', zIndex: 1, flex: 'none', height: HUD_L2.h, boxSizing: 'border-box', display: 'flex', alignItems: 'flex-end', gap: 6,
          padding: '0 12px 6px', background: 'rgba(24,13,6,0.78)', border: `4px solid ${TINTA}`, borderRadius: 14, boxShadow: '0 6px 0 rgba(0,0,0,0.4), inset 0 0 0 2px rgba(168,109,60,0.7)',
        }}
      >
        {elenco.map((id, i) => {
          const vivo = vivos.has(id);
          const morreuAgora = !vivo && vivosAnt.has(id);
          const x = morreuAgora ? clamp((f - 6) / 15, 0, 1) : vivo ? 0 : 1;
          const treme = morreuAgora && f < 26 ? Math.sin(f * 2.5) * 4 : 0;
          const ehLider = hud.lider === id;
          const pc = ehLider ? (liderNovo ? pop(f - 8 - i, 12) : 1) : 0;
          return (
            <div key={id} style={{position: 'relative', width: 90, display: 'flex', flexDirection: 'column', alignItems: 'center', transform: `translateX(${treme}px)`, opacity: vivo ? 1 : 0.8}}>
              <div style={{position: 'relative', filter: x > 0 ? `grayscale(${Math.min(1, x + 0.2)})` : undefined}}>
                <Rosto id={id} tam={70} borda={ehLider ? '#f5c542' : undefined} />
                {x > 0 ? (
                  <svg width={70} height={70} viewBox="0 0 64 64" style={{position: 'absolute', left: 0, top: 0}}>
                    <path d={`M12 12 L${12 + 40 * clamp(x * 2, 0, 1)} ${12 + 40 * clamp(x * 2, 0, 1)}`} stroke="#dc2626" strokeWidth={8} strokeLinecap="round" />
                    {x > 0.5 ? <path d={`M52 12 L${52 - 40 * clamp(x * 2 - 1, 0, 1)} ${12 + 40 * clamp(x * 2 - 1, 0, 1)}`} stroke="#dc2626" strokeWidth={8} strokeLinecap="round" /> : null}
                  </svg>
                ) : null}
                {pc > 0 ? (
                  <div style={{position: 'absolute', left: 14, top: -24 - (1 - Math.min(1, pc)) * 10, transform: `scale(${pc}) rotate(-8deg)`, opacity: prog(pc, 0, 0.3)}}>
                    <Coroa tam={40} frame={f} />
                  </div>
                ) : null}
              </div>
              <div
                style={{
                  marginTop: 2, fontFamily: FONTE, fontWeight: 800, fontSize: 20, lineHeight: 1.15, color: ehLider ? '#ffd34d' : '#f5e6c8', whiteSpace: 'nowrap',
                  textDecoration: x > 0.6 ? 'line-through' : undefined, textDecorationColor: '#ef4444', textDecorationThickness: 3, textShadow: `0 2px 0 ${TINTA}`,
                }}
              >
                {nomeIA(id)}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};

