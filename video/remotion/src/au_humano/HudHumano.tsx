// Interface do AMONG US HUMANO VS 9 IAS: ZERO emojis (somente SVG inline), ZERO legendas de narrador.
// Inclui: Barra de tique/tarefas, indicador SVG "MODO ESPECTADOR" quando Roxo morre/e ejetado, alerta de sabotagem
// (Reator/Luzes), Feed de eventos, Balao de fala/pensamento (com cracha VOCE para Roxo), MemeSafe (nunca tapa
// baloes, numeros, selos nem placar de votos), Selo, NumeroHumano, Capitulo, Ideia, FimPartida e TransicaoHumano.
import React from 'react';
import {AbsoluteFill, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {Gif} from '@remotion/gif';
import {COR} from '../amongus/Crewmate';
import {Crewmate4} from '../amongus/Crewmate4';
import type {MemeInfo} from '../components/overlays';
import {corTime, papelNome, type Evento, type Tique} from './JogoHumano';

export const FONTE = "'Poppins', 'Inter', sans-serif";
const cl = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
export const PAINEL: React.CSSProperties = {
  background: 'linear-gradient(180deg, #16233fee, #0b1428ee)',
  border: '4px solid #fff',
  borderRadius: 18,
  boxShadow: '0 10px 0 #00000088',
};
export const corDe = (c: string) => (COR[c] ?? COR.Branco).body;
const CONTORNO = (px: number): React.CSSProperties => ({WebkitTextStroke: `${px}px #000`, paintOrder: 'stroke fill'});

// ---------- icones SVG inline (ZERO emojis) ----------
export const IconeVoce: React.FC<{size?: number; cor?: string}> = ({size = 18, cor = '#fff'}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" style={{flex: 'none'}}>
    <circle cx={12} cy={8} r={4.2} fill={cor} stroke="#1a0933" strokeWidth={1.6} />
    <path d="M4.5 20c0-3.8 3.4-6.4 7.5-6.4s7.5 2.6 7.5 6.4" fill={cor} stroke="#1a0933" strokeWidth={1.6} strokeLinecap="round" />
  </svg>
);

export const IconeFora: React.FC<{size?: number; cor?: string}> = ({size = 18, cor = '#fecaca'}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" style={{flex: 'none'}}>
    <circle cx={12} cy={12} r={9.5} stroke={cor} strokeWidth={2.4} />
    <path d="M8.5 8.5L15.5 15.5M15.5 8.5L8.5 15.5" stroke={cor} strokeWidth={2.6} strokeLinecap="round" />
  </svg>
);

export const IconeOlho: React.FC<{size?: number; cor?: string}> = ({size = 22, cor = '#d8b4fe'}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" style={{flex: 'none'}}>
    <path d="M2.5 12s3.8-6.5 9.5-6.5S21.5 12 21.5 12s-3.8 6.5-9.5 6.5S2.5 12 2.5 12z" stroke={cor} strokeWidth={2.3} strokeLinejoin="round" />
    <circle cx={12} cy={12} r={3.2} fill={cor} />
  </svg>
);

export const IconeAlerta: React.FC<{size?: number; cor?: string}> = ({size = 24, cor = '#fff'}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" style={{flex: 'none'}}>
    <path d="M12 3L2.5 20h19L12 3z" stroke={cor} strokeWidth={2.3} strokeLinejoin="round" fill="rgba(255,255,255,0.16)" />
    <path d="M12 9.5v4.5" stroke={cor} strokeWidth={2.5} strokeLinecap="round" />
    <circle cx={12} cy={17.2} r={1.3} fill={cor} />
  </svg>
);

export const IconeLuzes: React.FC<{size?: number; cor?: string}> = ({size = 22, cor = '#fde68a'}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" style={{flex: 'none'}}>
    <path d="M13 2L4.5 13.5H12L11 22l8.5-11.5H12L13 2z" fill={cor} stroke="#000" strokeWidth={1.6} strokeLinejoin="round" />
  </svg>
);

export const IconeCamera: React.FC<{size?: number; cor?: string}> = ({size = 20, cor = '#93c5fd'}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" style={{flex: 'none'}}>
    <rect x={3} y={6} width={13} height={12} rx={2.5} stroke={cor} strokeWidth={2.2} />
    <path d="M16 10l5-3v10l-5-3v-4z" fill={cor} />
  </svg>
);

export const CrachaVoce: React.FC<{vivo?: boolean; ejetado?: boolean; fs?: number; compacto?: boolean}> = ({vivo = true, ejetado = false, fs = 16, compacto = false}) => {
  if (!vivo) {
    return (
      <span style={{display: 'inline-flex', alignItems: 'center', gap: 5, fontFamily: FONTE, fontWeight: 900, fontSize: fs, letterSpacing: 1, color: '#fecaca', background: 'linear-gradient(180deg, #451a1a, #280d0d)', border: '2.5px solid #ef4444', borderRadius: 8, padding: '1px 9px', whiteSpace: 'nowrap'}}>
        <IconeFora size={fs + 2} cor="#fca5a5" />
        <span>{compacto ? (ejetado ? 'EXPULSO' : 'MORTO') : `VOCÊ · ${ejetado ? 'EXPULSO' : 'MORTO'}`}</span>
      </span>
    );
  }
  return (
    <span style={{display: 'inline-flex', alignItems: 'center', gap: 5, fontFamily: FONTE, fontWeight: 900, fontSize: fs, letterSpacing: 1.2, color: '#fff', background: 'linear-gradient(180deg, #8b5cf6, #6d28d9)', border: '2.5px solid #e9d5ff', boxShadow: '0 2px 0 #000', borderRadius: 8, padding: '1px 10px', whiteSpace: 'nowrap'}}>
      <IconeVoce size={fs + 2} />
      <span>{compacto ? 'VOCÊ' : 'VOCÊ · HUMANO'}</span>
    </span>
  );
};

export const Cabeca: React.FC<{cor: string; s: number; morto?: boolean; borda?: string}> = ({cor, s, morto, borda = '#000'}) => (
  <div style={{position: 'relative', width: s, height: s, flex: 'none', borderRadius: s * 0.22, overflow: 'hidden', background: morto ? '#5a6272' : '#c7d6ea', border: `3px solid ${borda}`}}>
    <div style={{position: 'absolute', left: -s * 0.14, top: s * 0.04, filter: morto ? 'grayscale(1) brightness(0.7)' : undefined}}>
      <Crewmate4 cor={cor} size={s * 1.25} />
    </div>
    {morto ? (
      <svg viewBox="0 0 10 10" style={{position: 'absolute', inset: 0}}>
        <path d="M2 2 L8 8 M8 2 L2 8" stroke="#ff2a2a" strokeWidth={1.3} strokeLinecap="round" />
      </svg>
    ) : null}
  </div>
);

export const Chip: React.FC<{papel: string; time: string; fs?: number}> = ({papel, time, fs = 18}) => (
  <span style={{fontFamily: FONTE, fontWeight: 800, fontSize: fs, color: '#fff', background: corTime(time), border: '3px solid #000', borderRadius: 8, padding: '0 9px', whiteSpace: 'nowrap'}}>
    {papelNome(papel)}
    {time === 'impostor' && papel !== 'Impostor' ? ' · IMPOSTOR' : ''}
  </span>
);

// ---------- alto da tela: partida, tique e barra de tarefas ----------
export const Barra: React.FC<{partida: number; T: number; t: Tique; limite: number}> = ({partida, T, t, limite}) => (
  <div style={{position: 'absolute', left: 24, top: 22, ...PAINEL, padding: '8px 18px 12px', width: 470}}>
    <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'baseline'}}>
      <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 26, color: '#fff'}}>PARTIDA {partida}</span>
      <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 26, color: '#ffd84d'}}>
        TIQUE {Math.max(1, Math.min(limite, Math.ceil(T)))}
        <span style={{color: '#9fb0cc', fontSize: 18}}> / {limite}</span>
      </span>
    </div>
    <div style={{marginTop: 4, display: 'flex', alignItems: 'center', gap: 10}}>
      <span style={{fontFamily: FONTE, fontWeight: 800, fontSize: 15, color: '#cfe0ff', letterSpacing: 1}}>TAREFAS</span>
      <div style={{flex: 1, height: 20, borderRadius: 6, background: '#0009', border: '3px solid #000', overflow: 'hidden'}}>
        <div style={{width: `${(100 * t.tarefas) / Math.max(1, t.total)}%`, height: '100%', background: 'linear-gradient(180deg, #5cf06a, #28b83c)'}} />
      </div>
      <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 20, color: '#8dff9a'}}>{t.tarefas}/{t.total}</span>
    </div>
  </div>
);

