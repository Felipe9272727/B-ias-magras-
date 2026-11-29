// "Quem é o Humano?" — vídeo longo. Mesa redonda 3D (Mesa3D) + sobreposições 2D, tudo vindo de public/humano/timeline.json
// (gerado por video/scripts/build_timeline_humano.py). Sem áudio aqui: a faixa é montada fora (render --muted).
import React, {useEffect, useState} from 'react';
import {AbsoluteFill, CalculateMetadataFunction, continueRender, delayRender, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {Gif} from '@remotion/gif';
import {Mesa3D, MesaPersistente, camPadrao, misturarCam, corDe, Cam, SKINS} from './Mesa3D';
import {fontsReady} from '../fonts';

export type Ov = {tipo: string; ini: number; dur: number; [k: string]: any};
export type Estado = {ini: number; fim: number; falando?: number | null; olhar?: number | null; gestos?: Record<number, string>; votos?: Record<number, number>; kIni?: number; kDur?: number; humano?: number | null; tensao?: number; apagados?: number[]};
export type Timeline = {fps: number; dur: number; cams: {ini: number; nome: string}[]; estados: Estado[]; ovs: Ov[]; hud: {ini: number; fim: number; felipe: number; partida: string; rodada?: string}[]; elencos?: {ini: number; fim: number; mapa: Record<number, string>}[]};

const F = 'Poppins, "Noto Sans CJK SC", "Noto Sans CJK JP", sans-serif';
const MONO = '"JetBrains Mono", monospace';
const BG = 'rgba(8,12,24,0.92)';

export const calcHumano: CalculateMetadataFunction<{tl?: Timeline; ini?: number; fim?: number}> = async ({props}) => {
  const tl: Timeline = await fetch(staticFile('humano/timeline.json')).then((r) => r.json());
  return {durationInFrames: tl.dur, props: {...props, tl}};
};

const ultimo = <T extends {ini: number}>(l: T[], f: number) => {
  let r: T | null = null;
  for (const x of l) { if (x.ini <= f) r = x; else break; }
  return r;
};

function camera(tl: Timeline, f: number): Cam {
  // segmento atual e anterior; mistura de 20 quadros na troca; t = f (deriva contínua)
  let i = 0;
  for (let k = 0; k < tl.cams.length; k++) if (tl.cams[k].ini <= f) i = k;
  const atual = tl.cams[i];
  const c = camPadrao(atual.nome, f);
  const desde = f - atual.ini;
  // deriva lenta: aproxima 6% ao longo do segmento
  const zoom = Math.min(1, desde / 300) * 0.06;
  c.pos = c.pos.map((v, j) => v + (c.alvo[j] - v) * zoom) as [number, number, number];
  if (i > 0 && desde < 20) return misturarCam(camPadrao(tl.cams[i - 1].nome, f), c, desde / 20);
  return c;
}

const camOmbro = (tl: Timeline, f: number) => {
  const c = ultimo(tl.cams, f);
  return c && c.nome.startsWith('ombro:') ? +c.nome.split(':')[1] : null;
};

// ---------------------------------------------------------------- sobreposições
const entra = (f: number, dur: number, fps: number) => {
  const a = spring({frame: f, fps, config: {damping: 14, stiffness: 160}});
  const s = interpolate(f, [dur - 8, dur], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return {a, s};
};
const digitado = (texto: string, f: number, dur: number) => {
  const n = Math.ceil(interpolate(f, [4, Math.max(6, dur * 0.8)], [0, texto.length], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}));
  return texto.slice(0, n);
};

const Balao: React.FC<{o: Ov; f: number}> = ({o, f}) => {
  const {fps} = useVideoConfig();
  const {a, s} = entra(f, o.dur, fps);
  const cor = SKINS[o.ia]?.visor ?? corDe(o.n);
  const pens = o.sub === 'pensamento';
  const rot = {resposta: 'RESPOSTA', fala: 'FALA NA MESA', pensamento: 'PENSAMENTO SECRETO', voto: 'VOTO SECRETO'}[o.sub as string] ?? '';
  return (
    <div style={{position: 'absolute', left: 120, right: 120, bottom: 70, opacity: s, transform: `translateY(${(1 - a) * 60}px)`}}>
      <div style={{background: pens ? 'rgba(30,16,48,0.94)' : BG, border: `5px ${pens ? 'dashed' : 'solid'} ${cor}`, borderRadius: pens ? 60 : 26, padding: '26px 40px 30px', boxShadow: `0 0 40px ${cor}66`}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 18, marginBottom: 10}}>
          <div style={{background: cor, color: '#0b1020', fontFamily: F, fontWeight: 900, fontSize: 40, borderRadius: 14, padding: '2px 18px'}}>J{o.n}</div>
          <div style={{fontFamily: F, fontWeight: 800, fontSize: 40, color: '#fff'}}>{o.ia}</div>
          <div style={{fontFamily: F, fontWeight: 800, fontSize: 28, color: pens ? '#d8b4fe' : '#94a3b8', marginLeft: 'auto', letterSpacing: 2}}>{rot}{pens ? ' · SÓ VOCÊ VÊ' : ''}</div>
        </div>
        <div style={{fontFamily: F, fontWeight: 600, fontSize: 46, lineHeight: 1.3, color: pens ? '#f3e8ff' : '#f1f5f9', fontStyle: pens ? 'italic' : 'normal'}}>{digitado(o.texto, f, o.dur)}{o.mudo ? <span style={{color: '#94a3b8', fontSize: 34, marginLeft: 20}}>(silêncio)</span> : null}</div>
      </div>
    </div>
  );
};

