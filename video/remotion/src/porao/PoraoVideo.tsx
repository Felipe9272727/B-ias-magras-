// Composição principal do "O Porão". Lê public/timeline_porao.json (calcPorao) e renderiza as cenas em sequência,
// SEM áudio (o render é --muted; o áudio é montado fora). Contrato: video/youtube/porao/ESQUEMA.md.
// - Câmera sempre fluida (deriva + passeio + foco suave em quem fala), tremor de câmera nos impactos.
// - Overlays: fala, pensa, radio, dona, selo, meme, numero, segredo, pista, acao, anda, efeito, narra.
// - Transições próprias (grade do teto, tábua, íris de lampião, chiado, alarme, porta) de 12 quadros no corte.
import React, {useEffect, useMemo, useState} from 'react';
import {AbsoluteFill, continueRender, delayRender, Sequence, staticFile, useCurrentFrame, type CalculateMetadataFunction} from 'remotion';
import {fontsReady} from '../fonts';
import {centroArea} from './CenarioPorao';
import {PORTA_ESCADA} from './SalaEscada';
import {naTela, zKick} from './AtoresPorao';
import {
  CasaView, CloseView, CorteView, Layout, layoutCasa, layoutClose, layoutCorte, layoutRadio, layoutRevista, RadioView, RevistaView, salaOu, SALA_CFG,
} from './CenasPorao';
import {EncenacaoView} from './EncenacaoPorao';
import {EleicaoView, PlacarView, rostoEleitor, TituloView} from './TelasPorao';
import {DUR_TRANS, Efeito, TipoTrans, Transicao, tremorCena} from './EfeitosPorao';
import {HudPoraoView} from './HudPorao';
import {
  BalaoFala, BalaoPensa, BalaoRadio, caixaBalao, FaixaCapitulo, GritoDona, Meme, Narra, Numero, Pista, Segredo, Selo, tamanhoDona, tamanhoFala, tamanhoRadio,
} from './OverlaysPorao';
import {
  Caixa, CenaPorao, clamp, DONA, ehSala, ESPIA_PADRAO, HudPorao, OverPorao, PRESOS, Pt, sobrepoe, TimelinePorao, ZONA_HUD, ZONA_MEME, ZONA_SELO,
} from './tiposPorao';

export type PoraoProps = {tl: TimelinePorao | null};

const fazCalc = (arquivo: string): CalculateMetadataFunction<PoraoProps> => async ({props}) => {
  let tl = props.tl;
  if (!tl) {
    const res = await fetch(staticFile(arquivo));
    tl = (await res.json()) as TimelinePorao;
  }
  const cenas = Array.isArray(tl?.cenas) ? tl.cenas : [];
  const total = cenas.reduce((acc, c) => acc + Math.max(1, Math.round(Number(c?.dur) || 0)), 0);
  return {durationInFrames: Math.max(30, total), fps: tl?.fps && tl.fps > 0 ? tl.fps : 30, props: {tl}};
};
export const calcPorao = fazCalc('timeline_porao.json');
export const calcPoraoExemplo = fazCalc('timeline_porao_exemplo.json');

// normaliza overlays (dur ausente = até o fim da cena; nada passa do fim da cena)
const normaliza = (lista: unknown, durCena: number): OverPorao[] => {
  if (!Array.isArray(lista)) return [];
  return (lista as OverPorao[])
    .filter((o) => o && typeof o.tipo === 'string' && typeof o.at === 'number')
    .map((o) => {
      const at = Math.max(0, Math.round(o.at));
      const bruto = typeof o.dur === 'number' && o.dur > 0 ? Math.round(o.dur) : durCena - at;
      return {...o, at, dur: Math.max(1, Math.min(bruto, durCena - at))} as OverPorao;
    })
    .filter((o) => o.at < durCena);
};

const calcLayout = (c: CenaPorao, over: OverPorao[], f: number, dur: number, seed: number): Layout | null => {
  const v = c.visual;
  switch (v?.tipo) {
    case 'close': return layoutClose(v, over, f, dur, seed);
    case 'casa': return layoutCasa(v, over, f, dur, seed);
    case 'radio': return layoutRadio(v, over, f, dur, seed);
    case 'corte': return layoutCorte(v, over, f, dur, seed);
    case 'revista': return layoutRevista(v, over, f, dur, seed);
    default: return null;
  }
};

const ativo = (o: OverPorao, f: number) => f >= o.at && f < o.at + o.dur;
const cruza = (a: OverPorao, b: OverPorao) => a.at < b.at + b.dur && b.at < a.at + a.dur;

