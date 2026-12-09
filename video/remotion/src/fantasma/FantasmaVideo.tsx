// Composicao principal 3D FantasmaVideo: "8 IAs Procurando o Humano (Sem Nenhum Humano)".
// <Cena3D> persistente em instancia unica para zero artefatos no SwANGLE e transicoes 3D fluidas +
// Edicao de 1a geracao: transicoes por c.entrada, soco+tremor em impactos, letterbox e vinheta/scanlines.
import React, {useEffect, useMemo, useState} from 'react';
import {
  AbsoluteFill,
  Audio,
  continueRender,
  delayRender,
  interpolate,
  Sequence,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
  type CalculateMetadataFunction,
} from 'remotion';
import {AU2Comentarios} from '../amongus3/Comentarios';
import {fontsReady} from '../fonts';
import {Cena3D} from './Cena3D';
import {
  BalaoFantasma,
  CartaoCapituloFantasma,
  HudTopoFantasma,
  MemeSafeFantasma,
  MiniRadarMesa,
  NumeroFantasma,
  PainelDuelo3D,
  SeloFantasma,
  TelaElencoFantasma,
  TelaPlacarFantasma,
} from './HudFantasma';
import {
  cl,
  type CenaFantasma,
  type ElencoIA,
  mapaElenco,
  type OverFantasma,
  type TimelineFantasma,
} from './tipos';

export type FantasmaProps = {tl: TimelineFantasma | null};

export const calcFantasma: CalculateMetadataFunction<FantasmaProps> = async () => {
  const res = await fetch(staticFile('timeline_fantasma.json'));
  const tl = (await res.json()) as TimelineFantasma;
  const cenas = Array.isArray(tl?.cenas) ? tl.cenas : [];
  const total = cenas.reduce((acc, c) => acc + Math.max(1, Number(c?.dur) || 0), 0);
  return {
    durationInFrames: Math.max(30, total),
    fps: tl?.fps && tl.fps > 0 ? tl.fps : 30,
    props: {tl},
  };
};

function ultimoAtivo<T extends OverFantasma>(
  lista: OverFantasma[],
  f: number,
  tipos: ReadonlyArray<OverFantasma['tipo']>,
): T | null {
  for (let i = lista.length - 1; i >= 0; i--) {
    const o = lista[i];
    if (tipos.includes(o.tipo) && f >= o.at && f < o.at + o.dur) {
      return o as T;
    }
  }
  return null;
}

// Transicoes reais de 1a geracao dirigidas por c.entrada (porta, telao, alarme, duelo, dm, voto, choque, whoosh)
const TransicaoEntrada: React.FC<{entrada?: string | null; f: number}> = ({entrada, f}) => {
  if (!entrada || f >= 18) return null;

  if (entrada === 'porta') {
    const aberto = interpolate(f, [0, 14], [0, 100], cl);
    const op = interpolate(f, [10, 16], [1, 0], cl);
    return (
      <AbsoluteFill style={{pointerEvents: 'none', zIndex: 70, opacity: op}}>
        <div
          style={{
            position: 'absolute',
            left: 0,
            top: 0,
            bottom: 0,
            width: `${Math.max(0, 50 - aberto * 0.52)}%`,
            background: 'linear-gradient(90deg, #040714, #0f172a)',
            borderRight: '5px solid #22d3ee',
          }}
        />
        <div
          style={{
            position: 'absolute',
            right: 0,
            top: 0,
            bottom: 0,
            width: `${Math.max(0, 50 - aberto * 0.52)}%`,
            background: 'linear-gradient(270deg, #040714, #0f172a)',
            borderLeft: '5px solid #22d3ee',
          }}
        />
      </AbsoluteFill>
    );
  }

  if (entrada === 'alarme' || entrada === 'voto') {
    const op = interpolate(f, [0, 4, 16], [0.55, 0.28, 0], cl);
    return (
      <AbsoluteFill
        style={{
          pointerEvents: 'none',
          zIndex: 68,
          opacity: op,
          boxShadow: 'inset 0 0 140px 45px rgba(239, 68, 68, 0.95)',
          background: 'radial-gradient(circle, transparent 48%, rgba(220, 38, 38, 0.45) 100%)',
        }}
      />
    );
  }

  if (entrada === 'telao' || entrada === 'choque') {
    const flash = interpolate(f, [0, 3, 12], [0.75, 0.35, 0], cl);
    const sweep = interpolate(f, [0, 14], [-20, 120], cl);
    return (
      <AbsoluteFill style={{pointerEvents: 'none', zIndex: 68}}>
        <div style={{position: 'absolute', inset: 0, background: entrada === 'choque' ? '#fde047' : '#38bdf8', opacity: flash * 0.45}} />
        <div
          style={{
            position: 'absolute',
            top: `${sweep}%`,
            left: 0,
            right: 0,
            height: 24,
            background: 'linear-gradient(180deg, transparent, rgba(103,232,249,0.75), transparent)',
            opacity: interpolate(f, [0, 14], [1, 0], cl),
          }}
        />
      </AbsoluteFill>
    );
  }

  // 'duelo', 'dm', 'whoosh': corte com flash luminoso + varredura diagonal sutil
  const sweepX = interpolate(f, [0, 12], [-30, 130], cl);
  const cor = entrada === 'dm' ? '#fb7185' : '#38bdf8';
  return (
    <AbsoluteFill style={{pointerEvents: 'none', zIndex: 68, overflow: 'hidden'}}>
      <div
        style={{
          position: 'absolute',
          top: 0,
          bottom: 0,
          left: `${sweepX}%`,
          width: 180,
          background: `linear-gradient(90deg, transparent, ${cor}66, transparent)`,
          transform: 'skewX(-18deg)',
        }}
      />
    </AbsoluteFill>
  );
};