// nuvem de pensamento do Felipe (ícone de nuvem em SVG, nunca emoji)
const Nuvem: React.FC<{cor: string}> = ({cor}) => (
  <svg width="70" height="50" viewBox="0 0 70 50"><path d="M18 42 Q4 42 6 30 Q2 16 18 16 Q22 4 36 6 Q50 2 54 16 Q68 16 64 30 Q68 42 52 42 Z" fill={cor} /></svg>
);
const Pensa: React.FC<{o: Ov; f: number}> = ({o, f}) => {
  const {fps} = useVideoConfig();
  const {a, s} = entra(f, o.dur, fps);
  return (
    <div style={{position: 'absolute', left: 110, top: 150, width: 1150, opacity: s, transform: `scale(${0.85 + a * 0.15})`, transformOrigin: 'left top'}}>
      <div style={{background: 'rgba(255,255,255,0.96)', borderRadius: 70, padding: '30px 46px', boxShadow: '0 10px 50px #0008', position: 'relative'}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 14, marginBottom: 6}}>
          <Nuvem cor="#ef4444" />
          <div style={{fontFamily: F, fontWeight: 900, fontSize: 32, color: '#ef4444', letterSpacing: 2}}>EU PENSANDO{o.n ? ` (J${o.n})` : ''}</div>
        </div>
        <div style={{fontFamily: F, fontWeight: 700, fontSize: 48, lineHeight: 1.28, color: '#111827', fontStyle: 'italic'}}>{digitado(o.texto, f, o.dur)}</div>
      </div>
      {[0, 1, 2].map((i) => <div key={i} style={{position: 'absolute', left: 80 + i * 46, top: '100%', marginTop: 14 + i * 22, width: 34 - i * 9, height: 34 - i * 9, borderRadius: '50%', background: 'rgba(255,255,255,0.96)'}} />)}
    </div>
  );
};