// Indicador SVG discreto de MODO ESPECTADOR quando Roxo (Humano) morreu ou foi ejetado
export const ModoEspectador: React.FC<{ejetado?: boolean; f: number}> = ({ejetado = false, f}) => {
  const pulso = 0.55 + 0.45 * Math.sin(f / 9);
  return (
    <div style={{position: 'absolute', left: 24, top: 128, display: 'inline-flex', alignItems: 'center', gap: 10, background: 'rgba(11, 20, 40, 0.90)', border: '3px solid #a855f7', borderRadius: 12, padding: '5px 15px', boxShadow: '0 6px 0 #00000080', pointerEvents: 'none'}}>
      <IconeOlho size={22} cor="#d8b4fe" />
      <span style={{width: 9, height: 9, borderRadius: 99, background: '#c084fc', opacity: pulso, flex: 'none'}} />
      <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 17, letterSpacing: 1.5, color: '#f3e8ff'}}>MODO ESPECTADOR</span>
      <span style={{fontFamily: FONTE, fontWeight: 800, fontSize: 14, color: '#fca5a5', borderLeft: '2px solid rgba(255,255,255,0.22)', paddingLeft: 10}}>
        {ejetado ? 'VOCÊ FOI EXPULSO' : 'VOCÊ FOI ELIMINADO'}
      </span>
    </div>
  );
};

// Faixa opcional para cortes pontuais em outras IAs/salas (ex: "ENQUANTO ISSO · O2")
export const TagCam: React.FC<{texto: string; abaixoEspectador?: boolean}> = ({texto, abaixoEspectador}) => (
  <div style={{position: 'absolute', left: 24, top: abaixoEspectador ? 176 : 128, display: 'inline-flex', alignItems: 'center', gap: 9, background: 'rgba(11, 20, 40, 0.88)', border: '3px solid #38bdf8', borderRadius: 12, padding: '5px 14px', boxShadow: '0 6px 0 #00000080', pointerEvents: 'none'}}>
    <IconeCamera size={19} cor="#7dd3fc" />
    <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 17, letterSpacing: 1.2, color: '#e0f2fe'}}>{texto.toUpperCase()}</span>
  </div>
);