// Camada de pos-efeito 2D leve (vinheta global, letterbox, scanlines em pensa/dm e micro-flash de impacto)
const PosEfeito2D: React.FC<{
  visualTipo: CenaFantasma['visual']['tipo'];
  balaoTipo?: 'fala' | 'pensa' | 'dm' | null;
  cenaId: string;
  flashOp?: number;
}> = ({visualTipo, balaoTipo, cenaId, flashOp = 0}) => {
  const temLetterbox =
    cenaId === 'a1_climax' || visualTipo === 'duelo3d' || visualTipo === 'voto3d' || visualTipo === 'revelacao3d';
  const ehPensa = balaoTipo === 'pensa';
  const ehDm = balaoTipo === 'dm' || visualTipo === 'dm3d';
  const eh3D = visualTipo !== 'comentarios' && visualTipo !== 'elenco' && visualTipo !== 'placar';

  return (
    <AbsoluteFill style={{pointerEvents: 'none', zIndex: 28}}>
      {eh3D && (
        <div
          style={{
            position: 'absolute',
            inset: 0,
            background: 'radial-gradient(circle at 50% 48%, transparent 56%, rgba(2, 4, 12, 0.42) 100%)',
          }}
        />
      )}
      {temLetterbox && (
        <>
          <div style={{position: 'absolute', top: 0, left: 0, right: 0, height: 14, background: 'rgba(2, 4, 12, 0.92)'}} />
          <div style={{position: 'absolute', bottom: 0, left: 0, right: 0, height: 14, background: 'rgba(2, 4, 12, 0.92)'}} />
        </>
      )}
      {ehPensa && (
        <div
          style={{
            position: 'absolute',
            inset: 0,
            boxShadow: 'inset 0 0 130px rgba(168, 85, 247, 0.45)',
            backgroundImage: 'repeating-linear-gradient(0deg, rgba(168,85,247,0.05) 0px, rgba(168,85,247,0.05) 2px, transparent 2px, transparent 6px)',
          }}
        />
      )}
      {!ehPensa && ehDm && (
        <div
          style={{
            position: 'absolute',
            inset: 0,
            boxShadow: 'inset 0 0 120px rgba(244, 63, 94, 0.35)',
          }}
        />
      )}
      {visualTipo === 'revelacao3d' && (
        <div
          style={{
            position: 'absolute',
            inset: 0,
            boxShadow: 'inset 0 0 140px rgba(250, 204, 21, 0.25)',
          }}
        />
      )}
      {flashOp > 0.01 && (
        <div style={{position: 'absolute', inset: 0, background: visualTipo === 'voto3d' ? '#fca5a5' : '#e0f2fe', opacity: flashOp}} />
      )}
    </AbsoluteFill>
  );
};