const Digita: React.FC<{o: Ov; f: number}> = ({o, f}) => {
  const {fps} = useVideoConfig();
  const {a, s} = entra(f, o.dur, fps);
  const k = interpolate(f, [o.dur * 0.35, o.dur * 0.35 + 12], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <div style={{position: 'absolute', left: 100, right: 100, bottom: 60, display: 'flex', gap: 30, alignItems: 'stretch', opacity: s, transform: `translateY(${(1 - a) * 60}px)`}}>
      <div style={{flex: 1, background: '#111827f2', border: '5px solid #ef4444', borderRadius: 24, padding: '20px 30px'}}>
        <div style={{fontFamily: F, fontWeight: 900, fontSize: 30, color: '#ef4444', letterSpacing: 2, marginBottom: 8}}>O QUE EU DIGITEI (J{o.n})</div>
        <div style={{fontFamily: MONO, fontWeight: 500, fontSize: 38, color: '#fecaca', lineHeight: 1.3}}>{digitado(o.antes, f, o.dur * 0.4)}</div>
      </div>
      <div style={{alignSelf: 'center', opacity: k}}>
        <svg width="70" height="70" viewBox="0 0 70 70"><path d="M8 35 H52 M38 18 L56 35 L38 52" stroke="#fbbf24" strokeWidth="9" fill="none" strokeLinecap="round" strokeLinejoin="round" /></svg>
      </div>
      <div style={{flex: 1, background: '#0f172af2', border: '5px solid #22c55e', borderRadius: 24, padding: '20px 30px', opacity: k, transform: `scale(${0.9 + k * 0.1})`}}>
        <div style={{fontFamily: F, fontWeight: 900, fontSize: 30, color: '#22c55e', letterSpacing: 2, marginBottom: 8}}>O QUE APARECEU NA MESA</div>
        <div style={{fontFamily: F, fontWeight: 600, fontSize: 38, color: '#dcfce7', lineHeight: 1.3, display: 'flex', alignItems: 'center', gap: 16}}>{o.depois}{o.icone === 'carinha_lingua' ? <CarinhaLingua /> : null}</div>
      </div>
    </div>
  );
};

// "Fui pego" no log tem um emoji de língua de fora: aqui é desenhado em SVG (regra do canal: nada de emoji no vídeo)
const CarinhaLingua: React.FC = () => (
  <svg width="64" height="64" viewBox="0 0 64 64">
    <circle cx="32" cy="32" r="29" fill="#fbbf24" stroke="#b45309" strokeWidth="3" />
    <path d="M17 24 l8 4 l-8 4" stroke="#422006" strokeWidth="4" fill="none" strokeLinecap="round" strokeLinejoin="round" />
    <circle cx="44" cy="27" r="4.5" fill="#422006" />
    <path d="M18 40 Q32 48 46 40" stroke="#422006" strokeWidth="4" fill="none" strokeLinecap="round" />
    <path d="M30 43 Q30 56 37 56 Q44 56 43 43 Z" fill="#f43f5e" stroke="#9f1239" strokeWidth="2" />
  </svg>
);

const Pergunta: React.FC<{o: Ov; f: number}> = ({o, f}) => {
  const a = interpolate(f, [0, 10], [0, 1], {extrapolateRight: 'clamp'});
  return (
    <div style={{position: 'absolute', top: 26, left: 0, right: 0, display: 'flex', justifyContent: 'center', opacity: a}}>
      <div style={{background: BG, border: '3px solid #fbbf24', borderRadius: 18, padding: '10px 30px', maxWidth: 1500, display: 'flex', gap: 18, alignItems: 'center'}}>
        <div style={{fontFamily: F, fontWeight: 900, fontSize: 26, color: '#fbbf24', whiteSpace: 'nowrap'}}>{o.rotulo}</div>
        <div style={{fontFamily: F, fontWeight: 700, fontSize: 32, color: '#fff'}}>{o.texto}</div>
      </div>
    </div>
  );
};

const Selo: React.FC<{o: Ov; f: number}> = ({o, f}) => {
  const {fps} = useVideoConfig();
  const {a, s} = entra(f, o.dur, fps);
  const cor = o.cor ?? '#ef4444';
  return (
    <div style={{position: 'absolute', right: 110, top: 190, opacity: s, transform: `rotate(-8deg) scale(${2.2 - a * 1.2})`}}>
      <div style={{border: `9px solid ${cor}`, borderRadius: 18, padding: '10px 34px', color: cor, fontFamily: F, fontWeight: 900, fontSize: 64, letterSpacing: 3, background: 'rgba(10,10,20,0.75)', textShadow: '0 0 20px #0008', maxWidth: 900, textAlign: 'center', lineHeight: 1.05}}>{o.texto}</div>
    </div>
  );
};