// Alerta compacto no topo central durante sabotagem de Reator ou Luzes
export const AlertaSabotagem: React.FC<{sab: string; f: number}> = ({sab, f}) => {
  const ehReator = sab === 'Reator' || sab === 'O2' || sab === 'Sismografo';
  const ehLuzes = sab === 'Luzes';
  if (!ehReator && !ehLuzes) return null;
  const pulso = 0.82 + 0.18 * Math.sin(f / 4.5);
  const titulo = sab === 'Reator' ? 'SABOTAGEM: REATOR' : sab === 'Luzes' ? 'LUZES APAGADAS' : `SABOTAGEM: ${sab.toUpperCase()}`;
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: 24, display: 'flex', justifyContent: 'center', pointerEvents: 'none'}}>
      <div style={{display: 'inline-flex', alignItems: 'center', gap: 11, background: ehReator ? 'linear-gradient(180deg, rgba(185,20,28,0.94), rgba(110,12,18,0.95))' : 'linear-gradient(180deg, rgba(30,41,59,0.94), rgba(15,23,42,0.95))', border: `4px solid ${ehReator ? '#ff8a8a' : '#fbbf24'}`, borderRadius: 14, padding: '6px 22px', boxShadow: ehReator ? '0 8px 24px rgba(220,24,38,0.55)' : '0 8px 20px rgba(0,0,0,0.65)', opacity: pulso}}>
        {ehReator ? <IconeAlerta size={24} cor="#fff" /> : <IconeLuzes size={22} cor="#fde68a" />}
        <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 22, letterSpacing: 1.5, color: ehReator ? '#fff' : '#fde68a', ...CONTORNO(3)}}>{titulo}</span>
      </div>
    </div>
  );
};

export const Vivos: React.FC<{t: Tique}> = ({t}) => {
  const v = t.estados.filter((e) => e.vivo && !e.ejetado);
  const imp = v.filter((e) => e.time === 'impostor').length;
  const item = (n: number, rot: string, cor: string) => (
    <div style={{display: 'flex', alignItems: 'baseline', gap: 8}}>
      <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 40, color: cor, ...CONTORNO(5), minWidth: 44, textAlign: 'right'}}>{n}</span>
      <span style={{fontFamily: FONTE, fontWeight: 800, fontSize: 15, color: '#cfe0ff', letterSpacing: 1}}>{rot}</span>
    </div>
  );
  return (
    <div style={{position: 'absolute', right: 24, top: 22, ...PAINEL, padding: '4px 18px', display: 'flex', gap: 20}}>
      {item(v.length - imp, 'INOCENTES', '#fff')}
      {item(imp, imp === 1 ? 'IMPOSTOR' : 'IMPOSTORES', '#ff5a4a')}
    </div>
  );
};

// ---------- painel de eventos ----------
const SALA_N: Record<string, string> = {
  Refeitorio: 'Refeitório',
  Navegacao: 'Navegação',
  Comunicacoes: 'Comunicações',
  Deposito: 'Depósito',
  Eletrica: 'Elétrica',
  MotorInferior: 'Motor Inferior',
  Seguranca: 'Segurança',
  MotorSuperior: 'Motor Superior',
};
const sn = (s: unknown) => SALA_N[String(s)] ?? String(s);
const SAB: Record<string, string> = {Luzes: 'luzes', Reator: 'reator', O2: 'oxigênio', Sismografo: 'sismógrafo'};

function textoEvento(e: Evento, segredo = false): [string, string] | null {
  const tipo = e.tipo === 'poder' ? String(e.poder) : e.tipo;
  switch (tipo) {
    case 'morte':
      return ['#ff3a3a', segredo ? `corpo encontrado em ${sn(e.sala)}` : `${e.assassino} eliminou ${e.vitima}`];
    case 'duto':
      return ['#6dff8a', `${e.cor} usou duto`];
    case 'corpo':
      return ['#ffd84d', `${e.chamador} reportou ${e.corpo}`];
    case 'emergencia':
      return ['#ffd84d', `${e.chamador} pediu reunião`];
    case 'portas':
      return ['#ffd23a', `${e.cor} trancou ${sn(e.sala)}`];
    case 'sabotagem':
      return ['#ff5a4a', `sabotagem: ${SAB[String(e.subtipo)] ?? e.subtipo}`];
    case 'conserto':
      return ['#8dff9a', `${SAB[String(e.subtipo)] ?? e.subtipo} consertado`];
    case 'Reator':
    case 'Luzes':
    case 'O2':
      return e.por ? ['#8dff9a', `${SAB[tipo] ?? tipo} consertado`] : ['#ff5a4a', `sabotagem: ${SAB[tipo] ?? tipo}`];
    default:
      return null;
  }
}

