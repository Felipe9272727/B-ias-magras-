// Composição principal de "OS JOGOS DA INFÂNCIA". Lê public/timeline_jogos.json (calcJogos) e renderiza as cenas
// em sequência, SEM áudio (o render é --muted; o áudio é montado fora). Contrato: video/youtube/jogos/ESQUEMA.md.
// Base: PoraoVideo (copiado e adaptado; o Porão não é editado).
// - Câmera sempre com deriva, voando até quem fala; kick nos selos, punch-in nas falas, tremor nos impactos.
// - Overlays: fala, pensa, selo, meme, numero, segredo, narra, acao, efeito, elimina (placa do Inspetor + moedas +
//   HUD), contador (piada recorrente), inscrito ("ideia de @fulano").
// - Transições de 14 quadros com as duas cenas juntas (nunca quadro preto): giz, zoom, bandeirinha, moeda.
// - Rótulos, balões, selos e HUD na camada de tela (a câmera nunca corta); balão nunca por trás do HUD.
import React, {useEffect, useMemo, useState} from 'react';
import {AbsoluteFill, continueRender, delayRender, Sequence, staticFile, useCurrentFrame, type CalculateMetadataFunction} from 'remotion';
import {fontsReady} from '../fonts';
import {zKick} from '../porao/AtoresPorao';
import {
  BatatinhaView, BiscoitoView, CaboView, CloseView, CtxCena, FinalView, GudeView, layoutBatatinha, layoutBiscoito, layoutCabo, layoutClose, layoutFinal, layoutGude, LayoutJ,
  caixasRostoJ, layoutPonte, linhaAnda, placarGude, placarNumero, pontoDe, PonteView,
} from './CenasJogos';
import {DUR_TRANS_J, EfeitoJ, estiloEntraJ, EstiloTransJ, estiloSaiJ, MEIA_TRANS_J, TipoTransJ, TransicaoJ, tremorCenaJ} from './EfeitosJogos';
import {IDS_JOGOS} from './elenco';
import {Hud} from './Hud';
import {
  areaBalao, BalaoFala, BalaoPensa, caixaBalao, CaixaBalao, Contador, ZONA_CONTADOR_TOPO, DUR_PLACA, FaixaCapitulo, Meme, MoedasVoando, Narra, Numero, PlacaInspetor, Rotulos, Segredo, Selo, SeloInscrito,
  tamanhoFala, ZONA_CAPITULO_J,
} from './OverlaysJogos';
import {CofrinhoView, ElencoView, PlacarView, TabelaView, TituloView} from './TelasJogos';
import {BarraMusica, Contagem, Fios, PlacarDuelo, Quadros, ZONA_DUELO, ZONA_MUSICA} from './ExtrasJogos';
import {
  Caixa, CenaJogos, clamp, HudJogos, idDe, MOEDAS_PADRAO, NOME_JOGO_HUD, OverEliminaJ, OverJogos, sobrepoe, TimelineJogos, ZONA_CONTADOR, ZONA_PLACA, ZONA_SELO_J, ZONAS_HUD_J,
} from './tiposJogos';

export type JogosProps = {tl: TimelineJogos | null};

const fazCalc = (arquivo: string): CalculateMetadataFunction<JogosProps> => async ({props}) => {
  let tl = props.tl;
  if (!tl) {
    const res = await fetch(staticFile(arquivo));
    tl = (await res.json()) as TimelineJogos;
  }
  const cenas = Array.isArray(tl?.cenas) ? tl.cenas : [];
  const total = cenas.reduce((acc, c) => acc + Math.max(1, Math.round(Number(c?.dur) || 0)), 0);
  return {durationInFrames: Math.max(30, total), fps: tl?.fps && tl.fps > 0 ? tl.fps : 30, props: {tl}};
};
export const calcJogos = fazCalc('timeline_jogos.json');
export const calcJogosExemplo = fazCalc('timeline_jogos_exemplo.json');

// overlays com ia normalizada (aceita nome do log), dur ausente = até o fim da cena, nada passa do fim da cena
export const normalizaJ = (lista: unknown, durCena: number): OverJogos[] => {
  if (!Array.isArray(lista)) return [];
  return (lista as OverJogos[])
    .filter((o) => o && typeof o.tipo === 'string' && typeof o.at === 'number')
    .map((o) => {
      const at = Math.max(0, Math.round(o.at));
      const minimo = o.tipo === 'elimina' ? DUR_PLACA : 1;
      const bruto = typeof o.dur === 'number' && o.dur > 0 ? Math.round(o.dur) : durCena - at;
      const r = {...o, at, dur: Math.max(1, Math.min(Math.max(bruto, minimo), durCena - at))} as OverJogos;
      if ('ia' in r && typeof r.ia === 'string') (r as {ia: string}).ia = idDe(r.ia);
      return r;
    })
    .filter((o) => o.at < durCena);
};

export const TELAS = ['titulo', 'placar', 'elenco', 'cofrinho', 'tabela'];
export const calcLayoutJ = (c: CenaJogos, over: OverJogos[], f: number, dur: number, seed: number): LayoutJ | null => {
  const v = c.visual;
  switch (v?.tipo) {
    case 'batatinha': return layoutBatatinha(v, over, f, dur, seed);
    case 'biscoito': return layoutBiscoito(v, over, f, dur, seed);
    case 'cabo': return layoutCabo(v, over, f, dur, seed);
    case 'gude': return layoutGude(v, over, f, dur, seed);
    case 'ponte': return layoutPonte(v, over, f, dur, seed);
    case 'final': return layoutFinal(v, over, f, dur, seed);
    case 'close': return layoutClose(v, over, f, dur, seed);
    default: return null;
  }
};

const ativo = (o: OverJogos, f: number) => f >= o.at && f < o.at + o.dur;
const cruza = (a: {at: number; dur: number}, b: {at: number; dur: number}) => a.at < b.at + b.dur && b.at < a.at + a.dur;

export const temHudJ = (c: CenaJogos) => !!c.hud && !c.hud.esconder && (c.hud.jogo ?? c.jogo ?? 0) > 0 && !TELAS.includes(c.visual?.tipo ?? '');