const Meme: React.FC<{o: Ov; f: number}> = ({o, f}) => {
  const {fps} = useVideoConfig();
  const {a, s} = entra(f, o.dur, fps);
  const W = 560, H = Math.round(560 * (o.h / o.w));
  return (
    <div style={{position: 'absolute', right: 110, top: 470 - H / 2, width: W, height: H, opacity: s, transform: `scale(${a}) rotate(3deg)`, border: '8px solid #fff', borderRadius: 18, overflow: 'hidden', boxShadow: '0 12px 50px #000a'}}>
      <Gif src={staticFile(o.src)} width={W} height={H} fit="cover" style={{width: '100%', height: '100%'}} />
    </div>
  );
};

const Numero: React.FC<{o: Ov; f: number}> = ({o, f}) => {
  const {fps} = useVideoConfig();
  const {a, s} = entra(f, o.dur, fps);
  return (
    <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', opacity: s}}>
      <div style={{fontFamily: F, fontWeight: 900, fontSize: 210, color: o.cor ?? '#fbbf24', transform: `scale(${a})`, textShadow: '0 0 60px #000, 0 8px 0 #0008', lineHeight: 1}}>{o.texto}</div>
      {o.legenda ? <div style={{fontFamily: F, fontWeight: 800, fontSize: 52, color: '#fff', marginTop: 10, background: BG, padding: '6px 30px', borderRadius: 14, opacity: a}}>{o.legenda}</div> : null}
    </AbsoluteFill>
  );
};

const Cartao: React.FC<{o: Ov; f: number}> = ({o, f}) => {
  const {fps} = useVideoConfig();
  const {a, s} = entra(f, o.dur, fps);
  const regra = o.tipo === 'regra';
  return (
    <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', background: `rgba(3,6,14,${0.55 * s})`, opacity: s}}>
      <div style={{transform: `translateY(${(1 - a) * 80}px)`, background: BG, border: `6px solid ${regra ? '#22d3ee' : '#fbbf24'}`, borderRadius: 30, padding: '40px 70px', maxWidth: 1500, textAlign: 'center', boxShadow: `0 0 80px ${regra ? '#22d3ee55' : '#fbbf2455'}`}}>
        <div style={{fontFamily: F, fontWeight: 900, fontSize: 40, letterSpacing: 6, color: regra ? '#22d3ee' : '#fbbf24'}}>{regra ? 'REGRA NOVA' : o.sobre ?? ''}</div>
        <div style={{fontFamily: F, fontWeight: 900, fontSize: regra ? 64 : 96, color: '#fff', lineHeight: 1.12, marginTop: 14}}>{o.texto}</div>
      </div>
    </AbsoluteFill>
  );
};