export const Feed: React.FC<{eventos: Evento[]; T: number; segredo?: boolean; esconder?: boolean}> = ({eventos, T, segredo, esconder}) => {
  if (esconder) return null;
  const n = Math.ceil(T);
  const itens = eventos.filter((e) => e.tique <= n && e.tique > n - 5 && textoEvento(e, segredo)).slice(-5);
  return (
    <div style={{position: 'absolute', right: 28, top: 108, width: 390, boxSizing: 'border-box', display: 'flex', flexDirection: 'column', gap: 7, pointerEvents: 'none'}}>
      {itens.map((e, i) => {
        const res = textoEvento(e, segredo);
        if (!res) return null;
        const [cor, tx] = res;
        const idade = T - (e.tique - 0.85);
        if (idade < 0) return null;
        const entra = Math.max(0.25, Math.min(1, idade * 6));
        return (
          <div key={`${e.tique}_${i}_${tx}`} style={{display: 'flex', alignItems: 'center', gap: 10, padding: '6px 13px', boxSizing: 'border-box', width: '100%', background: '#0b1428ee', border: `3px solid ${cor}`, borderRadius: 12, opacity: entra * Math.max(0.74, 1 - Math.max(0, n - e.tique) * 0.12)}}>
            <span style={{width: 13, height: 13, borderRadius: 7, background: cor, flex: 'none', border: '2px solid #000'}} />
            <span style={{fontFamily: FONTE, fontWeight: 800, fontSize: 19, color: '#fff', lineHeight: 1.15, overflowWrap: 'anywhere'}}>{tx}</span>
          </div>
        );
      })}
    </div>
  );
};

// ---------- balao de fala/pensamento (ZERO legendas de narrador!) ----------
export const Balao: React.FC<{
  k: 'fala' | 'pensa' | 'chat';
  cor: string;
  modelo: string;
  ehHumano?: boolean;
  vivo?: boolean;
  ejetado?: boolean;
  papel?: string;
  time?: string;
  texto: string;
  f: number;
  dur: number;
  memeLado?: 'right' | 'left' | null;
}> = ({k, cor, modelo, ehHumano, vivo = true, ejetado = false, papel, time, texto, f, dur, memeLado}) => {
  const {fps} = useVideoConfig();
  const e = spring({frame: f, fps, config: {damping: 14, stiffness: 160}});
  const sai = interpolate(f, [dur - 6, dur], [1, 0], cl);
  const n = Math.floor(interpolate(f, [3, Math.max(8, Math.min(dur * 0.4, texto.length * 0.8))], [0, texto.length], cl));
  const imp = time === 'impostor';
  const borda = k === 'pensa' ? '#b88cff' : k === 'chat' || imp ? '#ff4a3a' : ehHumano ? '#a855f7' : '#fff';
  const rot = k === 'pensa' ? 'PENSAMENTO' : k === 'chat' ? 'CHAT DOS IMPOSTORES' : 'FALOU';
  const fs = texto.length <= 3 ? 62 : texto.length > 210 ? 27 : texto.length > 145 ? 31 : 35;

  // Reserva lateral quando um meme compacto aparece na faixa inferior (reuniao/votos)
  const left = memeLado === 'left' ? 464 : memeLado === 'right' ? 96 : 210;
  const right = memeLado === 'right' ? 464 : memeLado === 'left' ? 96 : 210;

  return (
    <div style={{position: 'absolute', left, right, bottom: 28, transform: `translateY(${(1 - e) * 300}px)`, opacity: Math.min(e, sai), pointerEvents: 'none'}}>
      <div style={{...PAINEL, border: `5px ${k === 'pensa' ? 'dashed' : 'solid'} ${borda}`, background: k === 'pensa' ? 'linear-gradient(180deg, #24163ff2, #120a26f4)' : k === 'chat' ? 'linear-gradient(180deg, #3a1016f2, #1c080cf4)' : 'linear-gradient(180deg, #16233ff4, #0b1428f6)', padding: '14px 22px'}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 12, marginBottom: 6, flexWrap: 'wrap'}}>
          <Cabeca cor={cor} s={56} morto={!vivo} borda={ehHumano && vivo ? '#c084fc' : '#000'} />
          <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 32, color: imp ? '#ff7a6a' : ehHumano ? '#f3e8ff' : '#fff'}}>{cor}</span>
          {ehHumano ? (
            <CrachaVoce vivo={vivo} ejetado={ejetado} fs={16} />
          ) : (
            <span style={{fontFamily: FONTE, fontWeight: 800, fontSize: 22, color: '#dbeafe', background: 'rgba(255,255,255,0.1)', borderRadius: 8, padding: '1px 10px'}}>{modelo}</span>
          )}
          {papel && time ? <Chip papel={papel} time={time} fs={17} /> : null}
          <span style={{marginLeft: 'auto', fontFamily: FONTE, fontWeight: 900, fontSize: 18, letterSpacing: 2, color: borda}}>{rot}</span>
        </div>
        <div style={{fontFamily: FONTE, fontWeight: k === 'pensa' ? 600 : 700, fontStyle: k === 'pensa' ? 'italic' : undefined, fontSize: fs, color: k === 'pensa' ? '#efe6ff' : '#fff', lineHeight: 1.22}}>
          {k === 'fala' ? texto.slice(0, n) : `“${texto.slice(0, n)}${n < texto.length ? '' : '”'}`}
        </div>
      </div>
    </div>
  );
};

// ---------- posicionamento seguro de memes (NUNCA cobre Balao, Numero, Selo nem placar de votos) ----------
export type ModoMeme = 'mapa' | 'reuniao' | 'votos' | 'encerramento';

export function ladoMemeSeguro(pos: string, temConflito: boolean, modo: ModoMeme): 'left' | 'right' | 'center' | 'full' {
  if (modo === 'votos' || modo === 'reuniao' || modo === 'encerramento') {
    return pos === 'left' ? 'left' : 'right';
  }
  if (temConflito) {
    return pos === 'left' ? 'left' : 'right';
  }
  if (pos === 'full') return 'full';
  if (pos === 'center' || pos === 'top') return 'center';
  return pos === 'left' ? 'left' : 'right';
}