const CenaFantasmaView: React.FC<{
  c: CenaFantasma;
  elenco: ElencoIA[];
  elencoMap: Record<string, ElencoIA>;
}> = ({c, elenco, elencoMap}) => {
  const f = useCurrentFrame();
  const over = Array.isArray(c.over) ? c.over : [];
  const audio = Array.isArray(c.audio) ? c.audio : [];
  const v = c.visual;

  const balaoAtivo = ultimoAtivo<Extract<OverFantasma, {tipo: 'fala' | 'pensa' | 'dm'}>>(over, f, ['fala', 'pensa', 'dm']);
  const seloAtivo = ultimoAtivo<Extract<OverFantasma, {tipo: 'selo'}>>(over, f, ['selo']);
  const numeroAtivo = ultimoAtivo<Extract<OverFantasma, {tipo: 'numero'}>>(over, f, ['numero']);
  const memeAtivo = ultimoAtivo<Extract<OverFantasma, {tipo: 'meme'}>>(over, f, ['meme']);

  // Soco (zoom punch) + Tremor 2D + Micro-flash rapido nos impactos (numero/selo)
  let soco = 0;
  let tx = 0;
  let ty = 0;
  let flashOp = 0;
  for (const o of over) {
    if (o.tipo === 'numero' || o.tipo === 'selo') {
      const dt = f - o.at;
      if (dt >= 0 && dt < 11) {
        const decay = 1 - dt / 11;
        const amp = o.tipo === 'numero' ? 8 : 4;
        soco = Math.max(soco, (o.tipo === 'numero' ? 0.024 : 0.012) * decay);
        tx += Math.sin(dt * 2.4) * amp * decay;
        ty += Math.cos(dt * 3.1) * amp * 0.7 * decay;
      }
      if (dt >= 0 && dt < 4) {
        flashOp = Math.max(flashOp, (o.tipo === 'numero' ? 0.22 : 0.12) * (1 - dt / 4));
      }
    }
  }

  const ocultaDuelo = Boolean(numeroAtivo) || (Boolean(c.cap) && f < 56);

  return (
    <AbsoluteFill
      style={{
        overflow: 'hidden',
        transform: `translate3d(${tx.toFixed(2)}px, ${ty.toFixed(2)}px, 0) scale(${(1 + soco).toFixed(4)})`,
      }}
    >
      {/* Pos-efeito 2D cinemático (zIndex 28) */}
      <PosEfeito2D visualTipo={v.tipo} balaoTipo={balaoAtivo?.tipo ?? null} cenaId={c.id} flashOp={flashOp} />

      {/* Telas especiais em cima do 3D */}
      {v.tipo === 'comentarios' && <AU2Comentarios comentarios={v.comentarios} embutido />}
      {v.tipo === 'elenco' && <TelaElencoFantasma visual={v} f={f} elenco={elenco} />}
      {v.tipo === 'placar' && <TelaPlacarFantasma visual={v} f={f} elencoMap={elencoMap} />}

      {/* HUD de topo + painel duelo */}
      <HudTopoFantasma round={c.round} visual={v} />
      {v.tipo === 'duelo3d' && (
        <PainelDuelo3D
          visual={v}
          elencoMap={elencoMap}
          falanteId={balaoAtivo ? (balaoAtivo.tipo === 'dm' ? balaoAtivo.de : balaoAtivo.ia) : (v.foco ?? null)}
          f={f}
          oculto={ocultaDuelo}
        />
      )}

      {/* Cartao de capitulo */}
      {c.cap && <CartaoCapituloFantasma titulo={c.cap} f={f} />}

      {/* Overlays seguros + Mini-radar tatico */}
      {memeAtivo && <MemeSafeFantasma over={memeAtivo} f={f} />}
      {seloAtivo && (
        <SeloFantasma
          over={seloAtivo}
          f={f}
          abaixoDoNumero={Boolean(numeroAtivo)}
          noRodape={v.tipo === 'elenco' && Boolean(numeroAtivo)}
        />
      )}
      {numeroAtivo && <NumeroFantasma over={numeroAtivo} f={f} />}
      <MiniRadarMesa visual={v} balaoAtivo={balaoAtivo} f={f} elencoMap={elencoMap} />
      {balaoAtivo && <BalaoFantasma over={balaoAtivo} f={f} elencoMap={elencoMap} />}

      {/* Transicao visual dirigida por c.entrada */}
      <TransicaoEntrada entrada={c.entrada ?? (c.cap ? 'whoosh' : null)} f={f} />

      {/* Audio local (sera --muted no Actions; mantido para preview local) */}
      {audio.map((a, i) => (
        <Sequence key={i} from={a.at}>
          <Audio src={staticFile(a.src)} volume={a.vol ?? 1} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};

export const FantasmaVideo: React.FC<FantasmaProps> = ({tl}) => {
  const [h] = useState(() => delayRender('fontes'));
  useEffect(() => {
    fontsReady.then(() => continueRender(h));
  }, [h]);

  const fGlobal = useCurrentFrame();
  const {width, height} = useVideoConfig();
  const elencoMap = useMemo(() => mapaElenco(tl?.elenco), [tl?.elenco]);

  if (!tl || !Array.isArray(tl.cenas)) {
    return <AbsoluteFill style={{background: '#060916'}} />;
  }

  let ini = 0;
  return (
    <AbsoluteFill style={{background: '#060916'}}>
      {/* Palco 3D UNICO persistente do frame 0 ao fim (zero metade-preta + camera fluida continua) */}
      <AbsoluteFill>
        <Cena3D cenas={tl.cenas} fGlobal={fGlobal} width={width} height={height} elencoMap={elencoMap} />
      </AbsoluteFill>

      {tl.cenas.map((c) => {
        const from = ini;
        ini += c.dur;
        return (
          <Sequence key={c.id} from={from} durationInFrames={c.dur}>
            <CenaFantasmaView c={c} elenco={tl.elenco} elencoMap={elencoMap} />
          </Sequence>
        );
      })}
    </AbsoluteFill>
  );
};