const Placar: React.FC<{o: Ov; f: number}> = ({o, f}) => {
  const {fps} = useVideoConfig();
  const {a, s} = entra(f, o.dur, fps);
  const cont: [string, number][] = Object.entries(o.contagem as Record<string, number>).sort((x, y) => y[1] - x[1]);
  const max = Math.max(...cont.map((c) => c[1]));
  return (
    <div style={{position: 'absolute', left: 90, top: 200, width: 470, opacity: s, transform: `translateX(${(1 - a) * -80}px)`, background: BG, borderRadius: 24, padding: '20px 26px', border: '3px solid #334155'}}>
      <div style={{fontFamily: F, fontWeight: 900, fontSize: 32, color: '#fbbf24', letterSpacing: 3, marginBottom: 12}}>VOTAÇÃO FINAL</div>
      {cont.map(([n, v], i) => {
        const k = interpolate(f, [10 + i * 8, 30 + i * 8], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
        const hum = +n === o.humano;
        return (
          <div key={n} style={{display: 'flex', alignItems: 'center', gap: 12, margin: '8px 0'}}>
            <div style={{width: 70, fontFamily: F, fontWeight: 900, fontSize: 32, color: corDe(+n)}}>J{n}</div>
            <div style={{flex: 1, height: 34, background: '#1e293b', borderRadius: 10, overflow: 'hidden'}}>
              <div style={{width: `${(v / max) * 100 * k}%`, height: '100%', background: hum && o.revela ? '#ef4444' : corDe(+n)}} />
            </div>
            <div style={{width: 40, fontFamily: F, fontWeight: 900, fontSize: 34, color: '#fff', textAlign: 'right'}}>{Math.round(v * k)}</div>
          </div>
        );
      })}
    </div>
  );
};

const Hud: React.FC<{h: Timeline['hud'][0]}> = ({h}) => (
  <div style={{position: 'absolute', right: 40, top: 110, display: 'flex', gap: 12, alignItems: 'center'}}>
    {h.felipe ? <div style={{background: '#ef4444', borderRadius: 14, padding: '8px 18px', fontFamily: F, fontWeight: 900, fontSize: 28, color: '#fff'}}>EU SOU O J{h.felipe}</div> : null}
  </div>
);

const PCard: React.FC<{o: Ov; f: number}> = ({o, f}) => {
  const {fps} = useVideoConfig();
  const {a, s} = entra(f, o.dur, fps);
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: 300, display: 'flex', justifyContent: 'center', opacity: s}}>
      <div style={{transform: `scale(${0.7 + a * 0.3})`, background: BG, border: '6px solid #fbbf24', borderRadius: 30, padding: '30px 60px', maxWidth: 1500, textAlign: 'center', boxShadow: '0 0 80px #fbbf2455'}}>
        <div style={{fontFamily: F, fontWeight: 900, fontSize: 34, letterSpacing: 5, color: '#fbbf24'}}>{o.rotulo}</div>
        <div style={{fontFamily: F, fontWeight: 900, fontSize: 70, color: '#fff', lineHeight: 1.15, marginTop: 10}}>{o.texto}</div>
      </div>
    </div>
  );
};

const COMP: Record<string, React.FC<{o: Ov; f: number}>> = {pcard: PCard, balao: Balao, pensa: Pensa, digita: Digita, pergunta: Pergunta, selo: Selo, meme: Meme, numero: Numero, regra: Cartao, cap: Cartao, placar: Placar};

export const HumanoVideo: React.FC<{tl?: Timeline; ini?: number}> = ({tl, ini}) => {
  const f0 = useCurrentFrame();
  const f = f0 + (ini ?? 0);  // render em partes: a parte começa em ini
  const {width, height} = useVideoConfig();
  const [h] = useState(() => delayRender('fontes'));
  useEffect(() => { fontsReady.then(() => continueRender(h)); }, [h]);
  if (!tl) return null;
  const e = tl.estados.find((x) => x.ini <= f && f < x.fim) ?? ({} as Estado);
  const kVotos = e.votos ? interpolate(f, [e.kIni ?? e.ini, (e.kIni ?? e.ini) + (e.kDur ?? 60)], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}) : 0;
  const hud = tl.hud.find((x) => x.ini <= f && f < x.fim);
  const elenco = tl.elencos?.find((x) => x.ini <= f && f < x.fim)?.mapa;
  // escala: o layout é pensado em 1920x1080
  const esc = width / 1920;
  return (
    <AbsoluteFill style={{background: '#05070d'}}>
      <Mesa3D width={width} height={height} t={f} camera={camera(tl, f)} falando={e.falando ?? null} olhar={e.olhar} gestos={e.gestos} votos={e.votos} kVotos={kVotos} humano={e.humano} tensao={e.tensao} apagados={e.apagados} semRotuloDe={camOmbro(tl, f)} elenco={elenco} />
      <MesaPersistente />
      <AbsoluteFill style={{width: 1920, height: 1080, transform: `scale(${esc})`, transformOrigin: 'top left'}}>
        {hud ? <Hud h={hud} /> : null}
        {tl.ovs.filter((o) => o.ini <= f && f < o.ini + o.dur).map((o, i) => {
          const C = COMP[o.tipo];
          return C ? <C key={o.tipo + o.ini + i} o={o} f={f - o.ini} /> : null;
        })}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