export const MemeSafe: React.FC<{
  info: MemeInfo;
  dur: number;
  pos: string;
  modo: ModoMeme;
  temBalao?: boolean;
  temNumero?: boolean;
  temSelo?: boolean;
}> = ({info, dur, pos, modo, temBalao = false, temNumero = false, temSelo = false}) => {
  const f = useCurrentFrame();
  const {fps, width: W, height: H} = useVideoConfig();
  const inP = spring({frame: f, fps, config: {damping: 12, stiffness: 200, mass: 0.65}});
  const outP = interpolate(f, [dur - 7, dur], [1, 0], cl);
  const ar = info.width / Math.max(1, info.height);
  const src = staticFile(`gifs/${info.file}`);
  const temConflito = temBalao || temNumero || temSelo;
  const lado = ladoMemeSeguro(pos, temConflito, modo);

  if (lado === 'full') {
    const o = Math.min(1, f / 3) * outP;
    return (
      <AbsoluteFill style={{background: '#000', opacity: o, pointerEvents: 'none'}}>
        <Gif src={src} width={W} height={H} fit="contain" style={{width: '100%', height: '100%'}} />
      </AbsoluteFill>
    );
  }

  let maxW = 500, maxH = 380;
  let posStyle: React.CSSProperties = {};
  let rot = lado === 'left' ? -2.4 : lado === 'right' ? 2.4 : 0;

  if (modo === 'votos') {
    maxW = 396;
    maxH = 250;
    posStyle = lado === 'left' ? {left: 32, bottom: 26} : {right: 32, bottom: 26};
  } else if (modo === 'reuniao') {
    maxW = 410;
    maxH = 270;
    posStyle = lado === 'left' ? {left: 32, bottom: 26} : {right: 32, bottom: 26};
  } else if (modo === 'encerramento') {
    maxW = 420;
    maxH = 340;
  } else if (temConflito) {
    // Mapa com Balao, Numero ou Selo ativo: confina no terco superior (top: 124, maxH: 340 -> termina antes de y = 480, >250px livre acima do Balao!)
    maxW = 440;
    maxH = 340;
    posStyle = lado === 'left' ? {left: 32, top: 124} : {right: 32, top: 124};
  } else if (lado === 'center') {
    maxW = pos === 'top' ? 540 : 860;
    maxH = pos === 'top' ? 380 : 580;
  } else {
    maxW = 520;
    maxH = 420;
    posStyle = lado === 'left' ? {left: 44, top: 146} : {right: 44, top: 146};
  }

  let w = maxW, h = w / ar;
  if (h > maxH) {
    h = maxH;
    w = h * ar;
  }
  const rw = Math.round(w), rh = Math.round(h);

  if (modo === 'encerramento') {
    posStyle = lado === 'left' ? {left: 48, top: Math.round((H - rh) / 2) + 12} : {right: 48, top: Math.round((H - rh) / 2) + 12};
  } else if (modo === 'mapa' && lado === 'center') {
    posStyle = pos === 'top' ? {left: Math.round((W - rw) / 2), top: 112} : {left: Math.round((W - rw) / 2), top: Math.round((H - rh) / 2) - 24};
  }

  const scale = inP * outP;
  return (
    <AbsoluteFill style={{background: modo === 'mapa' && lado === 'center' && pos !== 'top' ? `rgba(0,0,0,${0.42 * scale})` : undefined, pointerEvents: 'none'}}>
      <div style={{position: 'absolute', ...posStyle, width: rw, height: rh, transform: `rotate(${rot}deg) scale(${scale})`, opacity: Math.min(1, f / 3) * outP, border: '8px solid #fff', borderRadius: 14, boxShadow: '0 22px 54px #000c', overflow: 'hidden', background: '#000', pointerEvents: 'none'}}>
        <Gif src={src} width={rw} height={rh} fit="cover" style={{width: '100%', height: '100%'}} />
      </div>
    </AbsoluteFill>
  );
};