// ---------- HUD no quadro (eliminações da cena atualizam vivas, rostos e o prêmio) ----------
const T_ELIM = 10; // quadros depois do `elimina` em que a pessoa sai das VIVAS
const T_MOEDA = 36; // as moedas chegam no cofrinho do HUD
export type HudAgora = {jogo: number; nome: string; vivas: number; valor: number; eliminadas: string[]; pulsoValor: number | null; pulsoVivas: number | null};
export const hudAgora = (c: CenaJogos, over: OverJogos[], f: number): HudAgora => {
  const h: HudJogos = c.hud ?? {};
  const jogo = h.jogo ?? c.jogo ?? 0;
  const elim = (h.eliminadas ?? []).map(idDe);
  let vivas = h.vivas ?? 12 - elim.length;
  let valor = h.valor ?? elim.length * (h.moedas ?? MOEDAS_PADRAO);
  let pulsoValor: number | null = null;
  let pulsoVivas: number | null = null;
  for (const o of over) {
    if (o.tipo !== 'elimina' || elim.includes(o.ia) && f < o.at) continue;
    if (f >= o.at + T_ELIM && !elim.includes(o.ia)) {
      elim.push(o.ia);
      vivas -= 1;
      pulsoVivas = f - o.at - T_ELIM;
    }
    if (f >= o.at + T_MOEDA) {
      valor = typeof o.valor === 'number' ? o.valor : valor + (h.moedas ?? MOEDAS_PADRAO);
      pulsoValor = f - o.at - T_MOEDA;
    }
  }
  return {jogo, nome: h.nome ?? NOME_JOGO_HUD[jogo] ?? '', vivas: Math.max(0, vivas), valor, eliminadas: elim, pulsoValor, pulsoVivas};
};

// zonas proibidas para balões durante a vida de um overlay
// R5: a faixa de capítulo desce para baixo quando, em cima, ela taparia algum rosto
const capTopJ = (c: CenaJogos, idx: number, over: OverJogos[]): number => {
  const dur = Math.max(1, Math.round(Number(c.dur) || 1));
  const l = calcLayoutJ(c, over, Math.min(30, dur - 1), dur, idx * 1.37 + 0.5);
  if (!l) return 290;
  const rostos = [...caixasRostoJ(c.visual?.tipo === 'final', l).map((r) => r.cx), ...(l.zonas ?? []), ...l.rotulos.map(caixaRotulo)];
  const custo = (top: number) => rostos.reduce((a, r) => a + area(r, {left: 200, top, width: 1520, height: 180}), 0);
  return [290, 800, 560].reduce((m, t) => (custo(t) < custo(m) - 2000 ? t : m), 290);
};
// R6: a placa do Inspetor: no gude desce um pouco; no final (mapa em tela cheia) sobe para o alto, longe das peças do meio
const memoPlacaJ = new Map<string, {desloca: number; desce: number}>();
const placaDesJ = (c: CenaJogos): {desloca: number; desce: number} => {
  if (c.visual?.tipo === 'gude') return {desloca: 100, desce: 70};
  if (c.visual?.tipo !== 'final') return {desloca: 0, desce: 0};
  const k = `${c.id}:${c.dur}`;
  const m = memoPlacaJ.get(k);
  if (m) return m;
  // no final: no alto, à direita ou à esquerda (onde tiver menos peça e nome)
  const over = c.over ?? [];
  const el = over.find((q) => q.tipo === 'elimina');
  const dur = Math.max(1, Math.round(Number(c.dur) || 1));
  const opcoes = [{desloca: 0, desce: -400}, {desloca: -1070, desce: -375}];
  let melhor = opcoes[0];
  if (el) {
    let menor = Infinity;
    for (const op of opcoes) {
      const z: Caixa = {...ZONA_PLACA, left: ZONA_PLACA.left + 0.9 * op.desloca, top: ZONA_PLACA.top + op.desce};
      let custo = 0;
      for (let fq = el.at + 12; fq <= el.at + Math.max(el.dur, DUR_PLACA); fq += 8) {
        const l = calcLayoutJ(c, over, clamp(fq, 0, dur - 1), dur, 0.5);
        if (!l) continue;
        custo += caixasRostoJ(true, l).reduce((a, r) => a + area(r.cx, z) * 4, 0) + [...l.rotulos.map(caixaRotulo), ...(l.zonas ?? [])].reduce((a, r) => a + area(r, z), 0);
      }
      if (custo < menor - 1) {
        menor = custo;
        melhor = op;
      }
    }
  }
  memoPlacaJ.set(k, melhor);
  return melhor;
};
const zonaPlacaJ = (c: CenaJogos): Caixa => {
  const p = placaDesJ(c);
  return {...ZONA_PLACA, left: ZONA_PLACA.left + 0.9 * p.desloca, top: ZONA_PLACA.top + p.desce};
};
// R6: no final (mapa em tela cheia) o contador vai para cima ou para baixo, onde não cobre peça nem nome
const contTopoJ = (c: CenaJogos, idx: number, over: OverJogos[]): boolean => {
  if (c.visual?.tipo !== 'final') return false;
  const cont = over.find((q) => q.tipo === 'contador');
  if (!cont) return true;
  const dur = Math.max(1, Math.round(Number(c.dur) || 1));
  let cBaixo = 0;
  let cTopo = 0;
  for (const fq of [cont.at + 10, Math.round((cont.at + dur) / 2), dur - 10]) {
    const l = calcLayoutJ(c, over, clamp(fq, 0, dur - 1), dur, idx * 1.37 + 0.5);
    if (!l) continue;
    const cx = [...caixasRostoJ(true, l).map((r) => r.cx), ...l.rotulos.map(caixaRotulo), ...(l.zonas ?? [])];
    cTopo += cx.reduce((a, r) => a + area(r, ZONA_CONTADOR_TOPO), 0);
    cBaixo += cx.reduce((a, r) => a + area(r, ZONA_CONTADOR), 0);
  }
  return cTopo <= cBaixo;
};
const zonaCapJ = (top: number): Caixa => ({...ZONA_CAPITULO_J, top: top - 50});
const durasDe = (c: CenaJogos, over: OverJogos[], o: {at: number; dur: number}, lay: LayoutJ | null, idx = 0): Caixa[] => {
  const r: Caixa[] = temHudJ(c) ? [...ZONAS_HUD_J] : [];
  if (over.some((q) => q.tipo === 'contador' && cruza(q, o))) r.push(contTopoJ(c, idx, over) ? ZONA_CONTADOR_TOPO : ZONA_CONTADOR);
  if (over.some((q) => q.tipo === 'elimina' && cruza({at: q.at, dur: Math.max(q.dur, DUR_PLACA)}, o))) r.push(zonaPlacaJ(c));
  if (lay?.zonas) r.push(...lay.zonas);
  if (c.visual?.tipo === 'gude' && !c.visual.semPlacar) r.push(ZONA_DUELO);
  if (c.visual?.tipo === 'batatinha' && c.visual.musica) r.push(c.visual.musicaSecreta ? {left: 1050, top: 320, width: 800, height: 250} : ZONA_MUSICA);
  if (c.cap && c.visual?.tipo !== 'titulo' && o.at < Math.min(84, Number(c.dur) || 0)) r.push(zonaCapJ(capTopJ(c, idx, over)));
  return r;
};
const moles = (c: CenaJogos, idx: number, over: OverJogos[], o: {at: number; dur: number}): Caixa[] => {
  const r: Caixa[] = [];
  for (const q of over) if ((q.tipo === 'selo' || q.tipo === 'inscrito') && cruza(q, o)) r.push(seloCaixaJ(c, idx, over, q));
  if (c.visual?.tipo === 'gude') r.push({left: 700, top: 600, width: 520, height: 440}); // R6: a mão (evita, sem tapar rosto)
  return r;
};

