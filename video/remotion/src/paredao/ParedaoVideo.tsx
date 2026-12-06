// Composicao principal ParedaoVideo — Paredao das IAs (Temporada 1).
// Le public/timeline_paredao.json via calcParedao e renderiza todas as 43+ cenas com:
// - ZERO emojis e ZERO legendas de narrador.
// - Deriva lenta continua (+9% zoom + pequeno passeio) em TODAS as cenas.
// - Safe Zones rigorosas por cenario + VarModal global em HudParedao.tsx.
// - Troca automatica de IA no Confessionario (troca_ia: true) com flash NO AR.
import React, {useEffect, useMemo, useState} from 'react';
import {FundoTV} from './FundoTV';
import {
  AbsoluteFill,
  Audio,
  continueRender,
  delayRender,
  interpolate,
  Sequence,
  staticFile,
  useCurrentFrame,
  type CalculateMetadataFunction,
} from 'remotion';
import {fontsReady} from '../fonts';
import {ArenaProvas} from './ArenaProvas';
import {Casa2D} from './Casa2D';
import {Confessionario25D} from './Confessionario25D';
import {
  BalaoParedao,
  CartaoCapitulo,
  DUR_TRANS_PAREDAO,
  HudTopo,
  MemeSafeParedao,
  NumeroParedao,
  resolverSafeZones,
  SeloParedao,
  TransicaoParedao,
  VarModal,
} from './HudParedao';
import {JuriVAR} from './JuriVAR';
import {PalcoParedao} from './PalcoParedao';
import {QuadroVotos} from './QuadroVotos';
import {TelaComentarios, TelaElenco, TelaPremios} from './TelasParedao';
import {
  type CenaParedao,
  derivaCena,
  ELENCO_PADRAO,
  type ElencoIA,
  mapaElenco,
  type OverParedao,
  sobrepoe,
  type TimelineParedao,
} from './tipos';

export type ParedaoProps = {tl: TimelineParedao | null};

export const calcParedao: CalculateMetadataFunction<ParedaoProps> = async () => {
  const res = await fetch(staticFile('timeline_paredao.json'));
  const tl = (await res.json()) as TimelineParedao;
  const cenas = Array.isArray(tl?.cenas) ? tl.cenas : [];
  const total = cenas.reduce((acc, c) => acc + Math.max(1, Number(c?.dur) || 0), 0);
  return {
    durationInFrames: Math.max(30, total),
    fps: tl?.fps && tl.fps > 0 ? tl.fps : 30,
    props: {tl},
  };
};

type FalaPensaOver = Extract<OverParedao, {tipo: 'fala' | 'pensa'}>;

// Abertura de dia em tela cheia (~1,4 s) com cortina diagonal saindo
const DUR_INTRO_DIA = 44;
const IntroDia: React.FC<{dia: number; titulo: string}> = ({dia, titulo}) => {
  const f = useCurrentFrame();
  if (f >= DUR_INTRO_DIA) return null;
  const ent = interpolate(f, [0, 9], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const sai = interpolate(f, [30, DUR_INTRO_DIA], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const corte = sai * 140;
  const sub = (titulo.includes(':') ? titulo.split(':').slice(1).join(':') : titulo).trim().toUpperCase();
  return (
    <AbsoluteFill
      style={{
        zIndex: 70,
        background: 'radial-gradient(ellipse at 50% 45%, #5a1a6e 0%, #22093a 55%, #0c0418 100%)',
        clipPath: `polygon(${corte}% 0, 100% 0, 100% 100%, ${corte - 40}% 100%)`,
        alignItems: 'center',
        justifyContent: 'center',
        flexDirection: 'column',
      }}
    >
      <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0, opacity: 0.18}}>
        {Array.from({length: 14}).map((_, i) => (
          <rect key={i} x={-400 + i * 180 + f * 6} y={-200} width={60} height={1600} fill="#fbbf24" transform="rotate(25 960 540)" />
        ))}
      </svg>
      <div style={{fontFamily: "'Poppins', sans-serif", fontWeight: 900, fontSize: 230, color: '#fde047', lineHeight: 0.9, letterSpacing: 6, transform: `scale(${1.6 - 0.6 * ent})`, opacity: ent, WebkitTextStroke: '10px #000', paintOrder: 'stroke fill', textShadow: '0 0 60px rgba(251,191,36,0.6)'}}>
        {dia >= 6 ? 'A FINAL' : `DIA ${dia}`}
      </div>
      <div style={{marginTop: 18, fontFamily: "'Poppins', sans-serif", fontWeight: 900, fontSize: 52, color: '#fff', letterSpacing: 2, opacity: interpolate(f, [6, 14], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}), transform: `translateY(${(1 - ent) * 40}px)`, WebkitTextStroke: '6px #000', paintOrder: 'stroke fill'}}>
        {sub}
      </div>
    </AbsoluteFill>
  );
};

