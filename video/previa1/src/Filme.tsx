import React, {useEffect, useState} from 'react';
import {AbsoluteFill, continueRender, delayRender, useCurrentFrame, useVideoConfig} from 'remotion';
import {Linha, Sobre} from './tipos';
import {ativos, entrada, Palco} from './Palco';
import {OlhoGrande, Olhos} from './Olho';
import {Barras, Curva, Final, Nomes} from './Povos';
import {Anos, Rascunho} from './Ano';
import {Frase} from './Frase';
import {Nome, Numero, Pensamento, Recado, Selo, Titulo} from './Textos';
import {Balanca, Deusas, Painel, Placar, SobreMapa} from './Telas';
import {AnoVolta, Canto, Chance, CorpoTexto, Dupla, Escada, QuemFala, Seculo, Tentativa} from './V6';
import {fontes} from './fontes';
import {sobe} from './tema';

const PlacarS: React.FC<{o: Sobre; t: number}> = ({o, t}) => <Placar o={o} t={t} dur={o.dur} />;
const COMP: Record<string, React.FC<{o: Sobre; t: number}>> = {frase: Frase, pensamento: Pensamento, recado: Recado, nome: Nome, selo: Selo, numero: Numero, titulo: Titulo, placar: PlacarS, olho_grande: OlhoGrande, seculo: Seculo, tentativa: Tentativa, chance: Chance, dupla: Dupla, ano_volta: AnoVolta};

/** de que lado da tela o bicho NÃO está (pela caixa do recorte, na câmera do momento) */
function livre(L: Linha, o: Sobre) { const p = L.planos[o.iP], c = p?.fonte.arq ? L.prof?.[p.fonte.arq]?.caixa : null; if (!c || L.prof![p.fonte.arq!].area > 0.6) return undefined; const a = p.camera?.de ?? [0.5, 0.5, 1], b = p.camera?.ate ?? a, z = (a[2] + b[2]) / 2, x = ((c[0] + c[2]) / 2 - (a[0] + b[0]) / 2) * z + 0.5; return o.tipo === 'nome' ? (x < 0.42 ? 'direita' : 'esquerda') : x > 0.52 ? 'esquerda' : 'direita'; }

/** corte pelo preto e corte pela pálpebra (o olho da deusa se fecha sobre a cena e abre em outro tempo) */
const Cortes: React.FC<{L: Linha; t: number}> = ({L, t}) => <>{L.fim > 0 && t > L.dur - L.fim ? <AbsoluteFill style={{background: '#000', opacity: sobe((t - L.dur + L.fim) / (L.fim - 0.15))}} /> : null}{L.planos.filter((p) => p.passagem.seg > 0 && (p.passagem.tipo === 'escuro' || p.passagem.tipo === 'palpebra') && t >= p.ini && t < p.ini + p.passagem.seg).map((p) => {
  const e = entrada(p, t), k = e < 0.5 ? sobe(e / 0.44) : 1 - sobe((e - 0.56) / 0.44); if (p.passagem.tipo === 'escuro') return <AbsoluteFill key={p.id} style={{background: '#000', opacity: k}} />;
  const a = 1 - k, cima = 560 - 640 * a, baixo = 560 + 600 * a, cu = 250 * a * (1 - 0.35 * a);
  return <svg key={p.id} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0, width: '100%', height: '100%'}}><defs><filter id="pal" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation={10 * a + 2} /></filter></defs><g fill="#050708" filter="url(#pal)"><path d={`M-60 -60 H1980 V${cima + cu} Q960 ${cima - cu} -60 ${cima + cu} Z`} /><path d={`M-60 1140 H1980 V${baixo - cu * 0.7} Q960 ${baixo + cu * 0.7} -60 ${baixo - cu * 0.7} Z`} /></g></svg>; })}</>;

export const Filme: React.FC<{linha?: Linha; prova?: boolean}> = ({linha: L, prova}) => {
  const f = useCurrentFrame(), {width, height} = useVideoConfig(), [h] = useState(() => delayRender('fontes')), [ok, setOk] = useState(false);
  useEffect(() => { fontes.then(() => { setOk(true); }); }, []); useEffect(() => { if (ok) continueRender(h); }, [ok, h]);
  if (!L) return null; const t = f / L.fps, P = ativos(L, t);
  return <AbsoluteFill style={{background: '#000'}}>
    <Palco linha={L} f={f} W={width} H={height} prova={prova} />
    {ok && !prova ? <AbsoluteFill style={{width: 1920, height: 1080, transform: `scale(${width / 1920})`, transformOrigin: '0 0', overflow: 'hidden'}}>
      {P.filter((p) => p.fonte.tipo === 'tela').map((p) => { const prox = P.find((x) => x !== p && x.ini >= p.fim - 1e-6), tipo = p.passagem.tipo, e = entrada(p, t), op = (tipo === 'escuro' || tipo === 'palpebra' ? (e < 0.5 ? 0 : 1) : sobe(e)) * (prox ? (['escuro', 'palpebra'].includes(prox.passagem.tipo) ? (entrada(prox, t) < 0.5 ? 1 : 0) : 1 - sobe(entrada(prox, t) * 1.6)) : 1), T = t - p.ini;
        return <AbsoluteFill key={p.id} style={{opacity: op}}>{p.fonte.tela === 'mapa' ? <SobreMapa p={p} t={t} /> : p.fonte.tela === 'balanca' ? <Balanca p={p} t={T} /> : p.fonte.tela === 'painel' ? (p.fonte.barras ? <Barras p={p} t={T} /> : <Painel p={p} t={T} />) : p.fonte.tela === 'painel_nomes' ? <Nomes p={p} t={T} /> : p.fonte.tela === 'curva' ? <Curva p={p} t={T} /> : p.fonte.tela === 'placar_final' ? <Final p={p} t={T} /> : p.fonte.tela === 'corpo' ? <CorpoTexto p={p} t={T} /> : p.fonte.tela === 'escada' ? <Escada p={p} t={T} /> : p.fonte.tela === 'deusas' ? <Deusas p={p} t={T} /> : p.fonte.tela === 'placar' ? <Placar o={p.fonte} t={T} /> : p.fonte.tela === 'titulo' ? <Titulo o={{...p.fonte, tipo: 'titulo', plano: p.id, iP: 0, t: p.ini, dur: p.fim - p.ini} as any} t={T} /> : null}</AbsoluteFill>; })}
      {L.sobre.filter((o) => t >= o.t && t < o.t + o.dur).map((o, i) => { const C = COMP[o.tipo]; return C ? <C key={o.plano + o.tipo + o.t + i} o={{...o, _livre: livre(L, o)}} t={t - o.t} /> : null; })}
      <Canto L={L} t={t} />
      <Cortes L={L} t={t} />
      {L.sobre.filter((o) => o.tipo === 'preto' && t >= o.t - 0.1 && t < o.t + o.dur + 0.1).map((o) => <AbsoluteFill key={o.t} style={{background: '#000', opacity: sobe((t - o.t + 0.1) / 0.1) * (1 - sobe((t - o.t - o.dur) / 0.1))}} />)}
      <QuemFala L={L} t={t} /><Olhos L={L} t={t} /><Anos L={L} t={t} /><Rascunho L={L} t={t} />
    </AbsoluteFill> : null}
  </AbsoluteFill>;
};