// R5: o selo escolhe o canto que não tapa rosto, nome, número grande, contador nem placa
const caixaRotulo = (r: {x: number; y: number; nome: string}): Caixa => {
  const w = r.nome.length * 44 * 0.62 + 40;
  return {left: r.x - w / 2, top: r.y - 200, width: w, height: 200};
};
export const seloCaixaJ = (c: CenaJogos, idx: number, over: OverJogos[], q: OverJogos): Caixa => {
  const dur = Math.max(1, Math.round(Number(c.dur) || 1));
  const v = c.visual;
  const hud = temHudJ(c);
  const cands: Caixa[] = [ZONA_SELO_J, ZONA_SELO_BAIXO, {left: 30, top: 880, width: 760, height: 150}, ...(hud ? [] : [{left: 30, top: 226, width: 760, height: 150}]), {left: 1130, top: 560, width: 760, height: 150}];
  if (q.tipo === 'selo' && q.pos === 'baixo') cands.unshift(ZONA_SELO_BAIXO);
  const imp: {cx: Caixa; peso: number}[] = [];
  for (const fr of [q.at + 6, q.at + Math.floor(q.dur / 2)]) {
    const l = calcLayoutJ(c, over, Math.min(fr, dur - 1), dur, idx * 1.37 + 0.5);
    if (!l) continue;
    caixasRostoJ(v?.tipo === 'final', l).forEach((r) => imp.push({cx: r.cx, peso: 6}));
    for (const o of over) if ((o.tipo === 'fala' || o.tipo === 'pensa') && cruza(o, q) && l.anc[o.ia]) imp.push({cx: {left: l.anc[o.ia].x - 500, top: l.anc[o.ia].y - 420, width: 1000, height: 400}, peso: 3}); // onde o balão costuma ir
    l.rotulos.forEach((r) => imp.push({cx: caixaRotulo(r), peso: 3}));
    (l.zonas ?? []).forEach((z) => imp.push({cx: z, peso: 4}));
  }
  if (hud) ZONAS_HUD_J.forEach((z) => imp.push({cx: z, peso: 8}));
  if (c.cap && v?.tipo !== 'titulo' && q.at < Math.min(84, dur)) imp.push({cx: zonaCapJ(capTopJ(c, idx, over)), peso: 10});
  for (const o of over) {
    if (!cruza(o, q)) continue;
    if (o.tipo === 'contador') imp.push({cx: contTopoJ(c, idx, over) ? ZONA_CONTADOR_TOPO : ZONA_CONTADOR, peso: 8});
    if (o.tipo === 'elimina') imp.push({cx: zonaPlacaJ(c), peso: 8});
    if (o.tipo === 'quadros') imp.push({cx: {left: 100, top: 240, width: 1720, height: 680}, peso: 8});
    if (o.tipo === 'numero' && !(v?.tipo === 'gude' && !v.semPlacar && !o.sub && !o.grande && placarNumero(o.texto))) {
      const pn = posNumeroJ(c, idx, over, o);
      imp.push({cx: {left: pn.cx - 560, top: pn.cy - 230, width: 1120, height: 480}, peso: 6});
    }
  }
  if (v?.tipo === 'gude') {
    imp.push({cx: {left: 600, top: 400, width: 720, height: 680}, peso: 5});
    if (!v.semPlacar) imp.push({cx: ZONA_DUELO, peso: 8});
  }
  if (v?.tipo === 'batatinha' && v.musica) imp.push({cx: v.musicaSecreta ? {left: 1050, top: 320, width: 800, height: 250} : ZONA_MUSICA, peso: 8});
  let melhor = cands[0];
  let menor = Infinity;
  cands.forEach((cand, i) => {
    const custo = imp.reduce((a, x) => a + area(cand, x.cx) * x.peso, 0) + i * 3000;
    if (custo < menor) {
      menor = custo;
      melhor = cand;
    }
  });
  return melhor;
};

// selo: canto de cima (padrão) ou de baixo (quando o canto de cima tem coisa do cenário)
const ZONA_SELO_BAIXO: Caixa = {left: 1130, top: 880, width: 760, height: 150};
const zonaSelo = (q: OverJogos): Caixa => (q.tipo === 'selo' && q.pos === 'baixo' ? ZONA_SELO_BAIXO : ZONA_SELO_J);