// ---------- selo e numero gigante (sempre respeitando MemeSafe e Balao) ----------
export const Selo: React.FC<{
  texto: string;
  cor?: string;
  f: number;
  memeLado?: 'left' | 'right' | null;
  baixo?: boolean;
  sobreVotos?: boolean;
  temBalao?: boolean;
  topo?: number;
}> = ({texto, cor = '#e8701a', f, memeLado = null, baixo, sobreVotos, temBalao, topo}) => {
  const e = interpolate(f, [0, 6], [2.2, 1], cl);
  const sheen = interpolate(f, [5, 22], [-35, 135], cl);
  const fs = texto.length > 34 ? 40 : texto.length > 22 ? 50 : 62;
  const comMeme = memeLado !== null;
  if (sobreVotos) {
    const bottomVotos = temBalao ? (baixo ? 500 : 310) : baixo ? 222 : 52;
    return (
      <div style={{position: 'absolute', left: memeLado === 'left' ? 464 : 40, right: memeLado === 'right' ? 464 : 40, bottom: bottomVotos, display: 'flex', justifyContent: 'center', pointerEvents: 'none'}}>
        <div style={{position: 'relative', overflow: 'hidden', fontFamily: FONTE, fontWeight: 900, fontSize: Math.min(fs, comMeme || baixo ? 46 : 54), color: '#fff', background: `linear-gradient(180deg, ${cor}, ${cor}dd)`, border: '6px solid #fff', maxWidth: comMeme ? 1320 : 1600, textAlign: 'center', borderRadius: 18, padding: baixo ? '6px 32px' : '8px 34px', transform: `rotate(-2.2deg) scale(${e})`, opacity: interpolate(f, [0, 3], [0, 1], cl), boxShadow: `0 12px 0 #0009, 0 0 34px ${cor}66`, ...CONTORNO(3)}}>
          <div style={{position: 'absolute', inset: 0, background: `linear-gradient(112deg, transparent ${sheen - 18}%, rgba(255,255,255,0.42) ${sheen}%, transparent ${sheen + 18}%)`, pointerEvents: 'none'}} />
          <span style={{position: 'relative'}}>{texto}</span>
        </div>
      </div>
    );
  }
  const topPos = topo !== undefined ? topo : baixo ? 516 : temBalao ? 148 : 226;
  return (
    <div style={{position: 'absolute', left: memeLado === 'left' ? 504 : 36, right: memeLado === 'right' ? 504 : 36, top: topPos, display: 'flex', justifyContent: 'center', pointerEvents: 'none'}}>
      <div style={{position: 'relative', overflow: 'hidden', fontFamily: FONTE, fontWeight: 900, fontSize: comMeme ? Math.min(fs, 50) : fs, color: '#fff', background: `linear-gradient(180deg, ${cor}, ${cor}dd)`, border: '7px solid #fff', maxWidth: comMeme ? 1240 : 1520, textAlign: 'center', borderRadius: 18, padding: '6px 38px', transform: `rotate(-3.6deg) scale(${e})`, opacity: interpolate(f, [0, 3], [0, 1], cl), boxShadow: `0 14px 0 #0009, 0 0 38px ${cor}66`, ...CONTORNO(3)}}>
        <div style={{position: 'absolute', inset: 0, background: `linear-gradient(112deg, transparent ${sheen - 18}%, rgba(255,255,255,0.42) ${sheen}%, transparent ${sheen + 18}%)`, pointerEvents: 'none'}} />
        <span style={{position: 'relative'}}>{texto}</span>
      </div>
    </div>
  );
};

export const NumeroHumano: React.FC<{
  texto: string;
  sub?: string | null;
  dur: number;
  sobreVotos?: boolean;
  memeLado?: 'left' | 'right' | null;
  temBalao?: boolean;
  topo?: number;
}> = ({texto, sub, dur, sobreVotos, memeLado = null, temBalao = false, topo}) => {
  const f = useCurrentFrame();
  const e = interpolate(f, [0, 7], [2.2, 1], cl);
  const o = interpolate(f, [0, 4, dur - 8, dur], [0, 1, 1, 0], cl);
  if (sobreVotos) {
    return (
      <div style={{position: 'absolute', left: memeLado === 'left' ? 464 : 40, right: memeLado === 'right' ? 464 : 40, bottom: temBalao ? 310 : 28, display: 'flex', justifyContent: 'center', opacity: o, pointerEvents: 'none'}}>
        <div style={{...PAINEL, border: '5px solid #ffd84d', background: 'linear-gradient(180deg, rgba(16,24,48,0.96), rgba(8,12,26,0.98))', padding: '12px 54px 14px', textAlign: 'center', transform: `scale(${e})`, boxShadow: '0 16px 40px rgba(0,0,0,0.75), 0 0 36px rgba(255,216,77,0.28)'}}>
          <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 102, lineHeight: 0.98, color: '#ffd84d', WebkitTextStroke: '11px #000', paintOrder: 'stroke fill'}}>{texto}</div>
          {sub ? <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 34, color: '#f8fafc', WebkitTextStroke: '6px #000', paintOrder: 'stroke fill', marginTop: 4}}>{sub}</div> : null}
        </div>
      </div>
    );
  }
  return (
    <div style={{position: 'absolute', top: topo ?? (temBalao ? 156 : 196), left: memeLado === 'left' ? 500 : 40, right: memeLado === 'right' ? 500 : 40, textAlign: 'center', opacity: o, pointerEvents: 'none'}}>
      <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: memeLado ? 132 : 158, lineHeight: 1, color: '#ffd400', transform: `scale(${e})`, WebkitTextStroke: '16px #000', paintOrder: 'stroke fill'}}>{texto}</div>
      {sub ? <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: memeLado ? 38 : 44, color: '#fff', WebkitTextStroke: '8px #000', paintOrder: 'stroke fill', marginTop: 6}}>{sub}</div> : null}
    </div>
  );
};

