// Composicao principal 3D FantasmaVideo: "8 IAs Procurando o Humano (Sem Nenhum Humano)".
// Renderiza o tribunal 3D ao fundo de todas as cenas + HUD nitido, baloes de fala/pensamento/DM,
// memes em quadrante seguro (nunca cobrindo legendas) e telas de comentarios, elenco e placar.
import React, {useEffect, useMemo, useState} from 'react';
import {
  AbsoluteFill,
  Audio,
  continueRender,
  delayRender,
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
  NumeroFantasma,
  PainelDuelo3D,
  SeloFantasma,
  TelaElencoFantasma,
  TelaPlacarFantasma,
} from './HudFantasma';
import {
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

const CenaFantasmaView: React.FC<{
  c: CenaFantasma;
  elenco: ElencoIA[];
  elencoMap: Record<string, ElencoIA>;
}> = ({c, elenco, elencoMap}) => {
  const f = useCurrentFrame();
  const {width, height} = useVideoConfig();
  const over = Array.isArray(c.over) ? c.over : [];
  const audio = Array.isArray(c.audio) ? c.audio : [];
  const v = c.visual;

  const balaoAtivo = ultimoAtivo<Extract<OverFantasma, {tipo: 'fala' | 'pensa' | 'dm'}>>(over, f, ['fala', 'pensa', 'dm']);
  const seloAtivo = ultimoAtivo<Extract<OverFantasma, {tipo: 'selo'}>>(over, f, ['selo']);
  const numeroAtivo = ultimoAtivo<Extract<OverFantasma, {tipo: 'numero'}>>(over, f, ['numero']);
  const memeAtivo = ultimoAtivo<Extract<OverFantasma, {tipo: 'meme'}>>(over, f, ['meme']);

  return (
    <AbsoluteFill style={{background: '#060916', overflow: 'hidden'}}>
      {/* Palco 3D continuo ao fundo de todas as cenas */}
      <AbsoluteFill>
        <Cena3D
          visual={v}
          f={f}
          dur={c.dur}
          width={width}
          height={height}
          overAtivo={balaoAtivo}
          elencoMap={elencoMap}
        />
      </AbsoluteFill>

      {/* Telas especiais em cima do 3D */}
      {v.tipo === 'comentarios' && <AU2Comentarios comentarios={v.comentarios} embutido />}
      {v.tipo === 'elenco' && <TelaElencoFantasma visual={v} f={f} elenco={elenco} />}
      {v.tipo === 'placar' && <TelaPlacarFantasma visual={v} f={f} elencoMap={elencoMap} />}

      {/* HUD de topo + painel duelo */}
      <HudTopoFantasma round={c.round} visual={v} />
      {v.tipo === 'duelo3d' && <PainelDuelo3D visual={v} elencoMap={elencoMap} />}

      {/* Cartao de capitulo */}
      {c.cap && <CartaoCapituloFantasma titulo={c.cap} f={f} />}

      {/* Overlays seguros */}
      {memeAtivo && <MemeSafeFantasma over={memeAtivo} f={f} />}
      {seloAtivo && <SeloFantasma over={seloAtivo} f={f} />}
      {numeroAtivo && <NumeroFantasma over={numeroAtivo} f={f} />}
      {balaoAtivo && <BalaoFantasma over={balaoAtivo} f={f} elencoMap={elencoMap} />}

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

  const elencoMap = useMemo(() => mapaElenco(tl?.elenco), [tl?.elenco]);
  if (!tl || !Array.isArray(tl.cenas)) {
    return <AbsoluteFill style={{background: '#060916'}} />;
  }

  let ini = 0;
  return (
    <AbsoluteFill style={{background: '#060916'}}>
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