// número grande: no meio, ou onde não cobre rosto nem placar (ex.: "12 X 8" com a HY4 no centro)
export const posNumeroJ = (c: CenaJogos, idx: number, over: OverJogos[], o: OverJogos & {tipo: 'numero'}): {cx: number; cy: number; fsMax: number; largura: number} => {
  const dur = Math.max(1, Math.round(Number(c.dur) || 1));
  const v = c.visual;
  const gude = v?.tipo === 'gude';
  // no gude (fora a abertura): número menor, logo abaixo do placar, longe da mão e dos rostos
  const gudeTopo = gude && !String(c.id).startsWith('ab_') && !o.fica;
  const fsMax = gudeTopo ? 120 : gude ? 170 : 300;
  const len = o.texto.length;
  const fs = Math.min(fsMax, len <= 3 ? 300 : len <= 6 ? 230 : len <= 10 ? 170 : 120, Math.floor(1700 / Math.max(1, len * 0.58)));
  const w = len * fs * 0.6;
  const h = fs * 1.1 + (o.sub ? 96 : 0);
  const l = calcLayoutJ(c, over, Math.min(o.at + 10, dur - 1), dur, idx * 1.37 + 0.5);
  const cabecas = [...Object.values(l?.anc ?? {}).map((p) => ({left: p.x - 130, top: p.y - 150, width: 260, height: 300})), ...(l ? caixasRostoJ(v?.tipo === 'final', l).map((r) => r.cx) : [])];
  const nomes = [...(l?.rotulos ?? []).map(caixaRotulo), ...(l?.zonas ?? [])];
  const duras: Caixa[] = [...(temHudJ(c) ? ZONAS_HUD_J : []), ...(gude && !v.semPlacar ? [ZONA_DUELO] : [])];
  if (gude) duras.push({left: 640, top: 640, width: 640, height: 440}); // a mão aberta
  // R5: no final e na pergunta que fica, o número vai para o terço de cima (nunca sobre a ZONA nem sobre os rostos)
  const cands = gudeTopo
    ? [{cx: 960, cy: 365}]
    : o.fica || v?.tipo === 'final'
      ? [{cx: 960, cy: 300}, {cx: 960, cy: 360}, {cx: 960, cy: 850}, {cx: 960, cy: 560}, {cx: 560, cy: 470}, {cx: 1360, cy: 470}, {cx: 960, cy: 760}]
      : [{cx: 960, cy: 560}, {cx: 960, cy: 430}, {cx: 560, cy: 470}, {cx: 1360, cy: 470}, {cx: 960, cy: 760}, {cx: 960, cy: 880}, {cx: 960, cy: 300}];
  // R5: também as laterais, com letra menor e a legenda quebrada em linhas (ex.: a fila da batatinha no meio da tela)
  type CandN = {cx: number; cy: number; lw?: number; fm?: number};
  const todas: CandN[] = gudeTopo || o.fica ? cands : [...cands, {cx: 1500, cy: 470, lw: 680, fm: 120}, {cx: 420, cy: 470, lw: 680, fm: 120}, {cx: 1500, cy: 700, lw: 680, fm: 120}, {cx: 420, cy: 700, lw: 680, fm: 120}];
  const sw0 = o.sub ? Math.min(1500, o.sub.length * 60 * 0.62) : 0;
  const geo = (p: CandN) => {
    const fsC = Math.min(fs, p.fm ?? fs);
    const wC = len * fsC * 0.6;
    const linhas = p.lw && sw0 > p.lw ? Math.ceil(sw0 / p.lw) : 1;
    const swC = p.lw ? Math.min(sw0, p.lw) : sw0;
    const meia = Math.max(wC, swC) / 2;
    const hC = fsC + (o.sub ? 100 + (linhas - 1) * 80 : 0);
    return {meia, hC, topo: 0.62 * fsC};
  };
  todas.forEach((p) => {
    const g = geo(p);
    p.cx = clamp(p.cx, 40 + g.meia, 1880 - g.meia);
    p.cy = clamp(p.cy, 40 + g.topo, 1040 - g.hC + g.topo); // nunca sai por cima nem por baixo
  });
  let melhor: CandN = todas[0];
  let menor = Infinity;
  todas.forEach((p, i) => {
    const {meia, hC, topo} = geo(p);
    const bx: Caixa = {left: p.cx - meia, top: p.cy - topo, width: 2 * meia, height: hC};
    const custo = cabecas.reduce((a, cb) => a + area(bx, cb) * 8, 0) + nomes.reduce((a, cb) => a + area(bx, cb) * 3, 0) + duras.reduce((a, z) => a + area(bx, z) * 2, 0) + i * 2000;
    if (custo < menor) {
      menor = custo;
      melhor = p;
    }
  });
  return {cx: melhor.cx, cy: melhor.cy, fsMax: Math.min(fsMax, melhor.fm ?? fsMax), largura: melhor.lw ?? 1500};
};

// caixa final de um balão (fixa durante o balão inteiro); também usada pelas varreduras de teste
export const caixaFalaCenaJ = (c: CenaJogos, idx: number, over: OverJogos[], o: OverJogos & {tipo: 'fala' | 'pensa'}): CaixaBalao => {
  const dur = Math.max(1, Math.round(Number(c.dur) || 1));
  const seed = idx * 1.37 + 0.5;
  const fr = Math.min(o.at + 20, dur - 1);
  const l = calcLayoutJ(c, over, fr, dur, seed);
  const tam = tamanhoFala(o.texto, o.tipo === 'pensa');
  const anc = l?.anc[o.ia] ?? null;
  // R5: o balão foge dos rostos (de todo mundo em cena, inclusive de quem fala)
  const rostos: Caixa[] = [];
  const zonasMais: Caixa[] = [];
  for (const fq of [o.at, fr, o.at + Math.floor(o.dur / 2), o.at + o.dur - 8]) {
    const lq = fq === fr ? l : calcLayoutJ(c, over, clamp(fq, 0, dur - 1), dur, seed);
    if (lq) rostos.push(...caixasRostoJ(c.visual?.tipo === 'final', lq).map((r) => r.cx));
    if (lq && fq !== fr && c.visual?.tipo === 'ponte') zonasMais.push(...(lq.zonas ?? [])); // R6: a plaquinha RACHADURA anda com o Inkling
  }
  return caixaBalao(anc, tam.w, tam.h, [...moles(c, idx, over, o), ...rostos], o.tipo === 'pensa' ? 110 : 66, [...durasDe(c, over, o, l, idx), ...zonasMais]);
};