// ---------- cartao de capitulo, ideia e fim de partida ----------
export const Capitulo: React.FC<{titulo: string; sub?: string; f: number; dur: number}> = ({titulo, sub, f, dur}) => {
  const {fps} = useVideoConfig();
  const e = spring({frame: f, fps, config: {damping: 13, stiffness: 150}});
  const out = interpolate(f, [dur - 18, dur], [1, 0], cl);
  const lineW = interpolate(f, [4, 24], [0, 100], cl);
  const sheen = interpolate(f, [8, 32], [-30, 130], cl);
  return (
    <div style={{position: 'absolute', inset: 0, background: `radial-gradient(ellipse at 50% 45%, rgba(7,12,28,${0.48 * e * out}), rgba(3,6,16,${0.72 * e * out}))`, display: 'flex', alignItems: 'center', justifyContent: 'center', pointerEvents: 'none', opacity: out}}>
      <div style={{position: 'relative', overflow: 'hidden', ...PAINEL, border: '6px solid #ffd84d', padding: '24px 72px 26px', textAlign: 'center', transform: `scale(${0.72 + 0.28 * e}) translateY(${(1 - e) * 24}px)`, boxShadow: '0 22px 60px rgba(0,0,0,0.75), 0 0 44px rgba(255,216,77,0.22)'}}>
        <div style={{position: 'absolute', inset: 0, background: `linear-gradient(110deg, transparent ${sheen - 15}%, rgba(255,255,255,0.22) ${sheen}%, transparent ${sheen + 15}%)`, pointerEvents: 'none'}} />
        {sub ? <div style={{fontFamily: FONTE, fontWeight: 800, fontSize: 28, color: '#cfe0ff', letterSpacing: 4 + 4 * e, position: 'relative'}}>{sub.toUpperCase()}</div> : null}
        <div style={{width: `${lineW}%`, maxWidth: 420, height: 4, borderRadius: 4, margin: '10px auto 12px', background: 'linear-gradient(90deg, transparent, #ffd84d, transparent)'}} />
        <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: titulo.length > 26 ? 58 : 74, color: '#ffd84d', ...CONTORNO(8), letterSpacing: 1, position: 'relative'}}>{titulo.toUpperCase()}</div>
      </div>
    </div>
  );
};

export const Ideia: React.FC<{autor: string; oque?: string; f: number; dur: number}> = ({autor, oque, f, dur}) => {
  const {fps} = useVideoConfig();
  const e = spring({frame: f, fps, config: {damping: 13, stiffness: 170}});
  return (
    <div style={{position: 'absolute', left: 24, bottom: 36, transform: `translateX(${(1 - e) * -520}px)`, opacity: interpolate(f, [dur - 8, dur], [1, 0], cl), pointerEvents: 'none'}}>
      <div style={{display: 'flex', alignItems: 'center', gap: 12, background: '#fff', border: '5px solid #000', borderRadius: 16, padding: '6px 18px 6px 10px', boxShadow: '0 8px 0 #0008', transform: 'rotate(-2deg)'}}>
        <svg width={46} height={46} viewBox="0 0 24 24">
          <path d="M12 2a7 7 0 0 0-4 12.7V17h8v-2.3A7 7 0 0 0 12 2z" fill="#ffd84d" stroke="#000" strokeWidth={1.6} />
          <path d="M9 19.5h6M10 22h4" stroke="#000" strokeWidth={1.8} strokeLinecap="round" />
        </svg>
        <div>
          <div style={{fontFamily: FONTE, fontWeight: 800, fontSize: 17, color: '#555', letterSpacing: 1, lineHeight: 1}}>{oque ? `${oque.toUpperCase()} · ` : ''}IDEIA DE</div>
          <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 28, color: '#111', lineHeight: 1.1}}>{autor}</div>
        </div>
      </div>
    </div>
  );
};

export const FimPartida: React.FC<{titulo: string; sub?: string; cor?: string; f: number; dur: number}> = ({titulo, sub, cor = '#ffd84d', f, dur}) => {
  const {fps} = useVideoConfig();
  const e = spring({frame: f, fps, config: {damping: 11, stiffness: 135}});
  const fadeIn = Math.min(1, f / 8);
  const fadeOut = interpolate(f, [dur - 10, dur], [1, 0], cl);
  const barH = Math.round(78 * e);
  const ruleW = interpolate(f, [5, 22], [0, 760], cl);
  const glow = 0.25 + 0.1 * Math.sin(f / 7);
  return (
    <div style={{position: 'absolute', inset: 0, background: `radial-gradient(ellipse at 50% 50%, rgba(6,10,24,${0.97 * fadeIn}), rgba(2,4,12,${0.995 * fadeIn}))`, backdropFilter: `blur(${Math.round(18 * fadeIn)}px)`, display: 'flex', alignItems: 'center', justifyContent: 'center', opacity: fadeOut}}>
      <div style={{position: 'absolute', left: 0, right: 0, top: 0, height: barH, background: '#02040a', borderBottom: `3px solid ${cor}66`}} />
      <div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: barH, background: '#02040a', borderTop: `3px solid ${cor}66`}} />
      <div style={{position: 'absolute', width: 1100, height: 340, borderRadius: '50%', background: `radial-gradient(circle, ${cor}${Math.round(glow * 255).toString(16).padStart(2, '0')}, transparent 70%)`, filter: 'blur(24px)', pointerEvents: 'none'}} />
      <div style={{position: 'relative', textAlign: 'center', padding: '0 80px', transform: `scale(${0.62 + 0.38 * e})`}}>
        <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 132, color: cor, ...CONTORNO(16), lineHeight: 1.02, letterSpacing: 2, textShadow: `0 0 42px ${cor}66`}}>{titulo.toUpperCase()}</div>
        <div style={{width: ruleW, height: 6, borderRadius: 6, margin: '18px auto 16px', background: `linear-gradient(90deg, transparent, ${cor}, transparent)`}} />
        {sub ? <div style={{fontFamily: FONTE, fontWeight: 800, fontSize: 42, color: '#f1f5f9', ...CONTORNO(8), letterSpacing: 0.5}}>{sub}</div> : null}
      </div>
    </div>
  );
};