type PropsCena = {c: CenaPorao; idx: number; prevHud: HudPorao | null; elenco: string[]};

const CenaView: React.FC<PropsCena> = (p) => {
  const f = useCurrentFrame();
  return <CenaConteudo {...p} f={f} />;
};

// conteúdo da cena como função pura do quadro (semMeme: só para testes fora do Remotion)
export const CenaConteudo: React.FC<PropsCena & {f: number; semMeme?: boolean}> = ({c, idx, prevHud, elenco, f, semMeme}) => {
  const dur = Math.max(1, Math.round(Number(c.dur) || 1));
  const over = useMemo(() => normaliza(c.over, dur), [c.over, dur]);
  const v = c.visual;
  const seed = idx * 1.37 + 0.5;
  const lay = calcLayout(c, over, f, dur, seed);
  const tremor = tremorCena(over, f);
  // cenas sem câmera própria (encenação, eleição, placar, título) também levam o "kick" de selo/número/efeito
  const kick = lay ? 1 : zKick(over, f);
  const temHud = !!c.hud && !c.hud.esconder;

  // caixas ocupadas por selo/meme durante a vida de um overlay
  const ocupadas = (o: OverPorao): Caixa[] => {
    const r: Caixa[] = temHud ? [ZONA_HUD] : [];
    if (over.some((q) => q.tipo === 'meme' && cruza(q, o))) r.push(ZONA_MEME);
    if (over.some((q) => q.tipo === 'selo' && cruza(q, o))) r.push(ZONA_SELO);
    return r;
  };
  const ancEm = (id: string, fr: number): Pt | null => {
    const l = fr === f ? lay : calcLayout(c, over, fr, dur, seed);
    return l?.anc[id] ?? null;
  };

  // ---------- visual ----------
  let visual: React.ReactNode = null;
  if (v?.tipo === 'close' && lay) visual = <CloseView v={v} lay={lay} over={over} f={f} />;
  else if (v?.tipo === 'casa' && lay) visual = <CasaView v={v} lay={lay} over={over} f={f} />;
  else if (v?.tipo === 'radio' && lay) visual = <RadioView v={v} lay={lay} over={over} f={f} />;
  else if (v?.tipo === 'corte' && lay) visual = <CorteView v={v} lay={lay} over={over} f={f} />;
  else if (v?.tipo === 'revista' && lay) visual = <RevistaView v={v} lay={lay} over={over} f={f} dur={dur} />;
  else if (v?.tipo === 'encenacao') visual = <EncenacaoView v={v} f={f} dur={dur} seed={seed} />;
  else if (v?.tipo === 'eleicao') visual = <EleicaoView v={v} f={f} dur={dur} seed={seed} />;
  else if (v?.tipo === 'placar') visual = <PlacarView v={v} f={f} dur={dur} seed={seed} over={over} />;
  else if (v?.tipo === 'titulo') visual = <TituloView v={v} f={f} dur={dur} seed={seed} />;

  // ponto da porta na tela (efeito porta_abre)
  const portaTela: Pt | null =
    v?.tipo === 'close' && v.sala === 'escada' && lay ? naTela(lay.cam, PORTA_ESCADA) : v?.tipo === 'corte' && lay ? naTela(lay.cam, {x: centroArea('escada') + 120, y: 520}) : null;

  const camadas: React.ReactNode[] = [];
  over.forEach((o, i) => {
    if (!ativo(o, f)) return;
    const d = f - o.at;
    const k = `o${i}`;
    switch (o.tipo) {
      case 'efeito':
        camadas.push(<Efeito key={k} nome={o.nome} d={d} dur={o.dur} porta={portaTela} fallBilhete={v?.tipo !== 'close' && v?.tipo !== 'casa'} />);
        break;
      case 'fala':
      case 'pensa': {
        const tam = tamanhoFala(o.texto, o.tipo === 'pensa');
        // eleição: o balão fica no canto de cima à esquerda (livre) apontando para o rosto de quem fala na fileira de eleitores
        const naEleicao = v?.tipo === 'eleicao' ? rostoEleitor(v, o.ia) : null;
        const anc0 = naEleicao ?? ancEm(o.ia, Math.min(o.at + 20, dur - 1));
        const anc = naEleicao ?? lay?.anc[o.ia] ?? anc0;
        const caixa = naEleicao ? {left: 30, top: 40, width: tam.w, height: tam.h} : caixaBalao(anc0, tam.w, tam.h, ocupadas(o), o.tipo === 'pensa' ? 110 : 66);
        const a = lay?.atores.find((q) => q.id === o.ia);
        const nome = a?.disfarce ? a.nome : undefined;
        const sub = a?.disfarce ? `na verdade: ${a.disfarce}` : undefined;
        camadas.push(
          o.tipo === 'fala' ? (
            <BalaoFala key={k} ia={o.ia} texto={o.texto} d={d} dur={o.dur} caixa={caixa} anc={anc} nome={nome} sub={sub} />
          ) : (
            <BalaoPensa key={k} ia={o.ia} texto={o.texto} d={d} dur={o.dur} caixa={caixa} anc={anc} nome={nome} />
          ),
        );
        break;
      }
      case 'radio': {
        const t = tamanhoRadio(o.texto);
        const espia = v?.tipo === 'radio' ? v.espia ?? ESPIA_PADRAO : ESPIA_PADRAO;
        const anc = lay?.anc._radio ?? lay?.anc[espia] ?? null;
        let left = v?.tipo === 'radio' ? 960 - t.w / 2 : 1060 - t.w / 2;
        const top = v?.tipo === 'radio' ? 140 : 230;
        let cx: Caixa = {left, top, width: t.w, height: t.h};
        for (const b of ocupadas(o)) if (sobrepoe(cx, b)) left = b === ZONA_HUD ? ZONA_HUD.left + ZONA_HUD.width + 16 : left;
        cx = {...cx, left: clamp(left, 30, 1890 - t.w)};
        camadas.push(<BalaoRadio key={k} texto={o.texto} d={d} dur={o.dur} caixa={cx} anc={anc} de={espia} />);
        break;
      }
      case 'dona': {
        const t = tamanhoDona(o.texto);
        const daGrade = !!lay?.grade && (v?.tipo === 'close' || v?.tipo === 'revista');
        const fonte = daGrade ? lay?.grade ?? null : lay?.anc._dona ?? null;
        let left: number;
        let top: number;
        if (!fonte) {
          left = 960 - t.w / 2;
          top = 170;
        } else if (daGrade) {
          left = clamp(fonte.x - t.w / 2, 30, 1890 - t.w);
          top = clamp(fonte.y + 90, 170, 1080 - t.h - 30);
        } else {
          top = clamp(fonte.y - t.h - 60, 170, 1080 - t.h - 30);
          left = clamp(fonte.x - t.w / 2, 30, 1890 - t.w);
          if (top + t.h > fonte.y - 10) left = fonte.x > 960 ? clamp(fonte.x - t.w - 110, 30, 1890 - t.w) : clamp(fonte.x + 110, 30, 1890 - t.w);
        }
        if (temHud && top < ZONA_HUD.height && left < ZONA_HUD.width) left = Math.min(1890 - t.w, ZONA_HUD.width + 10);
        camadas.push(<GritoDona key={k} texto={o.texto} d={d} dur={o.dur} caixa={{left, top, width: t.w, height: t.h}} fonte={fonte} />);
        break;
      }
      default:
        break;
    }
  });

  const destaques: React.ReactNode[] = [];
  over.forEach((o, i) => {
    if (!ativo(o, f)) return;
    const d = f - o.at;
    const k = `d${i}`;
    if (o.tipo === 'pista') {
      const area = salaOu(o.area, 'adega');
      let de: Pt = {x: 960, y: 900};
      if (lay && v?.tipo === 'close' && ehSala(o.area) && v.sala === o.area) de = naTela(lay.cam, o.falsa ? SALA_CFG[area].bilhete : SALA_CFG[area].pista);
      else if (lay && v?.tipo === 'corte' && ehSala(o.area)) de = naTela(lay.cam, {x: centroArea(o.area), y: 860});
      destaques.push(<Pista key={k} area={o.area} texto={o.texto} falsa={!!o.falsa} d={d} dur={o.dur} de={de} />);
    } else if (o.tipo === 'segredo') destaques.push(<Segredo key={k} texto={o.texto} d={d} dur={o.dur} />);
    else if (o.tipo === 'numero') destaques.push(<Numero key={k} texto={o.texto} sub={o.sub} d={d} dur={o.dur} />);
  });

  const topo: React.ReactNode[] = [];
  over.forEach((o, i) => {
    if (o.tipo === 'meme' && !semMeme) {
      topo.push(
        <Sequence key={`m${i}`} from={o.at} durationInFrames={o.dur} layout="none">
          {ativo(o, f) ? <Meme id={o.id} info={o.info} d={f - o.at} dur={o.dur} caixa={ZONA_MEME} /> : null}
        </Sequence>,
      );
    } else if (o.tipo === 'selo' && ativo(o, f)) {
      topo.push(<Selo key={`s${i}`} texto={o.texto} cor={o.cor} d={f - o.at} dur={o.dur} caixa={ZONA_SELO} />);
    } else if (o.tipo === 'narra' && ativo(o, f)) {
      topo.push(<Narra key={`n${i}`} d={f - o.at} dur={o.dur} />);
    }
  });

  return (
    <AbsoluteFill style={{background: '#0b0604', overflow: 'hidden'}}>
      <AbsoluteFill style={{transform: `translate(${tremor.x}px, ${tremor.y}px) scale(${kick})`}}>{visual}</AbsoluteFill>
      {camadas}
      {destaques}
      {topo}
      {c.cap && v?.tipo !== 'titulo' ? <FaixaCapitulo texto={c.cap} d={f} dur={Math.min(84, dur)} /> : null}
      {c.hud && temHud ? <HudPoraoView hud={c.hud} prev={prevHud} elenco={elenco} f={f} /> : null}
    </AbsoluteFill>
  );
};