// faixa das setas dos "fios" acima das cabeças (os nomes vão para o peito)
const faixaFios = (anc: Record<string, {x: number; y: number}>): Caixa => {
  const ys = Object.values(anc).map((p) => p.y);
  const y = ys.length ? Math.min(...ys) : 500;
  return {left: 0, top: y - 260, width: 1920, height: 200};
};

// meme sempre num canto livre: nunca sobre rosto, número grande, placa, balão, prêmio ou placar
const CANDIDATAS_MEME: Caixa[] = [
  // R5: as grandes primeiro; as pequenas nos cantos só quando as grandes cobririam algo
  {left: 1370, top: 390, width: 520, height: 390},
  {left: 30, top: 340, width: 520, height: 390},
  {left: 1370, top: 650, width: 520, height: 390},
  {left: 30, top: 560, width: 520, height: 390},
  {left: 700, top: 300, width: 520, height: 390},
  {left: 1400, top: 720, width: 490, height: 340},
  {left: 700, top: 690, width: 520, height: 370},
  {left: 1515, top: 330, width: 380, height: 290},
  {left: 10, top: 330, width: 380, height: 290},
  {left: 1515, top: 750, width: 380, height: 290},
  {left: 10, top: 750, width: 380, height: 290},
  {left: 760, top: 40, width: 400, height: 280},
];
const area = (a: Caixa, b: Caixa) => Math.max(0, Math.min(a.left + a.width, b.left + b.width) - Math.max(a.left, b.left)) * Math.max(0, Math.min(a.top + a.height, b.top + b.height) - Math.max(a.top, b.top));
export const caixaMemeJ = (c: CenaJogos, idx: number, over: OverJogos[], o: {at: number; dur: number}): Caixa => {
  const dur = Math.max(1, Math.round(Number(c.dur) || 1));
  const seed = idx * 1.37 + 0.5;
  const v = c.visual;
  const imp: {cx: Caixa; peso: number}[] = [];
  const add = (cx: Caixa, peso = 1) => imp.push({cx, peso});
  for (const fr of [o.at + 8, o.at + Math.floor(o.dur / 2)]) {
    const l = calcLayoutJ(c, over, Math.min(fr, dur - 1), dur, seed);
    for (const p of Object.values(l?.anc ?? {})) {
      add({left: p.x - 160, top: p.y - 170, width: 320, height: 360}, 10); // rosto nunca
      add({left: p.x - 150, top: p.y + 190, width: 300, height: 420}, 2); // e de preferência nem o corpo
    }
    for (const z of l?.zonas ?? []) add(z, 8); // R5: texto do cenário (técnica, pinos do final)
  }
  for (const q of over) {
    if (!cruza(q, o)) continue;
    if (q.tipo === 'contagem') add({left: 460, top: 240, width: 1000, height: 600}, 3);
    if (q.tipo === 'numero' && !(v?.tipo === 'gude' && !v.semPlacar && !q.sub && !q.grande && placarNumero(q.texto))) {
      const pn = posNumeroJ(c, idx, over, q);
      add({left: pn.cx - 560, top: pn.cy - 230, width: 1120, height: 480}, 10);
    }
    if (q.tipo === 'elimina') add(zonaPlacaJ(c), 8);
    if (q.tipo === 'quadros') add({left: 100, top: 240, width: 1720, height: 680}, 6);
    if (q.tipo === 'fala' || q.tipo === 'pensa') {
      const b = caixaFalaCenaJ(c, idx, over, q);
      add({left: b.left, top: b.top - 50, width: b.width, height: b.height + 50}, 2);
    }
    if (q.tipo === 'selo' || q.tipo === 'inscrito') add(seloCaixaJ(c, idx, over, q), 12);
    if (q.tipo === 'contador') add(contTopoJ(c, idx, over) ? ZONA_CONTADOR_TOPO : ZONA_CONTADOR, 10);
  }
  if (temHudJ(c)) ZONAS_HUD_J.forEach((z) => add(z, 2));
  if (v?.tipo === 'gude') {
    add({left: 600, top: 400, width: 720, height: 680}, 5); // R5: a mão (e o número revelado em cima dela), sempre
    if (!v.semPlacar) add(ZONA_DUELO, 10);
  }
  if (v?.tipo === 'batatinha' && v.musica) add(v.musicaSecreta ? {left: 1050, top: 320, width: 800, height: 250} : ZONA_MUSICA, 2);
  if (v?.tipo === 'batatinha' && v.ciclos) add({left: 1350, top: 430, width: 420, height: 260}, 3); // placa da rodada
  if (v?.tipo === 'placar') add({left: 0, top: 120, width: 1920, height: 960}, 1);
  if (v?.tipo === 'cofrinho') add({left: 560, top: 60, width: 800, height: 1000}, 3);
  if (v?.tipo === 'titulo') add({left: 200, top: 300, width: 1520, height: 420}, 2);
  let melhor = CANDIDATAS_MEME[0];
  let menor = Infinity;
  CANDIDATAS_MEME.forEach((cand, i) => {
    const custo = imp.reduce((acc, x) => acc + area(cand, x.cx) * x.peso, 0) + i * 500;
    if (custo < menor) {
      menor = custo;
      melhor = cand;
    }
  });
  return melhor;
};

// grupos de eliminação (quem cai junto ganha uma placa só)
const gruposElim = (over: OverJogos[]): {at: number; dur: number; ias: string[]; motivo: string | null}[] => {
  const els = over.filter((o): o is OverEliminaJ => o.tipo === 'elimina').sort((a, b) => a.at - b.at);
  const g: {at: number; dur: number; ias: string[]; motivo: string | null}[] = [];
  for (const e of els) {
    const ult = g[g.length - 1];
    if (ult && e.at - ult.at <= 40) {
      ult.ias.push(e.ia);
      ult.dur = Math.max(ult.dur, e.at + e.dur - ult.at);
      if (!ult.motivo && e.motivo) ult.motivo = e.motivo;
    } else g.push({at: e.at, dur: e.dur, ias: [e.ia], motivo: e.motivo ?? null});
  }
  return g;
};