const CenaParedaoView: React.FC<{
  c: CenaParedao;
  idx: number;
  elenco: ElencoIA[];
  elencoMap: Record<string, ElencoIA>;
}> = ({c, idx, elenco, elencoMap}) => {
  const f = useCurrentFrame();
  const over = Array.isArray(c.over) ? c.over : [];
  const audio = Array.isArray(c.audio) ? c.audio : [];
  const v = c.visual;
  const dur = Math.max(1, c.dur || 1);

  // Micro-impacto (soco <= 0.02 + tremor) quando entra selo, meme, numero ou var
  let soco = 0;
  let tremor = 0;
  for (const o of over) {
    const d = f - o.at;
    if (d >= 0 && d < 10 && (o.tipo === 'selo' || o.tipo === 'meme' || o.tipo === 'numero' || o.tipo === 'var')) {
      soco = Math.max(soco, 0.02 * (1 - d / 10));
    }
    if (d >= 0 && d < 12 && (o.tipo === 'numero' || o.tipo === 'var')) {
      tremor = Math.max(tremor, 7 * (1 - d / 12));
    }
  }

  // Reacao: soco curto de camera quando alguem comeca a falar
  for (const o of over) {
    const d = f - o.at;
    if (o.tipo === 'fala' && d >= 0 && d < 9) soco = Math.max(soco, 0.016 * (1 - d / 9));
  }

  // Deriva lenta continua (+4% zoom + passeio seguro) obrigatoria em TODAS as cenas
  const deriva = derivaCena(f, dur, idx);

  // Provas: overlays da revelacao (ate a saida do cartao da vencedora) vao para a faixa de baixo
  const provaBaixo = (at: number) => {
    if (v?.tipo !== 'arena' || v.subtipo !== 'prova' || typeof v.revela_at !== 'number') return false;
    const dd = (v.dados ?? {}) as unknown as {valores?: Record<string, number>};
    const nn = Object.keys(dd.valores ?? {}).length;
    if (nn < 2) return false;
    const pp = Math.max(10, Math.min(22, Math.floor(150 / nn)));
    const tVv = v.revela_at + (nn - 1) * pp + 50;
    return at >= v.revela_at - 60 && at < tVv + 112;
  };

  // Falas e pensamentos ativos no frame atual
  const falasPensa = useMemo(
    () => over.filter((o): o is FalaPensaOver => o.tipo === 'fala' || o.tipo === 'pensa'),
    [over],
  );
  const falaAtiva = falasPensa.find((o) => o.tipo === 'fala' && f >= o.at && f < o.at + o.dur) ?? null;
  const pensaAtiva = falasPensa.find((o) => o.tipo === 'pensa' && f >= o.at && f < o.at + o.dur) ?? null;
  const falandoIa = falaAtiva?.ia ?? null;
  const pensandoIa = pensaAtiva?.ia ?? null;

  // Troca automatica de IA no Confessionario (troca_ia: true ou >= 2 IAs falando/pensando)
  const {iaConfAtiva, trocaIdade} = useMemo(() => {
    const inicial = v?.tipo === 'confessionario' && v.ia ? v.ia : falasPensa[0]?.ia || 'luna';
    if (v?.tipo !== 'confessionario') return {iaConfAtiva: inicial, trocaIdade: -1};
    const distintas = new Set(falasPensa.map((x) => x.ia));
    const podeTrocar = Boolean(v.troca_ia) || distintas.size > 1;
    if (!podeTrocar || !falasPensa.length) return {iaConfAtiva: inicial, trocaIdade: -1};

    let atual = inicial;
    let ultimoCorte = -1;
    for (const item of falasPensa) {
      if (f >= item.at && item.ia !== atual) {
        atual = item.ia;
        ultimoCorte = item.at;
      }
    }
    return {
      iaConfAtiva: atual,
      trocaIdade: ultimoCorte >= 0 ? f - ultimoCorte : -1,
    };
  }, [v, falasPensa, f]);

  // Finalista em foco para Safe Zone do Juri
  const finalistaFoco =
    v?.tipo === 'juri'
      ? falandoIa === 'luna' || falandoIa === 'deepseek'
        ? falandoIa
        : v.finalista ?? null
      : null;

  // Detecta se Z3-D / Z3-E tem overlay ativo e se QuadroVotos esta aberto no Confessionario
  const temOverlayZ3DAgora = over.some(
    (o) =>
      (o.tipo === 'meme' || o.tipo === 'selo' || o.tipo === 'numero') &&
      f >= o.at &&
      f < o.at + o.dur &&
      (v?.tipo === 'arena' || v?.tipo === 'casa' || v?.tipo === 'premios'),
  );
  const temOverlayZ3EAgora = over.some(
    (o) =>
      (o.tipo === 'meme' || o.tipo === 'selo' || o.tipo === 'numero') &&
      f >= o.at &&
      f < o.at + o.dur &&
      v?.tipo === 'confessionario',
  );
  const votosAtivo = over.find((o) => o.tipo === 'votos' && f >= o.at && f < o.at + o.dur) ?? null;
  const temQuadroVotosAgora = Boolean(votosAtivo);
  const quadroFade = votosAtivo
    ? Math.max(0, Math.min(1, interpolate(f, [votosAtivo.at, votosAtivo.at + 8], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})))
    : 1;

  // Flash sutil na entrada se nao houver transicao dedicada
  const flashEntrada = c.entrada ? 0 : interpolate(f, [0, 5], [0.35, 0], {extrapolateRight: 'clamp'});

  return (
    <AbsoluteFill style={{background: '#050814', overflow: 'hidden'}}>
      {/* Camada do cenario com deriva continua (+4% zoom + passeio) + impacto */}
      <AbsoluteFill
        style={{
          transform: `${tremor ? `translate(${(Math.sin(f * 2.6) * tremor).toFixed(2)}px, ${(Math.cos(f * 3.1) * tremor).toFixed(2)}px) ` : ''}${deriva.transform} scale(${(1 + soco).toFixed(4)})`,
          transformOrigin: '50% 42%',
        }}
      >
        <FundoTV tema={v?.tipo ?? 'casa'} f={f} />
        {v?.tipo === 'casa' ? (
          <Casa2D
            visual={v}
            f={f}
            dur={dur}
            falandoIa={falandoIa}
            pensandoIa={pensandoIa}
            turnos={falasPensa.map((o) => ({ia: o.ia, at: o.at, dur: o.dur, tipo: o.tipo}))}
            elencoMap={elencoMap}
          />
        ) : v?.tipo === 'confessionario' ? (
          <Confessionario25D
            visual={v}
            f={f}
            dur={dur}
            iaAtiva={iaConfAtiva}
            trocaIdade={trocaIdade}
            falandoIa={falandoIa}
            pensandoIa={pensandoIa}
            temQuadroVotos={temQuadroVotosAgora}
            quadroFade={quadroFade}
            temOverlayZ3E={temOverlayZ3EAgora}
            elencoMap={elencoMap}
          />
        ) : v?.tipo === 'arena' ? (
          <ArenaProvas
            visual={v}
            f={f}
            dur={dur}
            falandoIa={falandoIa}
            elencoMap={elencoMap}
            turnos={falasPensa.map((o) => ({ia: o.ia, at: o.at, dur: o.dur, tipo: o.tipo}))}
            temOverlayZ3D={temOverlayZ3DAgora}
          />
        ) : v?.tipo === 'palco' ? (
          <PalcoParedao visual={v} f={f} dur={dur} falandoIa={falandoIa} elencoMap={elencoMap} />
        ) : v?.tipo === 'juri' ? (
          <JuriVAR
            visual={v}
            f={f}
            dur={dur}
            falandoIa={falandoIa}
            elencoMap={elencoMap}
            turnos={falasPensa.map((o) => ({ia: o.ia, at: o.at, dur: o.dur, tipo: o.tipo}))}
            modoAbertura={c.id === 'a1_climax' || Boolean(v.modoAbertura)}
          />
        ) : v?.tipo === 'elenco' ? (
          <TelaElenco visual={v} f={f} dur={dur} elenco={elenco} elencoMap={elencoMap} />
        ) : v?.tipo === 'comentarios' ? (
          <TelaComentarios visual={v} f={f} dur={dur} elencoMap={elencoMap} />
        ) : v?.tipo === 'premios' ? (
          <TelaPremios visual={v} f={f} dur={dur} elencoMap={elencoMap} temOverlayZ3D={temOverlayZ3DAgora} />
        ) : (
          <AbsoluteFill />
        )}
      </AbsoluteFill>

      {/* Z1: HUD Superior */}
      <HudTopo dia={c.dia ?? 1} visual={v} cap={c.cap} f={f} />

      {/* Abertura de dia em tela cheia quando c.cap existe (titulo-historia do dia) */}
      {c.cap ? (
        <Sequence from={0} durationInFrames={Math.min(dur, DUR_INTRO_DIA)}>
          <IntroDia dia={c.dia ?? 1} titulo={c.cap} />
        </Sequence>
      ) : null}

      {/* Overlays da cena respeitando Safe Zones rigorosas */}
      {over.map((o, i) => {
        if (!o || typeof o.at !== 'number' || typeof o.dur !== 'number' || o.dur <= 0) return null;

        if (o.tipo === 'fala' || o.tipo === 'pensa') {
          return (
            <Sequence key={`ov_${i}`} from={o.at} durationInFrames={o.dur}>
              <BalaoParedao tipo={o.tipo} iaId={o.ia} texto={o.texto || ''} dur={o.dur} elencoMap={elencoMap} />
            </Sequence>
          );
        }

        if (o.tipo === 'var') {
          return (
            <Sequence key={`ov_${i}`} from={o.at} durationInFrames={o.dur}>
              <VarModal
                juradaId={o.jurada}
                finalistaId={o.finalista}
                texto={o.texto || ''}
                dur={o.dur}
                deslocarEsquerda={temOverlayZ3DAgora}
                elencoMap={elencoMap}
              />
            </Sequence>
          );
        }

        if (o.tipo === 'meme') {
          const temSeloM = over.some((x) => x.tipo === 'selo' && sobrepoe(o, x));
          const temNumM = over.some((x) => x.tipo === 'numero' && sobrepoe(o, x));
          const temBalaoM = falasPensa.some((x) => sobrepoe(o, x));
          const zonas = resolverSafeZones(v?.tipo, {
            baixo: provaBaixo(o.at),
            finalistaFoco,
            temMeme: true,
            temSelo: temSeloM,
            temNumero: temNumM,
            temBalao: temBalaoM,
          });
          return (
            <Sequence key={`ov_${i}`} from={o.at} durationInFrames={o.dur}>
              <MemeSafeParedao info={o.info} dur={o.dur} box={zonas.memeBox} lado={zonas.memeLado} />
            </Sequence>
          );
        }

        if (o.tipo === 'selo') {
          const temMemeS = over.some((x) => x.tipo === 'meme' && sobrepoe(o, x));
          const temNumS = over.some((x) => x.tipo === 'numero' && sobrepoe(o, x));
          const temBalaoS = falasPensa.some((x) => sobrepoe(o, x));
          const zonas = resolverSafeZones(v?.tipo, {
            baixo: provaBaixo(o.at),
            finalistaFoco,
            temMeme: temMemeS,
            temSelo: true,
            temNumero: temNumS,
            temBalao: temBalaoS,
          });
          return (
            <Sequence key={`ov_${i}`} from={o.at} durationInFrames={o.dur}>
              <SeloParedao texto={o.texto || ''} cor={o.cor} dur={o.dur} box={zonas.seloBox} />
            </Sequence>
          );
        }

        if (o.tipo === 'numero') {
          const temMemeN = over.some((x) => x.tipo === 'meme' && sobrepoe(o, x));
          const temSeloN = over.some((x) => x.tipo === 'selo' && sobrepoe(o, x));
          const temBalaoN = falasPensa.some((x) => sobrepoe(o, x));
          const zonas = resolverSafeZones(v?.tipo, {
            baixo: provaBaixo(o.at),
            finalistaFoco,
            temMeme: temMemeN,
            temSelo: temSeloN,
            temNumero: true,
            temBalao: temBalaoN,
          });
          return (
            <Sequence key={`ov_${i}`} from={o.at} durationInFrames={o.dur}>
              <NumeroParedao texto={o.texto || ''} sub={o.sub} dur={o.dur} box={zonas.numeroBox} />
            </Sequence>
          );
        }

        if (o.tipo === 'votos') {
          const boxV =
            v?.tipo === 'confessionario'
              ? {left: 596, top: 140, width: 1252, height: 584}
              : {left: 300, top: 132, width: 1320, height: 604};
          return (
            <Sequence key={`ov_${i}`} from={o.at} durationInFrames={o.dur}>
              <QuadroVotos titulo={o.titulo || ''} sub={o.sub} votos={Array.isArray(o.votos) ? o.votos : []} dur={o.dur} box={boxV} elencoMap={elencoMap} />
            </Sequence>
          );
        }

        if (o.tipo === 'marco') {
          return (
            <Sequence key={`ov_${i}`} from={o.at} durationInFrames={o.dur}>
              <CartaoCapitulo titulo={o.titulo || ''} sub={o.sub} dur={o.dur} />
            </Sequence>
          );
        }

        return null;
      })}

      {/* Faixas de audio da cena (narracao, falas, pensamentos com eco, SFX) */}
      {audio.map((a, i) =>
        a && a.src && typeof a.at === 'number' ? (
          <Sequence key={`aud_${i}`} from={Math.max(0, Math.round(a.at))}>
            <Audio src={staticFile(a.src)} volume={typeof a.vol === 'number' ? a.vol : 1} />
          </Sequence>
        ) : null,
      )}

      {/* Flash limpo de corte seco */}
      {flashEntrada > 0.01 ? (
        <AbsoluteFill style={{background: '#fff', opacity: flashEntrada, pointerEvents: 'none', zIndex: 80}} />
      ) : null}
    </AbsoluteFill>
  );
};

