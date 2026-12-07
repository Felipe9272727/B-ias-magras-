// Composição principal do "O Porão". Lê public/timeline_porao.json (calcPorao) e renderiza as cenas em sequência,
// SEM áudio (o render é --muted; o áudio é montado fora). Contrato: video/youtube/porao/ESQUEMA.md.
// - Câmera sempre fluida (deriva + passeio + foco suave em quem fala), tremor de câmera nos impactos.
// - Overlays: fala, pensa, radio, dona, selo, meme, numero, segredo, pista, acao, anda, efeito, narra.
// - Transições próprias de 14 quadros centradas no corte, com as duas cenas juntas na tela (sem quadro preto):
//   tábua varrendo, zoom, íris (só na troca de dia), assoalho (casa <-> porão), chiado (rádio), alarme, porta.
// - v5: rótulos de nome, títulos, selos e HUD na camada de tela (a câmera nunca corta); HUD grande.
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
import {DUR_TRANS, Efeito, EstiloTrans, estiloEntra, estiloSai, MEIA_TRANS, TipoTrans, Transicao, tremorCena} from './EfeitosPorao';
import {HudPoraoView} from './HudPorao';
import {
  areaBalao, BalaoFala, BalaoPensa, BalaoRadio, CAB_BALAO, caixaBalao, CaixaBalao, caixaRadio, FaixaCapitulo, ZONA_CAPITULO, GritoDona, Meme, Narra, Numero, Pista, Rotulos, Segredo, Selo, tamanhoDona, tamanhoFala,
} from './OverlaysPorao';
import {
  Caixa, CenaPorao, clamp, DONA, ehSala, ESPIA_PADRAO, HudPorao, OverPorao, PRESOS, Pt, sobrepoe, TimelinePorao, ZONA_HUD, ZONA_MEME, ZONA_SELO, ZONAS_HUD,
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
export const normaliza = (lista: unknown, durCena: number): OverPorao[] => {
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

export const calcLayout = (c: CenaPorao, over: OverPorao[], f: number, dur: number, seed: number): Layout | null => {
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

export const temHudCena = (c: CenaPorao) => !!c.hud && !c.hud.esconder;
// caixas ocupadas por selo/meme durante a vida de um overlay (o HUD entra à parte, como zona proibida)
const ocupadasDe = (over: OverPorao[], o: OverPorao): Caixa[] => {
  const r: Caixa[] = [];
  if (over.some((q) => q.tipo === 'meme' && cruza(q, o))) r.push(ZONA_MEME);
  if (over.some((q) => q.tipo === 'selo' && cruza(q, o))) r.push(ZONA_SELO);
  return r;
};
// caixa final de um balão de fala/pensamento (fixa durante o balão inteiro); também usada pela varredura de testes
export const caixaFalaCena = (c: CenaPorao, idx: number, over: OverPorao[], o: OverPorao & {tipo: 'fala' | 'pensa'}, lay?: Layout | null, fLay?: number): CaixaBalao => {
  const dur = Math.max(1, Math.round(Number(c.dur) || 1));
  const v = c.visual;
  const seed = idx * 1.37 + 0.5;
  const duras = temHudCena(c) ? ZONAS_HUD : [];
  const tam = tamanhoFala(o.texto, o.tipo === 'pensa');
  const naEleicao = v?.tipo === 'eleicao' ? rostoEleitor(v, o.ia) : null;
  if (naEleicao) {
    // eleição: canto de cima à esquerda (livre) apontando para o rosto na fileira de eleitores
    const cx = {left: 30, top: 40 + CAB_BALAO, width: tam.w, height: tam.h, escala: 1};
    return duras.some((z) => sobrepoe(areaBalao(cx), z)) ? caixaBalao(naEleicao, tam.w, tam.h, [], 66, duras) : cx;
  }
  const fr = Math.min(o.at + 20, dur - 1);
  const l = lay && fLay === fr ? lay : calcLayout(c, over, fr, dur, seed);
  const anc0 = l?.anc[o.ia] ?? null;
  return caixaBalao(anc0, tam.w, tam.h, ocupadasDe(over, o), o.tipo === 'pensa' ? 110 : 66, duras);
};
// caixa do grito da dona (fora do HUD)
export const caixaDonaCena = (c: CenaPorao, o: OverPorao & {tipo: 'dona'}, lay: Layout | null): Caixa => {
  const v = c.visual;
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
  if (temHudCena(c)) {
    // o grito tem raios/estrela que passam ~20 px da caixa: desvia do HUD com essa folga
    for (const z of ZONAS_HUD) {
      const cx = {left: left - 20, top: top - 20, width: t.w + 40, height: t.h + 40};
      if (sobrepoe(cx, z)) {
        const dir = z.left + z.width + 24;
        if (dir + t.w <= 1890) left = Math.max(left, dir);
        else top = Math.max(top, z.top + z.height + 24);
      }
    }
  }
  return {left, top, width: t.w, height: t.h};
};

// cena dentro da sua Sequence, que começa `pre` quadros antes da cena (transição de entrada) e vai `pos` quadros além
const CenaView: React.FC<PropsCena & {pre: number; pos: number; entra: TipoTrans | null; sai: TipoTrans | null}> = ({pre, pos, entra, sai, ...p}) => {
  const g = useCurrentFrame();
  const dur = Math.max(1, Math.round(Number(p.c.dur) || 1));
  const f = g - pre;
  let estilo: EstiloTrans = {};
  if (entra && f < MEIA_TRANS) estilo = estiloEntra(entra, (f + MEIA_TRANS) / DUR_TRANS);
  else if (sai && pos > 0 && f >= dur - MEIA_TRANS) estilo = estiloSai(sai, (f - (dur - MEIA_TRANS)) / DUR_TRANS);
  // encenação (de outro arquivo) não recebe quadro negativo: congela o 1º quadro durante a entrada
  const fc = p.c.visual?.tipo === 'encenacao' ? Math.max(0, f) : f;
  return <CenaConteudo {...p} f={fc} desloc={pre} estilo={estilo} />;
};

// conteúdo da cena como função pura do quadro (semMeme: só para testes fora do Remotion)
// f pode passar um pouco do fim (ou ser negativo) durante as transições; `desloc` = início da Sequence antes da cena.
export const CenaConteudo: React.FC<PropsCena & {f: number; semMeme?: boolean; desloc?: number; estilo?: EstiloTrans}> = ({c, idx, prevHud, elenco, f, semMeme, desloc = 0, estilo}) => {
  const dur = Math.max(1, Math.round(Number(c.dur) || 1));
  const over = useMemo(() => normaliza(c.over, dur), [c.over, dur]);
  const v = c.visual;
  const seed = idx * 1.37 + 0.5;
  const lay = calcLayout(c, over, f, dur, seed);
  const tremor = tremorCena(over, f);
  // encenação leva um "kick" leve; título, eleição e placar ficam firmes (nada encosta na borda)
  const kick = lay ? 1 : v?.tipo === 'encenacao' ? zKick(over, f, 0.02) : 1;
  const temHud = !!c.hud && !c.hud.esconder;
  const zonasHud = temHud ? ZONAS_HUD : [];

  // caixas ocupadas por selo/meme durante a vida de um overlay (+ HUD)
  const ocupadas = (o: OverPorao): Caixa[] => [...zonasHud, ...ocupadasDe(over, o)];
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
  const textos: Caixa[] = []; // balões e caixas de texto na tela (os rótulos de nome desviam deles)
  const falando = new Set<string>(); // quem tem balão agora (o nome já está no balão)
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
        // a caixa (fixa) já desvia do HUD inteiro, contando o nome em cima do balão
        const naEleicao = v?.tipo === 'eleicao' ? rostoEleitor(v, o.ia) : null;
        const caixa = caixaFalaCena(c, idx, over, o, lay, f);
        const anc = naEleicao ?? lay?.anc[o.ia] ?? ancEm(o.ia, Math.min(o.at + 20, dur - 1));
        const a = lay?.atores.find((q) => q.id === o.ia);
        textos.push({left: caixa.left, top: caixa.top - 50, width: caixa.width, height: caixa.height + 50});
        falando.add(o.ia);
        const nome = a?.disfarce ? a.nome : undefined;
        const sub = a?.disfarce ? `na verdade: ${a.disfarce}` : undefined;
        camadas.push(
          o.tipo === 'fala' ? (
            <BalaoFala key={k} ia={o.ia} texto={o.texto} d={d} dur={o.dur} caixa={caixa} anc={anc} nome={nome} sub={sub} escala={caixa.escala} />
          ) : (
            <BalaoPensa key={k} ia={o.ia} texto={o.texto} d={d} dur={o.dur} caixa={caixa} anc={anc} nome={nome} escala={caixa.escala} />
          ),
        );
        break;
      }
      case 'radio': {
        // caixa de transmissão embaixo, centrada (não cobre rosto nem HUD), com "ESPIÃO (MiniMax) → DONA" no topo
        const espia = v?.tipo === 'radio' ? v.espia ?? ESPIA_PADRAO : ESPIA_PADRAO;
        // o fio do rádio sai do aparelho (tela dividida) ou do peito do espião (nunca risca o rosto)
        const ae = lay?.atores.find((q) => q.id === espia);
        const peito = lay && ae ? naTela(lay.cam, {x: ae.x, y: ae.chao + ae.dy - ae.altura * 0.48}) : null;
        const anc = lay?.anc._radio ?? peito ?? lay?.anc[espia] ?? null;
        const cxr = caixaRadio(o.texto);
        textos.push({left: cxr.left, top: cxr.top - 60, width: cxr.width, height: cxr.height + 60});
        camadas.push(<BalaoRadio key={k} texto={o.texto} d={d} dur={o.dur} caixa={cxr} anc={anc} de={espia} />);
        break;
      }
      case 'dona': {
        const daGrade = !!lay?.grade && (v?.tipo === 'close' || v?.tipo === 'revista');
        const fonte = daGrade ? lay?.grade ?? null : lay?.anc._dona ?? null;
        const cxd = caixaDonaCena(c, o, lay);
        textos.push(cxd);
        camadas.push(<GritoDona key={k} texto={o.texto} d={d} dur={o.dur} caixa={cxd} fonte={fonte} />);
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
      // alguém falando junto: o papel vai para o canto que menos cobre rostos (nunca o de quem fala), menor e sem escurecer
      const fala = over.find((q) => (q.tipo === 'fala' || q.tipo === 'pensa') && cruza(q, o));
      const radio = over.find((q) => q.tipo === 'radio' && cruza(q, o));
      let centro: Pt = {x: 960, y: radio ? 440 : 540};
      let escala = radio ? 0.78 : 1;
      if (fala && (fala.tipo === 'fala' || fala.tipo === 'pensa')) {
        // a câmera anda durante a pista: confere os rostos no começo, no meio e no fim dela
        const ruins: {b: Caixa; peso: number}[] = [];
        for (const fr0 of [o.at + 12, o.at + o.dur / 2, o.at + o.dur - 12]) {
          const fr = clamp(Math.round(fr0), 0, dur - 1);
          const l = fr === f ? lay : calcLayout(c, over, fr, dur, seed);
          const quemFala = over.filter((q) => (q.tipo === 'fala' || q.tipo === 'pensa') && q.at <= fr && fr < q.at + q.dur).map((q) => (q.tipo === 'fala' || q.tipo === 'pensa' ? q.ia : ''));
          const raio = 150 * (l?.cam.s ?? 1);
          for (const [id, pt] of Object.entries(l?.anc ?? {}))
            if (!id.startsWith('_')) ruins.push({b: {left: pt.x - raio, top: pt.y - raio * 1.1, width: 2 * raio, height: raio * 2.3}, peso: quemFala.includes(id) ? 12 : 2});
        }
        ruins.push(
          ...zonasHud.map((b) => ({b, peso: 6})),
          ...(radio && radio.tipo === 'radio' ? [{b: caixaRadio(radio.texto), peso: 8}] : []),
        );
        const area = (a: Caixa, b: Caixa) => Math.max(0, Math.min(a.left + a.width, b.left + b.width) - Math.max(a.left, b.left)) * Math.max(0, Math.min(a.top + a.height, b.top + b.height) - Math.max(a.top, b.top));
        let melhor = Infinity;
        for (const es of [0.8, 0.68])
          for (const cx of [1440, 480, 1200, 720, 960])
            for (const cy of [560, 700, 800, 870]) {
              const w = 860 * es;
              const h = (o.falsa ? 600 : 500) * es;
              const b: Caixa = {left: cx - w / 2, top: cy - h / 2, width: w, height: h};
              if (b.left < 30 || b.left + b.width > 1890 || b.top < 30 || b.top + b.height > 1050) continue;
              const custo = ruins.reduce((sm, r) => sm + r.peso * area(b, r.b), 0) / 1000 + (es < 0.8 ? 40 : 0) + Math.abs(cx - 960) * 0.02;
              if (custo < melhor) {
                melhor = custo;
                centro = {x: cx, y: cy};
                escala = es;
              }
            }
      }
      destaques.push(
        <Pista key={k} area={o.area} texto={o.texto} falsa={!!o.falsa} quem={o.quem} d={d} dur={o.dur} de={de} centro={centro} escala={escala} escurece={!fala} />,
      );
    } else if (o.tipo === 'segredo') destaques.push(<Segredo key={k} texto={o.texto} d={d} dur={o.dur} />);
    else if (o.tipo === 'numero') destaques.push(<Numero key={k} texto={o.texto} sub={o.sub} d={d} dur={o.dur} />);
  });

  const topo: React.ReactNode[] = [];
  over.forEach((o, i) => {
    if (o.tipo === 'meme' && !semMeme) {
      topo.push(
        <Sequence key={`m${i}`} from={o.at + desloc} durationInFrames={o.dur} layout="none">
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
    <AbsoluteFill style={{overflow: 'hidden', ...estilo?.fora}}>
      {/* o fundo vai junto com a cena (nas transições que deslizam, a cena de baixo aparece; nunca uma faixa preta) */}
      <AbsoluteFill style={{background: '#0b0604', ...estilo?.dentro}}>
        <AbsoluteFill style={{transform: `translate(${tremor.x}px, ${tremor.y}px) scale(${kick})`}}>{visual}</AbsoluteFill>
        {lay?.rotulos?.length ? (
          <Rotulos
            lista={lay.rotulos.filter((r) => !falando.has(r.id))}
            evitar={[...zonasHud, ...textos, ...(c.cap && v?.tipo !== 'titulo' && f < Math.min(84, dur) ? [ZONA_CAPITULO] : [])]}
            fs={v?.tipo === 'corte' ? 34 : 35}
          />
        ) : null}
        {camadas}
        {destaques}
        {topo}
        {c.cap && v?.tipo !== 'titulo' ? <FaixaCapitulo texto={c.cap} d={f} dur={Math.min(84, dur)} /> : null}
      </AbsoluteFill>
      {c.hud && temHud ? <HudPoraoView hud={c.hud} prev={prevHud} elenco={elenco} f={f} over={over} /> : null}
    </AbsoluteFill>
  );
};

const diaDe = (c: CenaPorao) => c.dia ?? c.hud?.dia ?? null;
export const escolheTrans = (a: CenaPorao, b: CenaPorao, i: number): TipoTrans => {
  const ta = a.visual?.tipo;
  const tb = b.visual?.tipo;
  if (b.entrada === 'alarme') return 'alarme';
  if (b.entrada === 'radio' || (tb === 'radio' && ta !== 'radio')) return 'chiado';
  if (b.entrada === 'porta') return 'porta';
  // íris só quando muda o dia (e nunca entre cartões de título)
  const da = diaDe(a);
  const db = diaDe(b);
  if (da !== null && db !== null && da !== db && ta !== 'titulo' && tb !== 'titulo' && i > 1) return 'iris';
  if (ta === 'casa' && tb !== 'casa' && tb !== 'titulo') return 'grade_desce';
  if (ta !== 'casa' && tb === 'casa' && ta !== 'titulo') return 'grade_sobe';
  if (tb === 'titulo' || ta === 'titulo' || tb === 'placar') return 'zoom';
  if (b.entrada === 'whoosh') return i % 2 ? 'madeira' : 'madeira_esq';
  return (['madeira', 'zoom', 'madeira_esq'] as TipoTrans[])[i % 3];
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
      {cenas.map((c, i) => {
        // cada cena entra MEIA_TRANS quadros antes do corte e sai MEIA_TRANS depois (as duas juntas na transição);
        // o início de cada cena no tempo não muda (o áudio montado fora continua sincronizado)
        const pre = i > 0 ? Math.min(MEIA_TRANS, inicios[i]) : 0;
        const pos = i < cenas.length - 1 ? MEIA_TRANS : 0;
        const dur = Math.max(1, Math.round(Number(c.dur) || 1));
        return (
          <Sequence key={`${c.id || 'cena'}_${i}`} from={inicios[i] - pre} durationInFrames={dur + pre + pos}>
            <CenaView
              c={c} idx={i} prevHud={i > 0 ? cenas[i - 1].hud ?? null : null} elenco={elenco} pre={pre} pos={pos}
              entra={i > 0 ? escolheTrans(cenas[i - 1], c, i) : null} sai={i < cenas.length - 1 ? escolheTrans(c, cenas[i + 1], i + 1) : null}
            />
          </Sequence>
        );
      })}
      {cenas.map((c, i) =>
        i > 0 ? (
          <Sequence key={`tr_${i}`} from={Math.max(0, inicios[i] - MEIA_TRANS)} durationInFrames={DUR_TRANS}>
            <TransView tipo={escolheTrans(cenas[i - 1], c, i)} />
          </Sequence>
        ) : null,
      )}
    </AbsoluteFill>
  );
};