type PropsCena = {c: CenaJogos; idx: number};

const CenaView: React.FC<PropsCena & {pre: number; pos: number; entra: TipoTransJ | null; sai: TipoTransJ | null}> = ({pre, pos, entra, sai, ...p}) => {
  const g = useCurrentFrame();
  const dur = Math.max(1, Math.round(Number(p.c.dur) || 1));
  const f = g - pre;
  let estilo: EstiloTransJ = {};
  if (entra && f < MEIA_TRANS_J) estilo = estiloEntraJ(entra, (f + MEIA_TRANS_J) / DUR_TRANS_J);
  else if (sai && pos > 0 && f >= dur - MEIA_TRANS_J) estilo = estiloSaiJ(sai, (f - (dur - MEIA_TRANS_J)) / DUR_TRANS_J);
  return <CenaConteudoJ {...p} f={f} desloc={pre} estilo={estilo} />;
};

// conteúdo da cena como função pura do quadro (semMeme: só para testes fora do Remotion)
export const CenaConteudoJ: React.FC<PropsCena & {f: number; semMeme?: boolean; desloc?: number; estilo?: EstiloTransJ; chk?: boolean}> = ({c, idx, f, semMeme, desloc = 0, estilo, chk = false}) => {
  const dur = Math.max(1, Math.round(Number(c.dur) || 1));
  const over = useMemo(() => normalizaJ(c.over, dur), [c.over, dur]);
  const v = c.visual;
  const seed = idx * 1.37 + 0.5;
  const pre = `j${idx}`;
  const lay = calcLayoutJ(c, over, f, dur, seed);
  const tremor = tremorCenaJ(over, f);
  const kick = lay ? 1 : TELAS.includes(v?.tipo ?? '') && v?.tipo !== 'titulo' ? 1 : zKick([], f);
  const temHud = temHudJ(c);
  const hud = hudAgora(c, over, f);
  const grupos = gruposElim(over);
  const caindo = over.some((o) => o.tipo === 'elimina' && f >= o.at + T_MOEDA - 6 && f < o.at + T_MOEDA + 26);
  const ctx: CtxCena = {valor: hud.valor, caindo, pre};

  // ---------- visual ----------
  let visual: React.ReactNode = null;
  if (v?.tipo === 'batatinha' && lay) visual = <BatatinhaView v={v} lay={lay} over={over} f={f} ctx={ctx} dur={dur} />;
  else if (v?.tipo === 'biscoito' && lay) visual = <BiscoitoView v={v} lay={lay} over={over} f={f} dur={dur} />;
  else if (v?.tipo === 'cabo' && lay) visual = <CaboView v={v} lay={lay} over={over} f={f} dur={dur} ctx={ctx} />;
  else if (v?.tipo === 'gude' && lay) visual = <GudeView v={v} lay={lay} over={over} f={f} dur={dur} ctx={ctx} />;
  else if (v?.tipo === 'ponte' && lay) visual = <PonteView v={v} lay={lay} over={over} f={f} dur={dur} ctx={ctx} />;
  else if (v?.tipo === 'final' && lay) visual = <FinalView v={v} lay={lay} over={over} f={f} dur={dur} />;
  else if (v?.tipo === 'close' && lay) visual = <CloseView v={v} lay={lay} f={f} ctx={ctx} />;
  else if (v?.tipo === 'titulo') visual = <TituloView v={v} f={f} dur={dur} seed={seed} pre={pre} />;
  else if (v?.tipo === 'placar') visual = <PlacarView v={v} f={f} dur={dur} seed={seed} over={over} />;
  else if (v?.tipo === 'elenco') visual = <ElencoView v={v} f={f} dur={dur} seed={seed} over={over} />;
  else if (v?.tipo === 'cofrinho') visual = <CofrinhoView v={v} f={f} dur={dur} seed={seed} over={over} />;
  else if (v?.tipo === 'tabela') visual = <TabelaView v={v} f={f} dur={dur} seed={seed} />;

  // ---------- peças fixas da tela (fora do zoom): placar do duelo, barra da música, fios ----------
  const fixas: React.ReactNode[] = [];
  if (v?.tipo === 'gude' && !v.semPlacar) {
    const pg = placarGude(v, over, f, dur);
    fixas.push(<PlacarDuelo key="duelo" a={pg.a} b={pg.b} bol={pg.bol} esconde={pg.esconde} palpite={pg.palpite} aposta={pg.aposta} f={f} pulso={pg.pulso} />);
  }
  if (v?.tipo === 'batatinha' && v.musica) fixas.push(<BarraMusica key="musica" passos={v.musica} secreta={!!v.musicaSecreta} f={f} />);
  if (v?.tipo === 'close' && v.fios?.length && lay) fixas.push(<Fios key="fios" fios={v.fios} anc={lay.anc} f={f} />);

  const camadas: React.ReactNode[] = [];
  const textos: Caixa[] = [];
  const falando = new Set<string>();
  over.forEach((o, i) => {
    if (!ativo(o, f)) return;
    const d = f - o.at;
    const k = `o${i}`;
    if (o.tipo === 'efeito') camadas.push(<EfeitoJ key={k} nome={o.nome} d={d} dur={o.dur} />);
    else if (o.tipo === 'fala' || o.tipo === 'pensa') {
      const caixa = caixaFalaCenaJ(c, idx, over, o);
      const anc = lay?.anc[o.ia] ?? calcLayoutJ(c, over, Math.min(o.at + 20, dur - 1), dur, seed)?.anc[o.ia] ?? null;
      textos.push({left: caixa.left, top: caixa.top - 50, width: caixa.width, height: caixa.height + 50});
      falando.add(o.ia);
      if (chk) camadas.push(<div key={`k${k}`} data-chk="balao" data-id={o.ia} style={{position: 'absolute', left: caixa.left, top: caixa.top, width: caixa.width, height: caixa.height}} />);
      camadas.push(
        o.tipo === 'fala' ? <BalaoFala key={k} ia={o.ia} texto={o.texto} d={d} dur={o.dur} caixa={caixa} anc={anc} /> : <BalaoPensa key={k} ia={o.ia} texto={o.texto} d={d} dur={o.dur} caixa={caixa} anc={anc} />,
      );
    }
  });

  const destaques: React.ReactNode[] = [];
  over.forEach((o, i) => {
    if (!ativo(o, f)) return;
    const d = f - o.at;
    if (o.tipo === 'segredo') destaques.push(<Segredo key={`d${i}`} texto={o.texto} d={d} dur={o.dur} />);
    else if (o.tipo === 'contagem') destaques.push(<Contagem key={`d${i}`} d={d} de={o.de ?? 3} />);
    else if (o.tipo === 'quadros') destaques.push(<Quadros key={`d${i}`} quadros={o.quadros} d={d} dur={o.dur} />);
    else if (o.tipo === 'numero' && v?.tipo === 'gude' && !v.semPlacar && !o.sub && !o.grande && placarNumero(o.texto)) {
      // placar novo do gude: pulsa no placar fixo (com brilho), sem número no meio cobrindo rosto e mão
    } else if (o.tipo === 'numero') {
      const pn = posNumeroJ(c, idx, over, o);
      destaques.push(<Numero key={`d${i}`} texto={o.texto} sub={o.sub} d={d} dur={o.dur} cx={pn.cx} cy={pn.cy} fsMax={pn.fsMax} largura={pn.largura} />);
    }
  });
  // eliminação: moedas saindo de quem caiu até o cofrinho do HUD + a placa do Inspetor
  over.forEach((o, i) => {
    if (o.tipo !== 'elimina') return;
    const d = f - o.at - 12;
    if (d < 0 || d > 46) return;
    const l0 = calcLayoutJ(c, over, Math.min(o.at + 4, dur - 1), dur, seed);
    destaques.push(<MoedasVoando key={`m${i}`} de={pontoDe(l0, o.ia)} d={d} />);
  });
  grupos.forEach((gq, i) => {
    const d = f - gq.at;
    if (d < 0 || d >= Math.max(gq.dur, DUR_PLACA)) return;
    destaques.push(<PlacaInspetor key={`p${i}`} ias={gq.ias} motivo={gq.motivo} d={d} dur={gq.dur} desloca={placaDesJ(c).desloca} desce={placaDesJ(c).desce} />);
  });

  const topo: React.ReactNode[] = [];
  if (chk && lay) caixasRostoJ(v?.tipo === 'final', lay).forEach((r) => topo.push(<div key={`r${r.id}`} data-chk="rosto" data-id={r.id} style={{position: 'absolute', left: r.cx.left, top: r.cx.top, width: r.cx.width, height: r.cx.height}} />));
  over.forEach((o, i) => {
    if (o.tipo === 'meme' && semMeme && ativo(o, f)) {
      // folhas de teste (fora do Remotion): só a moldura de onde o meme fica
      const cx = caixaMemeJ(c, idx, over, o);
      topo.push(<div key={`m${i}`} data-chk="meme" style={{position: 'absolute', left: cx.left + 20, top: cx.top + 20, width: cx.width - 40, height: cx.height - 40, border: '8px dashed #ff00ff', background: 'rgba(255,0,255,0.15)', color: '#fff', fontSize: 40, fontFamily: 'sans-serif', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>MEME {o.id}</div>);
    } else if (o.tipo === 'meme' && !semMeme) {
      topo.push(
        <Sequence key={`m${i}`} from={o.at + desloc} durationInFrames={o.dur} layout="none">
          {ativo(o, f) ? <Meme id={o.id} info={o.info} d={f - o.at} dur={o.dur} caixa={caixaMemeJ(c, idx, over, o)} /> : null}
        </Sequence>,
      );
    } else if (o.tipo === 'selo' && ativo(o, f)) topo.push(<Selo key={`s${i}`} texto={o.texto} cor={o.cor} d={f - o.at} dur={o.dur} caixa={seloCaixaJ(c, idx, over, o)} />);
    else if (o.tipo === 'inscrito' && ativo(o, f)) topo.push(<SeloInscrito key={`i${i}`} nome={o.nome} texto={o.texto} d={f - o.at} dur={o.dur} caixa={seloCaixaJ(c, idx, over, o)} />);
    else if (o.tipo === 'narra' && ativo(o, f)) topo.push(<Narra key={`n${i}`} d={f - o.at} dur={o.dur} />);
  });
  // contador: só o último que começou fica na tela (até o fim da cena)
  const cont = over.filter((o) => o.tipo === 'contador' && f >= o.at).sort((a, b) => b.at - a.at)[0];
  if (cont && cont.tipo === 'contador') {
    let valor = cont.valor;
    let passo: number | null = null;
    const v = c.visual;
    if (cont.de != null && typeof valor === 'number' && v?.tipo === 'ponte' && v.anda) {
      const linha = linhaAnda(v, f, dur) ?? -1; // -1 = fila, 0..9 = vidros
      valor = Math.max(cont.de, Math.min(valor, Math.floor(linha) + 1));
      passo = linha - Math.floor(linha);
    }
    topo.push(<Contador key="cont" texto={cont.texto} valor={valor} d={f - cont.at} dur={dur - cont.at} passo={passo} topo={contTopoJ(c, idx, over)} />);
  }

  const capAtivo = !!c.cap && v?.tipo !== 'titulo' && f < Math.min(84, dur);
  const zonasHud = temHud ? ZONAS_HUD_J : [];
  // R5: os nomes também fogem dos selos, dos números grandes e dos memes ativos
  const tampas: Caixa[] = [];
  over.forEach((o) => {
    if (!ativo(o, f)) return;
    if (o.tipo === 'selo' || o.tipo === 'inscrito') tampas.push(seloCaixaJ(c, idx, over, o));
    else if (o.tipo === 'meme') tampas.push(caixaMemeJ(c, idx, over, o));
    else if (o.tipo === 'numero' && !(v?.tipo === 'gude' && !v.semPlacar && !o.sub && !o.grande && placarNumero(o.texto))) {
      const pn = posNumeroJ(c, idx, over, o);
      const len = Math.max(o.texto.length * 0.6 * Math.min(pn.fsMax, 170), (o.sub ?? '').length * 37);
      tampas.push({left: pn.cx - len / 2, top: pn.cy - 140, width: len, height: o.sub ? 300 : 220});
    } else if (o.tipo === 'quadros') tampas.push({left: 100, top: 240, width: 1720, height: 680});
  });
  const rotEvitar = [...zonasHud, ...textos, ...tampas, ...(capAtivo ? [zonaCapJ(capTopJ(c, idx, over))] : []), ...(cont ? [contTopoJ(c, idx, over) ? ZONA_CONTADOR_TOPO : ZONA_CONTADOR] : []), ...(v?.tipo === 'gude' && !v.semPlacar ? [ZONA_DUELO] : []), ...(v?.tipo === 'batatinha' && v.musica ? [v.musicaSecreta ? {left: 1050, top: 320, width: 800, height: 250} : ZONA_MUSICA] : []), ...(v?.tipo === 'close' && v.fios?.length && lay ? [faixaFios(lay.anc)] : [])];
  const fa = over.find((o) => (o.tipo === 'fala' || o.tipo === 'pensa') && ativo(o, f));
  const destaqueHud = fa && (fa.tipo === 'fala' || fa.tipo === 'pensa') ? fa.ia : null;
  const jogoN = c.jogo ?? c.hud?.jogo ?? 0;

  return (
    <AbsoluteFill style={{overflow: 'hidden', ...estilo?.fora}}>
      <AbsoluteFill style={{background: '#2a1240', ...estilo?.dentro}}>
        <AbsoluteFill style={{transform: `translate(${tremor.x}px, ${tremor.y}px) scale(${kick})`}}>{visual}</AbsoluteFill>
        {fixas}
        {lay?.rotulos?.length ? <Rotulos lista={lay.rotulos.filter((r) => !falando.has(r.id))} evitar={rotEvitar} fs={v?.tipo === 'batatinha' ? 40 : 44} /> : null}
        {camadas}
        {destaques}
        {topo}
        {capAtivo && c.cap ? <FaixaCapitulo texto={c.cap} rotulo={jogoN > 0 ? (jogoN === 6 ? 'A FINAL' : `JOGO ${jogoN}`) : 'OS JOGOS DA INFÂNCIA'} d={f} dur={Math.min(84, dur)} top={capTopJ(c, idx, over)} /> : null}
      </AbsoluteFill>
      {temHud ? (
        <Hud
          frame={f} jogo={Math.max(1, hud.jogo)} nomeJogo={hud.nome} vivas={hud.vivas} valor={hud.valor} ids={IDS_JOGOS} eliminadas={hud.eliminadas} destaque={destaqueHud}
          pulsoValor={hud.pulsoValor} pulsoVivas={hud.pulsoVivas}
        />
      ) : null}
    </AbsoluteFill>
  );
};

export const escolheTransJ = (a: CenaJogos, b: CenaJogos, i: number): TipoTransJ => {
  const ta = a.visual?.tipo;
  const tb = b.visual?.tipo;
  const ent = b.entrada;
  if (ent === 'giz' || ent === 'giz_esq' || ent === 'zoom' || ent === 'bandeirinha' || ent === 'moeda') return ent;
  if (ta === 'cofrinho' || tb === 'cofrinho') return 'moeda';
  if (tb === 'titulo' || ta === 'titulo' || tb === 'placar' || tb === 'elenco' || ta === 'elenco') return 'zoom';
  const ja = a.jogo ?? a.hud?.jogo;
  const jb = b.jogo ?? b.hud?.jogo;
  if (ja !== undefined && jb !== undefined && ja !== jb) return 'bandeirinha';
  return (['giz', 'zoom', 'giz_esq'] as TipoTransJ[])[i % 3];
};

const TransView: React.FC<{tipo: TipoTransJ}> = ({tipo}) => {
  const f = useCurrentFrame();
  return <TransicaoJ tipo={tipo} d={f} />;
};

export const JogosVideo: React.FC<JogosProps> = ({tl}) => {
  const [h] = useState(() => delayRender('fontes jogos'));
  useEffect(() => {
    fontsReady.then(() => continueRender(h));
  }, [h]);
  const cenas = useMemo(() => (Array.isArray(tl?.cenas) ? tl.cenas.filter((c) => c && c.visual) : []), [tl]);
  if (!tl || !cenas.length) {
    return (
      <AbsoluteFill style={{background: '#2a1240', alignItems: 'center', justifyContent: 'center', color: '#fff6e0', fontFamily: 'Poppins, sans-serif', fontSize: 30, fontWeight: 800}}>
        Aguardando timeline_jogos.json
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
    <AbsoluteFill style={{background: '#2a1240'}}>
      {cenas.map((c, i) => {
        const pre = i > 0 ? Math.min(MEIA_TRANS_J, inicios[i]) : 0;
        const pos = i < cenas.length - 1 ? MEIA_TRANS_J : 0;
        const dur = Math.max(1, Math.round(Number(c.dur) || 1));
        return (
          <Sequence key={`${c.id || 'cena'}_${i}`} from={inicios[i] - pre} durationInFrames={dur + pre + pos}>
            <CenaView c={c} idx={i} pre={pre} pos={pos} entra={i > 0 ? escolheTransJ(cenas[i - 1], c, i) : null} sai={i < cenas.length - 1 ? escolheTransJ(c, cenas[i + 1], i + 1) : null} />
          </Sequence>
        );
      })}
      {cenas.map((c, i) =>
        i > 0 ? (
          <Sequence key={`tr_${i}`} from={Math.max(0, inicios[i] - MEIA_TRANS_J)} durationInFrames={DUR_TRANS_J}>
            <TransView tipo={escolheTransJ(cenas[i - 1], c, i)} />
          </Sequence>
        ) : null,
      )}
    </AbsoluteFill>
  );
};

// sanidade para testes: nenhuma área de balão cruza o HUD
export const balaoCruzaHud = (cx: CaixaBalao) => ZONAS_HUD_J.some((z) => sobrepoe(areaBalao(cx), z));