export const ParedaoVideo: React.FC<ParedaoProps> = ({tl}) => {
  const [h] = useState(() => delayRender('fontes paredao'));
  useEffect(() => {
    fontsReady.then(() => continueRender(h));
  }, [h]);

  const cenas = useMemo(() => (Array.isArray(tl?.cenas) ? tl.cenas : []), [tl]);
  const elenco = useMemo(() => (Array.isArray(tl?.elenco) && tl.elenco.length ? tl.elenco : ELENCO_PADRAO), [tl]);
  const elencoMap = useMemo(() => mapaElenco(elenco), [elenco]);

  if (!tl || !cenas.length) {
    return (
      <AbsoluteFill style={{background: '#050814', alignItems: 'center', justifyContent: 'center', color: '#94a3b8', fontFamily: "'Poppins', sans-serif", fontSize: 28, fontWeight: 700}}>
        Aguardando timeline_paredao.json
      </AbsoluteFill>
    );
  }

  const inicios: number[] = [];
  let cursor = 0;
  for (const c of cenas) {
    inicios.push(cursor);
    cursor += Math.max(1, Number(c.dur) || 1);
  }

  return (
    <AbsoluteFill style={{background: '#000'}}>
      {cenas.map((c, i) => (
        <Sequence key={c.id || `cena_${i}`} from={inicios[i]} durationInFrames={Math.max(1, Number(c.dur) || 1)}>
          <CenaParedaoView c={c} idx={i} elenco={elenco} elencoMap={elencoMap} />
        </Sequence>
      ))}

      {cenas.map((c, i) =>
        c.entrada ? (
          <Sequence
            key={`tr_${c.id || i}`}
            from={Math.max(0, inicios[i] - Math.floor(DUR_TRANS_PAREDAO / 2))}
            durationInFrames={DUR_TRANS_PAREDAO}
          >
            <TransicaoParedao tipo={c.entrada} />
          </Sequence>
        ) : null,
      )}
    </AbsoluteFill>
  );
};