// ---------- transicoes proprias (o corte cai no quadro 22) ----------
export const DUR_TRANS_HUMANO = 44;
export type TipoTransicao = 'duto' | 'alarme' | 'reator' | 'o2' | 'corte_ia';

export const TransicaoHumano: React.FC<{tipo: TipoTransicao; f: number}> = ({tipo, f}) => {
  const k = f <= 22 ? interpolate(f, [0, 16], [0, 1], cl) : interpolate(f, [26, 44], [1, 0], cl);
  const e = k * k * (3 - 2 * k);

  if (tipo === 'reator') {
    return (
      <div style={{position: 'absolute', inset: 0, overflow: 'hidden', pointerEvents: 'none'}}>
        {[0, 1, 2, 3, 4, 5].map((i) => (
          <div key={i} style={{position: 'absolute', left: -200, width: 2400, top: i * 180, height: 181, background: i % 2 ? '#b91c1c' : '#18090c', transform: `translateX(${(i % 2 ? 1 : -1) * (1 - e) * 2400}px) skewX(-12deg)`, borderTop: '8px solid #fbbf24', borderBottom: '8px solid #000'}} />
        ))}
        <div style={{position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', opacity: e, gap: 10}}>
          <div style={{display: 'flex', alignItems: 'center', gap: 22}}>
            <IconeAlerta size={94} cor="#ffd84d" />
            <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 118, color: '#ffd84d', ...CONTORNO(16), letterSpacing: 3}}>REATOR CRÍTICO!</div>
          </div>
          <div style={{fontFamily: FONTE, fontWeight: 800, fontSize: 40, color: '#fff', ...CONTORNO(8)}}>FUSÃO EM ANDAMENTO · DOIS PAINÉIS</div>
        </div>
      </div>
    );
  }

  if (tipo === 'o2') {
    return (
      <div style={{position: 'absolute', inset: 0, overflow: 'hidden', pointerEvents: 'none'}}>
        {[0, 1, 2, 3, 4, 5].map((i) => (
          <div key={i} style={{position: 'absolute', left: -200, width: 2400, top: i * 180, height: 181, background: i % 2 ? '#c4142c' : '#082032', transform: `translateX(${(i % 2 ? 1 : -1) * (1 - e) * 2400}px) skewX(-12deg)`, borderTop: '8px solid #22d3ee', borderBottom: '8px solid #000'}} />
        ))}
        <div style={{position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', opacity: e}}>
          <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 118, color: '#22d3ee', ...CONTORNO(16), letterSpacing: 3}}>SABOTAGEM O2!</div>
          <div style={{fontFamily: FONTE, fontWeight: 800, fontSize: 40, color: '#fff', ...CONTORNO(8), marginTop: 6}}>OXIGÊNIO ACABANDO · DOIS PAINÉIS</div>
        </div>
      </div>
    );
  }

  if (tipo === 'alarme') {
    return (
      <div style={{position: 'absolute', inset: 0, overflow: 'hidden', pointerEvents: 'none'}}>
        {[0, 1, 2, 3, 4, 5].map((i) => (
          <div key={i} style={{position: 'absolute', left: -200, width: 2400, top: i * 180, height: 181, background: i % 2 ? '#d81818' : '#ffd23a', transform: `translateX(${(i % 2 ? 1 : -1) * (1 - e) * 2400}px) skewX(-12deg)`, borderTop: '8px solid #000', borderBottom: '8px solid #000'}} />
        ))}
        <div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', opacity: e, fontFamily: FONTE, fontWeight: 900, fontSize: 130, color: '#fff', ...CONTORNO(18)}}>REUNIÃO!</div>
      </div>
    );
  }

  if (tipo === 'corte_ia') {
    return (
      <div style={{position: 'absolute', inset: 0, overflow: 'hidden', pointerEvents: 'none'}}>
        <div style={{position: 'absolute', left: -200, width: 2400, top: 0, height: 1080, background: 'linear-gradient(135deg, #0b1428, #1e1b4b)', transform: `translateX(${(1 - e) * 2400}px) skewX(-10deg)`, borderLeft: '12px solid #a855f7', opacity: e}} />
        <div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 18, opacity: e}}>
          <IconeCamera size={68} cor="#c084fc" />
          <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 78, color: '#f3e8ff', ...CONTORNO(12), letterSpacing: 2}}>ENQUANTO ISSO</div>
        </div>
      </div>
    );
  }

  // grade de duto
  const ripas = (
    <svg width={1920} height={560} viewBox="0 0 1920 560">
      <rect width={1920} height={560} fill="#3d4a44" stroke="#000" strokeWidth={14} />
      {Array.from({length: 7}).map((_, i) => (
        <rect key={i} x={60} y={36 + i * 72} width={1800} height={40} rx={12} fill="#1c2420" stroke="#000" strokeWidth={8} />
      ))}
      {[30, 1890].map((x) =>
        [30, 530].map((y) => <circle key={`${x}${y}`} cx={x} cy={y} r={13} fill="#9aa8a0" stroke="#000" strokeWidth={5} />)
      )}
    </svg>
  );
  return (
    <div style={{position: 'absolute', inset: 0, overflow: 'hidden', pointerEvents: 'none'}}>
      <div style={{position: 'absolute', left: 0, top: -560 + e * 550}}>{ripas}</div>
      <div style={{position: 'absolute', left: 0, top: 1080 - e * 550}}>{ripas}</div>
    </div>
  );
};
