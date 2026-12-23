import React, {useLayoutEffect, useRef, useState} from 'react';
import {AbsoluteFill, Audio, Composition, continueRender, delayRender, registerRoot, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {fontsReady} from '../fonts';
import {monta, montaProva} from './cena';
import {ALIVIO, CADEIRA, CORRIMAO, DUR, FIM, PANELAS, PORTA, REVELA, ROLA} from './coreografia';
import {CFG, DUR_E, montaEscada} from './escada';
import {montaElenco} from './provador';
import {DUR_D, FILA, montaDesfile, QUEM} from './desfile';
import {clamp, rnd} from './obra';
import {CenaR, CFG_N, montaNoite} from './noite';
import roteiro from './roteiro.json';
import {Palco} from './palco';
import {Letreiros} from './letreiros';
type P = {tempos?: number[]; prova?: boolean; escada?: boolean; elenco?: boolean; desfile?: boolean; noite?: boolean; som?: boolean; largura?: number};
const ROT = roteiro as unknown as {cenas: CenaR[]}, DUR_N = ROT.cenas.reduce((a, c) => Math.max(a, c.t + c.d), 0);
const Tela: React.FC<{t: number; prova?: boolean; escada?: boolean; elenco?: boolean; desfile?: boolean; noite?: boolean; largura: number}> = ({t, prova, escada, elenco, desfile, noite, largura}) => {
  const ref = useRef<HTMLCanvasElement>(null), dir = useRef<((t: number) => void) | null>(null); const [ok, setOk] = useState(false); const [h] = useState(() => delayRender('palco', {timeoutInMilliseconds: 240000})); const {width, height} = useVideoConfig();
  useLayoutEffect(() => { fontsReady.then(() => { const p = new Palco(ref.current!, largura, Math.round((largura * height) / width), noite ? CFG_N : escada || elenco || desfile ? CFG : {}); dir.current = (noite ? (q: Palco) => montaNoite(q, ROT) : desfile ? montaDesfile : elenco ? montaElenco : escada ? montaEscada : prova ? montaProva : monta)(p); dir.current(t); setOk(true); requestAnimationFrame(() => continueRender(h)); }); }, []); useLayoutEffect(() => { if (ok) dir.current!(t); }, [t, ok]);
  return <canvas ref={ref} style={{position: 'absolute', width, height, display: 'block'}} />;
};
/** letra de gibi: estoura, treme e some */
const Som: React.FC<{t: number; de: number; ate: number; x: number; y: number; s: number; g?: number; c: string; c2?: string; txt: string}> = ({t, de, ate, x, y, s, g = 0, c, c2 = '#120b1c', txt}) => {
  if (t < de || t > ate) return null; const u = t - de, k = u < 0.09 ? 0.4 + (u / 0.09) * 0.85 : 1 + 0.25 * Math.exp(-(u - 0.09) * 12), f = clamp((ate - t) / 0.12), q = Math.floor(t * 12); const dx = (rnd(q) - 0.5) * 5 * Math.exp(-u * 3), dy = (rnd(q + 9) - 0.5) * 5 * Math.exp(-u * 3);
  return <g transform={`translate(${x + dx} ${y + dy}) rotate(${g}) scale(${k * (0.7 + 0.3 * f)})`} opacity={f} style={{fontFamily: 'Bangers', fontSize: s, textAnchor: 'middle', letterSpacing: s * 0.03}}><text x={s * 0.06} y={s * 0.07} fill={c2} stroke={c2} strokeWidth={s * 0.2} strokeLinejoin="round">{txt}</text><text fill="#fff" stroke="#fff" strokeWidth={s * 0.13} strokeLinejoin="round">{txt}</text><text fill={c} stroke={c2} strokeWidth={s * 0.05} paintOrder="stroke" strokeLinejoin="round">{txt}</text></g>;
};
const Letras: React.FC<{t: number}> = ({t}) => {
  const susto = t > 11.42 && t < 12.2; const n = 46; return <AbsoluteFill><svg viewBox="0 0 1920 1080" width="100%" height="100%">
    {susto ? <g opacity={clamp((12.2 - t) / 0.2) * 0.92}>{Array.from({length: n}, (_, i) => { const q = Math.floor(t * 15), a = ((i + rnd(i + q * 7) * 0.7) / n) * Math.PI * 2, r = 560 + rnd(i * 3 + q) * 210, w = 0.012 + rnd(i + q * 3) * 0.02; const pt = (an: number, ra: number) => `${960 + Math.cos(an) * ra * 1.25},${540 + Math.sin(an) * ra * 0.8}`; return <polygon key={i} points={`${pt(a, r)} ${pt(a - w, 1500)} ${pt(a + w, 1500)}`} fill="#0b0714" />; })}</g> : null}
    <Som t={t} de={0.7} ate={3.55} x={960} y={985} s={128} c="#ffc93c" txt="O CRIME NA POUSADA" /><Som t={t} de={3.74} ate={4.7} x={1420} y={250} s={210} g={-9} c="#7fd0ff" txt="CABRUM!" /><Som t={t} de={9.45} ate={10.5} x={400} y={300} s={104} g={-12} c="#e8dcc0" txt="NHÉÉÉC..." /><Som t={t} de={11.42} ate={12.32} x={400} y={215} s={175} g={-9} c="#ff5a4a" txt="AAAAAH!" />
    <Som t={t} de={CORRIMAO + 0.1} ate={14.45} x={400} y={930} s={140} g={9} c="#8ee07a" txt="UIIIIII!" /><Som t={t} de={CADEIRA + 0.12} ate={CADEIRA + 0.85} x={1380} y={860} s={150} g={8} c="#ffb03c" txt="CRÁC!" /><Som t={t} de={PANELAS + 0.42} ate={PANELAS + 1.15} x={700} y={230} s={150} g={-6} c="#d9e6f2" txt="BLÉIM! CLANG!" /><Som t={t} de={ROLA + 0.28} ate={ROLA + 1} x={1330} y={880} s={160} g={6} c="#7fd0ff" txt="SPLÓSH!" /><Som t={t} de={PORTA + 0.17} ate={PORTA + 0.95} x={470} y={300} s={200} g={-6} c="#ffb03c" txt="BAM!" />
    <Som t={t} de={ALIVIO + 0.12} ate={REVELA - 0.02} x={520} y={300} s={128} g={-7} c="#e8dcc0" txt="UFA..." /><Som t={t} de={19.32} ate={19.98} x={1010} y={250} s={140} g={-10} c="#e8dcc0" txt="VUP!" />{[25.2, 26.4].map((a, i) => <Som key={a} t={t} de={a} ate={a + 0.8} x={430} y={900} s={84 + i * 14} g={-5} c="#c9c2e0" txt="TUM TUM" />)}
    {t > FIM ? <><Som t={t} de={30.45} ate={DUR + 1} x={960} y={400} s={150} c="#ffc93c" txt="8 IAS. 1 CULPADA." /><Som t={t} de={31.25} ate={DUR + 1} x={960} y={650} s={190} g={-3} c="#ff5a4a" txt="TODAS MENTEM." /></> : null}
  </svg></AbsoluteFill>;
};
const LetrasDesfile: React.FC<{t: number}> = ({t}) => <AbsoluteFill><svg viewBox="0 0 1920 1080" width="100%" height="100%">
  {QUEM.map((q, i) => <g key={q.n}><Som t={t} de={q.t + 0.12} ate={q.t + q.d - 0.04} x={q.lado} y={880} s={150} g={-4} c={q.cor} txt={q.ia} /><Som t={t} de={q.t + 0.3} ate={q.t + q.d - 0.04} x={q.lado + 14} y={985} s={74} g={-4} c="#ffffff" txt={q.papel} /></g>)}
  <Som t={t} de={FILA + 0.15} ate={FILA + 2.0} x={960} y={1010} s={130} c="#ffc93c" txt="8 IAS PRESAS NA POUSADA" /><Som t={t} de={FILA + 2.45} ate={DUR_D + 1} x={960} y={1010} s={140} g={-2} c="#ff5a4a" txt="UMA DELAS MATOU O DONO" />
</svg></AbsoluteFill>;
/** só desenha depois que as fontes chegam, porque mede as palavras */
const LetrasNoite: React.FC<{t: number}> = ({t}) => { const [ok, setOk] = useState(false); const [h] = useState(() => delayRender('letras')); useLayoutEffect(() => { fontsReady.then(() => { setOk(true); continueRender(h); }); }, []); return ok ? <Letreiros cenas={ROT.cenas} t={t} /> : null; };
const Cena: React.FC<P> = ({tempos, prova, escada, elenco, desfile, noite, som, largura = 1920}) => { const f = useCurrentFrame(), {fps} = useVideoConfig(); const t = tempos ? tempos[Math.min(f, tempos.length - 1)] : f / fps; return <AbsoluteFill style={{backgroundColor: '#000'}}><Tela t={t} prova={prova} escada={escada} elenco={elenco} desfile={desfile} noite={noite} largura={largura} />{noite ? <LetrasNoite t={t} /> : desfile ? <LetrasDesfile t={t} /> : prova || escada || elenco ? null : <Letras t={t} />}{som ? <Audio src={staticFile(escada ? 'pousada/escada.wav' : 'pousada/som.wav')} /> : null}</AbsoluteFill>; };
registerRoot(() => <><Composition id="Fuga" component={Cena} durationInFrames={Math.round(DUR * 60)} fps={60} width={1920} height={1080} defaultProps={{largura: 1920} as P} /><Composition id="Escada" component={Cena} durationInFrames={Math.round(DUR_E * 60)} fps={60} width={1920} height={1080} defaultProps={{largura: 1920, escada: true} as P} /><Composition id="Desfile" component={Cena} durationInFrames={Math.round(DUR_D * 60)} fps={60} width={1920} height={1080} defaultProps={{largura: 1920, desfile: true} as P} /><Composition id="Noite" component={Cena} durationInFrames={Math.round(DUR_N * 60)} fps={60} width={1920} height={1080} defaultProps={{largura: 960, noite: true} as P} /><Composition id="Lista" component={Cena} durationInFrames={1} fps={60} width={1920} height={1080} defaultProps={{tempos: [1], largura: 1920} as P} calculateMetadata={({props}) => ({durationInFrames: Math.max(1, (props as P).tempos?.length ?? 1)})} /></>);