const escolheTrans = (a: CenaPorao, b: CenaPorao, i: number): TipoTrans => {
  const ta = a.visual?.tipo;
  const tb = b.visual?.tipo;
  if (b.entrada === 'alarme') return 'alarme';
  if (b.entrada === 'radio' || (tb === 'radio' && ta !== 'radio')) return 'chiado';
  if (b.entrada === 'porta') return 'porta';
  if (ta === 'casa' && tb !== 'casa' && tb !== 'titulo') return 'grade_desce';
  if (ta !== 'casa' && tb === 'casa' && ta !== 'titulo') return 'grade_sobe';
  if (tb === 'titulo' || ta === 'titulo' || tb === 'placar') return 'iris';
  return i % 2 ? 'tabua' : 'iris';
};

const TransView: React.FC<{tipo: TipoTrans}> = ({tipo}) => {
  const f = useCurrentFrame();
  return <Transicao tipo={tipo} d={f} />;
};

export const PoraoVideo: React.FC<PoraoProps> = ({tl}) => {
  const [h] = useState(() => delayRender('fontes porao'));
  useEffect(() => {
    fontsReady.then(() => continueRender(h));
  }, [h]);

  const cenas = useMemo(() => (Array.isArray(tl?.cenas) ? tl.cenas.filter((c) => c && c.visual) : []), [tl]);
  const elenco = useMemo(() => {
    const vistos: string[] = [];
    for (const c of cenas) for (const id of c.hud?.vivos ?? []) if (!vistos.includes(id)) vistos.push(id);
    const ordem = (id: string) => {
      const i = PRESOS.indexOf(id);
      return i < 0 ? 50 : i;
    };
    return (vistos.length ? vistos : PRESOS).filter((id) => id !== DONA).sort((a, b) => ordem(a) - ordem(b));
  }, [cenas]);

  if (!tl || !cenas.length) {
    return (
      <AbsoluteFill style={{background: '#120b06', alignItems: 'center', justifyContent: 'center', color: '#e8d8b8', fontFamily: 'Poppins, sans-serif', fontSize: 30, fontWeight: 800}}>
        Aguardando timeline_porao.json
      </AbsoluteFill>
    );
  }

  const inicios: number[] = [];
  let cursor = 0;
  for (const c of cenas) {
    inicios.push(cursor);
    cursor += Math.max(1, Math.round(Number(c.dur) || 1));
  }

  return (
    <AbsoluteFill style={{background: '#000'}}>
      {cenas.map((c, i) => (
        <Sequence key={`${c.id || 'cena'}_${i}`} from={inicios[i]} durationInFrames={Math.max(1, Math.round(Number(c.dur) || 1))}>
          <CenaView c={c} idx={i} prevHud={i > 0 ? cenas[i - 1].hud ?? null : null} elenco={elenco} />
        </Sequence>
      ))}
      {cenas.map((c, i) =>
        i > 0 ? (
          <Sequence key={`tr_${i}`} from={Math.max(0, inicios[i] - DUR_TRANS / 2)} durationInFrames={DUR_TRANS}>
            <TransView tipo={escolheTrans(cenas[i - 1], c, i)} />
          </Sequence>
        ) : null,
      )}
    </AbsoluteFill>
  );
};
