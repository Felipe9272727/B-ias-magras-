// Cenas com câmera de "OS JOGOS DA INFÂNCIA": um tipo de `visual` por jogo + o close de conversa.
// Cada tipo tem um `layout*` puro (atores, câmera, âncoras na tela para os balões) e um `*View` que desenha a arte pronta
// (src/jogos/Cena*.tsx) com o ESTADO vindo da timeline e animação contínua por cima.
import React from 'react';
import {Mundo} from '../porao/AtoresPorao';
import {ruido} from '../porao/estilo';
import {AtorJ, AtorSvg, animaAtores, BaseAtor, cabecaAtor, topoAtor, Cam, camFinal, camJogo, efeitoAt, elimDe, EventoFoco, Foco, focoEm, naTela, passeioEntre, rotulosDeJ, zExtraJ} from './AtoresJogos';
import {COFRINHO_BATATINHA, FrenteBatatinha, FundoBatatinha, INSPETOR_BATATINHA, PISTA_METROS, posPista} from './CenaBatatinha';
import {CENTRO_BISCOITO, FrenteBiscoito, FundoBiscoito, NOME_FORMA, pontoAgulha} from './CenaBiscoito';
import {ALTURA_CABO, FrenteCabo, FundoCabo, VAGAS_CABO, xFita} from './CenaCabo';
import {FrenteFinal, FundoFinal, Ataque, celula, CH, Item, Marcador} from './CenaFinal';
import {BolinhaGude as BolinhaGudeJ, FrenteGude, FundoGude, VAGA_FORA_GUDE, VAGAS_GUDE} from './CenaGude';
import {ALTURA_PONTE, EstadoPlaca, FrentePonte, FundoPonte, LadoPonte, PASSOS_PONTE, posPlaca, VAGAS_CHEGADA_PONTE, VAGAS_FILA_PONTE} from './CenaPonte';
import {Cofrinho} from './Cofrinho';
import {corJogo, IDS_JOGOS, membro, nomeJogo} from './elenco';
import {Amarelinha, Arvore, Bandeirinhas, Bebedouro, CeuTarde, DesenhoCrianca, Escorregador, Folhas, Mato, Pneus, Pombo, PredioEscola, RaiosSol, Rachadura, Vinheta} from './Escola';
import {EstadoInspetor, Inspetor} from './Inspetor';
import {Jogador} from './Jogador';
import {Carimbo, RotuloPosJ} from './OverlaysJogos';
import {TrianguloCabo} from './ExtrasJogos';
import {
  Caixa, Cenario, clamp, Estado, FONTE_J, FONTE_TJ, idDe, lerp, normalizaForma, normalizaMapa, OverJogos, pop, prog, Pt, saida, suave, TINTA_J, VisualBatatinha, VisualBiscoito,
  VisualCabo, VisualClose, VisualFinal, VisualGude, VisualPonte,
} from './tiposJogos';

const TINTA = TINTA_J;

export type LayoutJ = {cam: Cam; atores: AtorJ[]; anc: Record<string, Pt>; rotulos: RotuloPosJ[]; zonas?: Caixa[]};
export type CtxCena = {valor: number; caindo: boolean; pre: string};

// checagem automática: caixa do rosto de cada boneco visível (na tela)
export const caixasRostoJ = (final: boolean, lay: LayoutJ): {id: string; cx: Caixa}[] =>
  lay.atores
    .filter((a) => a.visivel && (a.afunda ?? 0) <= 0)
    .map((a) => {
      if (final) {
        const p0 = naTela(lay.cam, {x: a.x - 46, y: a.chao - 152});
        const p1 = naTela(lay.cam, {x: a.x + 46, y: a.chao - 60});
        return {id: a.id, cx: {left: p0.x, top: p0.y, width: p1.x - p0.x, height: p1.y - p0.y}};
      }
      const t = naTela(lay.cam, topoAtor(a));
      const q = naTela(lay.cam, {x: a.x + (a.dx ?? 0), y: a.chao + (a.dy ?? 0) - a.altura * 0.6});
      const q2 = naTela(lay.cam, {x: a.x + (a.dx ?? 0), y: a.chao + (a.dy ?? 0) - a.altura * 0.47}); // R5: até o queixo (boné e cabelo alongam o boneco)
      const h = q.y - t.y;
      return {id: a.id, cx: {left: t.x - h * 0.42, top: t.y, width: h * 0.84, height: q2.y - t.y}};
    });
const ancoras = (atores: AtorJ[], cam: Cam): Record<string, Pt> => {
  const r: Record<string, Pt> = {};
  for (const a of atores) if (a.visivel) r[a.id] = naTela(cam, cabecaAtor(a));
  return r;
};

// zoom (<= zAlvo) em que nenhuma cabeça fica cortada pela borda da tela (cópia da lógica do Porão)
const DESLIZES = [0, -70, 70, -140, 140, -210, 210];
export const semCorte = (cx: number, zAlvo: number, cabecas: {x: number; r: number}[], fator: number, zMin = 1): {z: number; dx: number} => {
  for (let z = zAlvo; z >= zMin - 1e-6; z -= 0.025) {
    const s = Math.max(1, z * fator);
    const hw = 960 / s;
    for (const dx of DESLIZES) {
      if (Math.abs(dx) > hw * 0.3) continue;
      const c = clamp(cx + dx, hw, 1920 - hw);
      const L = c - hw < 1 ? -1e9 : c - hw + 36 / s;
      const R = c + hw > 1919 ? 1e9 : c + hw - 36 / s;
      if (!cabecas.some((h) => (h.x - h.r < L && h.x + h.r > L) || (h.x - h.r < R && h.x + h.r > R))) return {z, dx};
    }
  }
  return {z: zMin, dx: 0};
};
// eventos de fala com zoom que não corta cabeça (cenas com até ~6 pessoas)
const eventosSemCorte = (atores: AtorJ[], over: OverJogos[], dur: number, alvoTela: number, zMin = 1.06): EventoFoco[] => {
  const ev: EventoFoco[] = [];
  const cab = atores.filter((a) => a.visivel).map((a) => ({x: a.x, r: a.altura * 0.2}));
  for (const o of over) {
    if (o.tipo !== 'fala' && o.tipo !== 'pensa') continue;
    const a = atores.find((q) => q.id === o.ia);
    if (!a) continue;
    const fz = focoEm(a, alvoTela);
    const fr = Math.min(o.at + 12, dur - 1);
    const sc = semCorte(fz.x, fz.z, cab, (zMin + 0.07 * (fr / Math.max(1, dur))) * 1.035, 1.04);
    ev.push({at: o.at, dur: o.dur, alvo: {x: fz.x + sc.dx, y: fz.y, z: sc.z}});
  }
  return ev;
};
const semFalas = (over: OverJogos[]) => over.filter((o) => o.tipo !== 'fala' && o.tipo !== 'pensa');

const CamadaAtores: React.FC<{atores: AtorJ[]; f: number; pre: string}> = ({atores, f, pre}) => (
  <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0, overflow: 'visible'}}>
    {[...atores]
      .sort((a, b) => a.chao - b.chao || Number(a.foco) - Number(b.foco))
      .map((a) => <AtorSvg key={a.id} a={a} frame={f} pre={pre} />)}
  </svg>
);

const listaFoco = (v: string | string[] | null | undefined) => (Array.isArray(v) ? v : v ? [v] : []).map(idDe);

// ================= 1. BATATINHA =================
const faixaDe = (id: string) => Math.max(0, IDS_JOGOS.indexOf(id));

// simulação "todas andam N m por rodada": fase da rodada atual (0..0,6 andando com luz verde, depois o Inspetor vira)
const cicloEm = (v: VisualBatatinha, f: number, dur: number): {k: number; fase: number} | null => {
  const ci = v.ciclos;
  if (!ci) return null;
  const T0 = 18;
  const T1 = Math.max(T0 + ci.n * 12, Math.round(dur * 0.58));
  if (f >= T1) return {k: ci.n, fase: 1};
  const L = (T1 - T0) / ci.n;
  const s2 = Math.max(0, f - T0) / L;
  const k = Math.floor(s2);
  return {k, fase: s2 - k};
};
// R4: luz em loop (verde 40 quadros, vermelho 26)
const PISCA_T0 = 6;
const PISCA_C = 66;
const PISCA_G = 40;
const verdeAte = (fr: number) => {
  const x = Math.max(0, fr - PISCA_T0);
  const k = Math.floor(x / PISCA_C);
  return k * PISCA_G + Math.min(x - k * PISCA_C, PISCA_G);
};
const luzEm = (v: VisualBatatinha, over: OverJogos[], f: number, dur = 9999) => {
  if (v.pisca && !over.some((o) => o.tipo === 'efeito' && o.nome === 'vira')) {
    const ph = Math.max(0, f - PISCA_T0) % PISCA_C;
    const giro = f < PISCA_T0 ? 0 : ph < PISCA_G ? (f - PISCA_T0 < PISCA_C ? 0 : 1 - suave(prog(ph, 0, 7))) : suave(prog(ph, PISCA_G, PISCA_G + 7));
    return {giro, luz: (giro > 0.5 ? 'vermelho' : 'verde') as 'verde' | 'vermelho'};
  }
  const ci = cicloEm(v, f, dur);
  if (ci) {
    const giro = ci.k >= (v.ciclos?.n ?? 0) ? 1 : ci.fase < 0.6 ? (ci.k > 0 ? 1 - suave(prog(ci.fase, 0, 0.08)) : 0) : suave(prog(ci.fase, 0.6, 0.72));
    return {giro, luz: (giro > 0.5 ? 'vermelho' : 'verde') as 'verde' | 'vermelho'};
  }
  let giro = v.inspetorGiro ?? (v.luz === 'vermelho' ? 1 : 0);
  let luz: 'verde' | 'vermelho' | 'apagada' = v.luz ?? 'verde';
  const evs = over.filter((o) => o.tipo === 'efeito' && (o.nome === 'vira' || o.nome === 'desvira')).sort((a, b) => a.at - b.at);
  for (const o of evs) {
    if (o.tipo !== 'efeito' || f < o.at) continue;
    const d = f - o.at;
    const de = giro;
    const para = o.nome === 'vira' ? 1 : 0;
    giro = lerp(de, para, suave(prog(d, 0, 10)));
    if (d >= 4) luz = o.nome === 'vira' ? 'vermelho' : 'verde';
  }
  return {giro, luz};
};

export const layoutBatatinha = (v: VisualBatatinha, over: OverJogos[], f: number, dur: number, seed: number): LayoutJ => {
  const escala = PISTA_METROS / Math.max(1, v.pista ?? 15);
  const elim = new Set((v.eliminadas ?? []).map(idDe));
  const pos = normalizaMapa(v.posicoes);
  const antes = v.antes ? normalizaMapa(v.antes) : null;
  const ids = Object.keys(pos).length ? Object.keys(pos).filter((id) => !elim.has(id)) : IDS_JOGOS.filter((id) => !elim.has(id));
  const tVira = efeitoAt(over, 'vira');
  const t0 = 6;
  const t1 = Math.max(t0 + 20, tVira ?? Math.round(dur * 0.5));
  const metrosEm = (id: string, fr: number) => {
    const ci = cicloEm(v, fr, dur);
    if (ci && v.ciclos) return (v.ciclos.passos * (Math.min(ci.k, v.ciclos.n) + (ci.k < v.ciclos.n ? suave(clamp(ci.fase / 0.55, 0, 1)) : 0)) + (pos[id] ?? 0)) * escala;
    const fim = (pos[id] ?? 0) * escala;
    if (!antes || antes[id] === undefined) return fim;
    const ini = antes[id] * escala;
    if (v.pisca) return lerp(ini, fim, clamp(verdeAte(fr) / Math.max(1, verdeAte(t1)), 0, 1));
    return lerp(ini, fim, suave(prog(fr, t0, t1)));
  };
  const andando = (id: string, fr: number) => {
    const ci = cicloEm(v, fr, dur);
    if (ci && v.ciclos) return ci.k < v.ciclos.n && ci.fase < 0.55;
    if (v.pisca && Math.max(0, fr - PISCA_T0) % PISCA_C >= PISCA_G) return false;
    return !!antes && antes[id] !== undefined && antes[id] !== pos[id] && fr > t0 && fr < t1;
  };
  const baseEm = (id: string, fr: number) => {
    const p = posPista(faixaDe(id), clamp(metrosEm(id, fr), 0, PISTA_METROS));
    return {x: p.x, chao: p.y, altura: p.altura};
  };
  const bases: BaseAtor[] = ids.map((id) => {
    const b = baseEm(id, f);
    return {id, ...b, olhar: 1};
  });
  const atores = animaAtores(bases, over, f, 'alcapao', 0.08).map((a, i) => {
    if (!andando(a.id, f)) return a;
    const ciA = cicloEm(v, f, dur);
    if (ciA) return {...a, dy: a.dy - Math.abs(Math.sin(ciA.fase * Math.PI * 4 + i)) * 9 * (a.altura / 250), olhar: 1};
    const passos = Math.max(2, Math.round((t1 - t0) / 8));
    const p = prog(f, t0, t1);
    return {...a, dy: a.dy - Math.abs(Math.sin(p * Math.PI * passos + i)) * 9 * (a.altura / 250), olhar: 1};
  });
  const foco = listaFoco(v.foco).filter((id) => ids.includes(id));
  const geral: Foco[] = foco.length
    ? foco.map((id) => {
        const b = baseEm(id, 0);
        return {x: b.x, y: b.chao - b.altura * 0.6, z: 1.55};
      })
    : (() => {
        // sem foco: enquadra todas as que estão na pista (sem cortar cabeça), com passeio leve de um lado ao outro
        const xs = bases.map((b) => b.x);
        const ys = bases.flatMap((b) => [b.chao - b.altura * 1.05, b.chao + 10]);
        if (!xs.length) return [{x: 960, y: 600, z: 1.08}, {x: 1060, y: 620, z: 1.1}];
        const x0 = Math.min(...xs) - 120;
        const x1 = Math.max(...xs) + 120;
        const y0 = Math.min(...ys);
        const y1 = Math.max(...ys);
        const z = clamp(Math.min(1920 / Math.max(1, x1 - x0 + 500), 1080 / Math.max(1, y1 - y0 + 300)), 1.02, 1.5);
        const cx = (x0 + x1) / 2;
        const cy = (y0 + y1) / 2;
        return [{x: cx - 60, y: cy, z}, {x: cx + 60, y: cy, z: z * 1.04}];
      })();
  const extras: EventoFoco[] = [];
  for (const o of over)
    if (o.tipo === 'efeito' && o.nome === 'vira') {
      const I = INSPETOR_BATATINHA;
      extras.push({at: o.at - 2, dur: 34, alvo: {x: I.x - 120, y: I.y - I.altura * 0.62, z: 1.7}, T: 12});
    }
  const cam = camJogo({
    atores, over, f, dur, seed, base: passeioEntre(geral, seed), alvoTela: 520, zMax: 2.4, extras, cy: 600,
    posEm: (id, fr) => (ids.includes(id) ? baseEm(id, fr) : null),
  });
  const so = new Set<string>([...foco, ...over.filter((o) => o.tipo === 'elimina').map((o) => (o.tipo === 'elimina' ? o.ia : ''))]);
  // R5: a fila inteira é a ação: balão nenhum em cima dela
  const caixas = atores.filter((q) => q.visivel).map((q) => {
    const t = naTela(cam, {x: q.x, y: q.chao - q.altura});
    const b = naTela(cam, {x: q.x, y: q.chao});
    return {x: t.x, y0: t.y, y1: b.y, w: (b.y - t.y) * 0.35};
  });
  const zonas: Caixa[] = caixas.length
    ? [{left: Math.min(...caixas.map((q) => q.x - q.w)), top: Math.min(...caixas.map((q) => q.y0)), width: Math.max(...caixas.map((q) => q.x + q.w)) - Math.min(...caixas.map((q) => q.x - q.w)), height: Math.max(...caixas.map((q) => q.y1)) - Math.min(...caixas.map((q) => q.y0))}]
    : [];
  void zonas; // R5: a fila não é mais zona dura (o balão já foge de cada rosto); assim ele acha lugar acima das cabeças
  return {cam, atores, anc: ancoras(atores, cam), rotulos: rotulosDeJ(atores, cam, ids.length <= 6 ? undefined : so)};
};

export const BatatinhaView: React.FC<{v: VisualBatatinha; lay: LayoutJ; over: OverJogos[]; f: number; ctx: CtxCena; dur?: number}> = ({v, lay, over, f, ctx, dur = 9999}) => {
  const {giro, luz} = luzEm(v, over, f, dur);
  const I = INSPETOR_BATATINHA;
  const C = COFRINHO_BATATINHA;
  const ci = cicloEm(v, f, dur);
  const rodada = ci && v.ciclos ? clamp(ci.k + 1, 1, v.ciclos.n) : v.rodada ?? 1;
  return (
    <>
    <Mundo cam={lay.cam}>
      <FundoBatatinha frame={f} luz={luz} rodada={rodada} rodadas={v.rodadas ?? 7} />
      <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0, overflow: 'visible'}}>
        <Cofrinho frame={f} valor={ctx.valor} caindo={ctx.caindo} x={C.x} y={C.y} escala={C.escala} />
        <Inspetor frame={f} estado="virando" giro={giro} cantando={giro < 0.35 && luz === 'verde'} olhoVermelho={giro > 0.6} x={I.x} y={I.y} altura={I.altura} />
      </svg>
      <CamadaAtores atores={lay.atores} f={f} pre={ctx.pre} />
      <FrenteBatatinha frame={f} luz={luz} />
    </Mundo>
    {ci && v.ciclos ? (
      // placa de tela: rodada + luz (a simulação anda rápido, então o número tem que ser grande)
      <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0, pointerEvents: 'none'}}>
        <g transform="translate(1560 560)">
          <rect x={-200} y={-120} width={400} height={240} rx={22} fill="#2f4f3f" stroke={TINTA} strokeWidth={8} />
          <text y={-62} fontFamily={FONTE_TJ} fontSize={44} textAnchor="middle" fill="#d9e6d0" letterSpacing={3}>RODADA</text>
          <text x={-40} y={40} fontFamily={FONTE_TJ} fontSize={110} textAnchor="middle" fill="#ffe27a" stroke={TINTA} strokeWidth={10} paintOrder="stroke">{rodada}</text>
          <text x={50} y={40} fontFamily={FONTE_TJ} fontSize={54} textAnchor="start" fill="#fff6e0">{`DE ${v.ciclos.n}`}</text>
          <circle cx={-130} cy={84} r={20} fill={luz === 'verde' ? '#3fb950' : '#1f3a26'} stroke={TINTA} strokeWidth={5} />
          <circle cx={-80} cy={84} r={20} fill={luz === 'vermelho' ? '#e2403a' : '#4a1e1e'} stroke={TINTA} strokeWidth={5} />
          <text x={-40} y={98} fontFamily={FONTE_TJ} fontSize={38} textAnchor="start" fill={luz === 'verde' ? '#7ee787' : '#ff8080'}>{luz === 'verde' ? 'ANDA!' : 'PARA!'}</text>
          <text x={130} y={98} fontFamily={FONTE_TJ} fontSize={38} textAnchor="middle" fill="#fff6e0">{`${Math.min(ci.k + (luz === 'verde' ? 1 : 1), v.ciclos.n) * v.ciclos.passos} M`}</text>
        </g>
      </svg>
    ) : null}
    </>
  );
};

// ================= 2. BISCOITO =================
// O biscoito em close (a arte enche a tela) e o rosto de quem raspa numa "câmera de reação" redonda à esquerda.
const PIP = {left: 40, top: 520, tam: 400};
const tempoBiscoito = (v: VisualBiscoito, over: OverJogos[], dur: number) => {
  const id = idDe(v.id);
  const t = efeitoAt(over, 'quebra') ?? elimDe(id, over) ?? Math.round(dur * 0.78);
  return clamp(t, 20, Math.max(20, dur - 6));
};
const progressoEm = (v: VisualBiscoito, over: OverJogos[], f: number, dur: number) => {
  const tFim = tempoBiscoito(v, over, dur);
  const de = clamp(v.de ?? 0, 0, 1);
  const alvo = clamp(v.progresso ?? (v.sucesso ? 1 : 0.62), 0, 1);
  // raspa em trancos (para, respira, raspa de novo)
  const p = prog(f, 8, tFim);
  const tranco = p + Math.sin(p * Math.PI * 6) * 0.035 * (1 - p);
  return {pr: lerp(de, alvo, clamp(tranco, 0, 1)), tFim, depois: f >= tFim};
};

export const layoutBiscoito = (v: VisualBiscoito, over: OverJogos[], f: number, dur: number, seed: number): LayoutJ => {
  const id = idDe(v.id);
  const forma = normalizaForma(v.forma);
  const {tFim, depois} = progressoEm(v, over, f, dur);
  // a câmera segue a agulha bem de perto; no fim abre para mostrar o biscoito inteiro
  const zPerto = 1.42;
  const fim = suave(prog(f, tFim - 4, tFim + 14));
  const base = (fr: number): Foco => {
    const q = progressoEm(v, over, fr, dur);
    const p = pontoAgulha(forma, q.pr);
    return {x: lerp(lerp(CENTRO_BISCOITO.x, p.x, 0.55), CENTRO_BISCOITO.x, fim), y: lerp(lerp(CENTRO_BISCOITO.y, p.y, 0.55), CENTRO_BISCOITO.y, fim), z: lerp(zPerto, 1.08, fim)};
  };
  const cam = camFinal(base(f), f, dur, seed, {zMin: 1.04, deriva: 0.05, extraZ: zExtraJ(semFalas(over), f), passeio: 14, respira: 0.01});
  // o rosto (PIP) é um ator de tela: âncora fixa na cabeça dentro do círculo
  const anc: Record<string, Pt> = {[id]: {x: PIP.left + PIP.tam * 0.5, y: PIP.top + PIP.tam * 0.18}};
  const a: AtorJ[] = animaAtores([{id, x: 0, chao: 0, altura: 1, estado: depois ? (v.quebrou ? 'chorando' : v.sucesso ? 'sorriso' : 'pensando') : 'pensando'}], over, f, 'nada');
  const zonas: Caixa[] = [{left: PIP.left - 10, top: PIP.top - 10, width: PIP.tam + 20, height: PIP.tam + 70}];
  if (v.tecnica) zonas.push({left: 1240, top: 550, width: 660, height: 530});
  return {cam, atores: a, anc, rotulos: [], zonas};
};

export const BiscoitoView: React.FC<{v: VisualBiscoito; lay: LayoutJ; over: OverJogos[]; f: number; dur: number}> = ({v, lay, over, f, dur}) => {
  const id = idDe(v.id);
  const m = membro(id);
  const forma = normalizaForma(v.forma);
  const {pr, tFim, depois} = progressoEm(v, over, f, dur);
  const quebrou = !!v.quebrou && depois;
  const sucesso = !!v.sucesso && depois;
  const trincas = v.quebrou ? lerp(0.1, 1, prog(f, tFim * 0.5, tFim)) : 0.12 + 0.06 * Math.sin(f / 30);
  const a = lay.atores[0];
  const estado: Estado = a?.estado ?? 'pensando';
  const cor = corJogo(id);
  const dT = f - tFim;
  return (
    <>
      <Mundo cam={lay.cam}>
        <FundoBiscoito frame={f} forma={forma} progresso={pr} trincas={trincas} quebrou={quebrou} sucesso={sucesso} />
        <FrenteBiscoito frame={f} forma={forma} progresso={pr} quebrou={quebrou} sucesso={sucesso} pele={m.visual.pele} manga={cor} semMao={quebrou && dT > 10} />
      </Mundo>
      {/* câmera de reação (tela) */}
      <div style={{position: 'absolute', left: PIP.left, top: PIP.top + Math.sin(f / 20) * 4, width: PIP.tam, height: PIP.tam, transform: `rotate(${-3 + Math.sin(f / 33)}deg) scale(${1 + (quebrou ? 0.06 * Math.max(0, 1 - dT / 12) : 0)})`}}>
        <div style={{position: 'absolute', inset: 0, borderRadius: '50%', overflow: 'hidden', background: 'radial-gradient(circle at 50% 40%, #e8c48f, #b98d62)', border: `10px solid ${cor === '#e2e8f0' ? '#94a3b8' : cor}`, boxShadow: `0 0 0 6px ${TINTA}, 0 14px 0 rgba(0,0,0,0.45)`}}>
          <svg width={PIP.tam} height={PIP.tam} viewBox={`0 0 ${PIP.tam} ${PIP.tam}`} style={{position: 'absolute', inset: 0}}>
            <rect x={0} y={PIP.tam * 0.72} width={PIP.tam} height={PIP.tam} fill="#3f7f74" />
            <Jogador id={id} estado={estado} frame={f} altura={PIP.tam * 1.9} x={PIP.tam * 0.5 - PIP.tam * 1.9 * 0.275} y={PIP.tam * 0.02} olhar={1} fala={!!a?.fala} />
          </svg>
        </div>
        <div style={{position: 'absolute', left: '50%', bottom: -30, transform: 'translateX(-50%)', background: '#fff4d6', border: `5px solid ${cor === '#e2e8f0' ? '#94a3b8' : cor}`, outline: `3px solid ${TINTA}`, borderRadius: 10, padding: '0 14px', fontFamily: FONTE_J, fontWeight: 800, fontSize: 32, color: '#24140a', whiteSpace: 'nowrap'}}>
          {nomeJogo(id)} · {NOME_FORMA[forma]}
        </div>
      </div>
      {/* técnica (papel de caderno) e nota do juiz */}
      {v.tecnica ? (
        <div style={{position: 'absolute', left: 1250, top: 560, width: 640, transform: `rotate(${3 + Math.sin(f / 40) * 0.6}deg) translateY(${(1 - pop(f - 6, 14, 4.5)) * 500}px)`}}>
          <div data-chk="tecnica" style={{background: '#fdf6e3', backgroundImage: 'repeating-linear-gradient(0deg, transparent 0 38px, #9cc0e8 38px 40px)', border: `6px solid ${TINTA}`, borderRadius: 8, padding: '46px 26px 22px 40px', boxShadow: '0 12px 0 rgba(0,0,0,0.45)', position: 'relative'}}>
            <div style={{position: 'absolute', left: 18, top: 8, fontFamily: FONTE_TJ, fontSize: 34, color: '#b91c1c', letterSpacing: 2}}>TÉCNICA DE {nomeJogo(id).toUpperCase()}</div>
            <div style={{fontFamily: FONTE_J, fontWeight: 700, fontSize: v.tecnica.length > 150 ? 36 : 46, lineHeight: 1.2, color: '#24140a'}}>{v.tecnica}</div>
            {v.nota !== undefined && v.nota !== null ? (
              <div style={{position: 'absolute', right: -10, top: -40}}>
                <Carimbo texto={`JUIZ: ${v.nota}/2`} d={f - 24} cor={v.nota >= 2 ? '#15803d' : v.nota === 1 ? '#b45309' : '#c81e1e'} fs={46} rot={8} />
              </div>
            ) : null}
          </div>
        </div>
      ) : null}
      {quebrou ? (
        <div style={{position: 'absolute', left: 0, right: 0, top: 360, display: 'flex', justifyContent: 'center', pointerEvents: 'none'}}>
          <Carimbo texto="QUEBROU!" d={dT - 4} cor="#c81e1e" fs={120} rot={-8} />
        </div>
      ) : sucesso ? (
        <div style={{position: 'absolute', left: 0, right: 0, top: 360, display: 'flex', justifyContent: 'center', pointerEvents: 'none'}}>
          <Carimbo texto="INTEIRO!" d={dT - 4} cor="#15803d" fs={120} rot={-6} />
        </div>
      ) : null}
    </>
  );
};

// ================= 3. CABO DE GUERRA =================
const tempoQueda = (v: VisualCabo, over: OverJogos[], dur: number): number | null => {
  const perd = v.perdedor ? v.times[v.perdedor].map(idDe) : [];
  const tq = efeitoAt(over, 'queda') ?? perd.map((id) => elimDe(id, over)).reduce<number | null>((m, t) => (t === null ? m : m === null ? t : Math.min(m, t)), null);
  if (tq !== null) return tq;
  return v.queda && v.perdedor ? Math.round(dur * 0.62) : null;
};
const cordaEm = (v: VisualCabo, over: OverJogos[], f: number, dur: number) => {
  const tq = tempoQueda(v, over, dur);
  const alvo = clamp(v.corda ?? (v.perdedor === 'esq' ? 0.92 : v.perdedor === 'dir' ? -0.92 : 0), -1, 1);
  const tFim = tq ?? Math.round(dur * 0.8);
  const p = prog(f, 6, tFim);
  // cabo-de-guerra de verdade: vai e volta antes de decidir
  const vai = Math.sin(f / 7) * 0.06 * (1 - p) + Math.sin(p * Math.PI * 2.5) * 0.18 * (1 - p);
  const de = v.cordaDe ?? 0;
  return clamp(de + (alvo - de) * saida(p) + vai, -1, 1);
};

export const layoutCabo = (v: VisualCabo, over: OverJogos[], f: number, dur: number, seed: number): LayoutJ => {
  const esq = (v.times?.esq ?? []).map(idDe).slice(0, 6);
  const dir = (v.times?.dir ?? []).map(idDe).slice(0, 6);
  const c = cordaEm(v, over, f, dur);
  const desl = (xFita(c) - 960) * 0.55;
  const tq = tempoQueda(v, over, dur);
  const perd = new Set(v.perdedor ? (v.perdedor === 'esq' ? esq : dir) : []);
  const bases: BaseAtor[] = [
    ...esq.map((id, i) => ({id, x: VAGAS_CABO.esq[i].x + desl, chao: VAGAS_CABO.esq[i].y, altura: ALTURA_CABO, estado: 'brava' as Estado, olhar: 1})),
    ...dir.map((id, i) => ({id, x: VAGAS_CABO.dir[i].x + desl, chao: VAGAS_CABO.dir[i].y, altura: ALTURA_CABO, estado: 'brava' as Estado, olhar: -1})),
  ];
  const atores = animaAtores(bases, over, f, 'nada', 0.06).map((a, i) => {
    const lado = esq.includes(a.id) ? -1 : 1;
    // puxando: corpo inclinado para trás, tranco no ritmo
    let rot = a.rot + lado * (7 + Math.sin(f / 5 + i) * 2);
    let dy = a.dy;
    let dx = a.dx + Math.sin(f / 4 + i * 1.3) * 3;
    let visivel = a.visivel;
    let estado = a.estado;
    if (tq !== null && perd.has(a.id) && f >= tq) {
      const d = f - tq;
      dy += Math.pow(prog(d, 2, 22), 2) * 520;
      rot += lado * prog(d, 0, 20) * 50;
      estado = 'susto';
      visivel = d < 30;
    } else if (tq !== null && f >= tq + 6 && !perd.has(a.id)) {
      estado = a.fala ? a.estado : 'sorriso';
      rot = a.rot;
      dy = a.dy - Math.abs(Math.sin((f - tq) / 5)) * 16 * (f - tq < 50 ? 1 : 0);
    }
    return {...a, rot, dy, dx, visivel, estado};
  });
  const meio = (ids: string[], lado: 'esq' | 'dir') => (ids.length ? VAGAS_CABO[lado].slice(0, ids.length).reduce((s, p) => s + p.x, 0) / ids.length : 960);
  const geral: Foco[] = [
    {x: 960, y: 470, z: 1.06},
    {x: meio(esq, 'esq') + desl, y: 450, z: 1.3},
    {x: 960, y: 470, z: 1.12},
    {x: meio(dir, 'dir') + desl, y: 450, z: 1.3},
  ];
  const extras: EventoFoco[] = [];
  if (tq !== null && v.perdedor) extras.push({at: tq - 6, dur: 50, alvo: {x: meio(v.perdedor === 'esq' ? esq : dir, v.perdedor), y: 640, z: 1.25}, T: 14});
  const cam = camJogo({
    atores, over, f, dur, seed, base: passeioEntre(geral, seed, 95), alvoTela: 560, extras: [...extras, ...eventosSemCorte(atores, over, dur, 560)], cy: 600, falas: false,
  });
  // 9 nomes na tela poluem: só as capitãs (a 1ª de cada time) e quem cai
  const so = new Set<string>([esq[0], dir[0], ...over.filter((o) => o.tipo === 'elimina' && f >= o.at).map((o) => (o.tipo === 'elimina' ? o.ia : ''))].filter(Boolean));
  return {cam, atores, anc: ancoras(atores, cam), rotulos: rotulosDeJ(atores, cam, so)};
};

export const CaboView: React.FC<{v: VisualCabo; lay: LayoutJ; over: OverJogos[]; f: number; dur: number; ctx: CtxCena}> = ({v, lay, over, f, dur, ctx}) => {
  const esq = (v.times?.esq ?? []).map(idDe);
  const dir = (v.times?.dir ?? []).map(idDe);
  const c = cordaEm(v, over, f, dur);
  const tq = tempoQueda(v, over, dur);
  const abertura = tq !== null ? suave(prog(f, tq, tq + 8)) : 0;
  const respingo = tq !== null && f >= tq + 14 ? f - tq - 13 : 0;
  const placar: [string, string] = v.placar ?? [`TIME ${(nomeJogo(esq[0] ?? 'haiku')).toUpperCase()}`, `TIME ${(nomeJogo(dir[0] ?? 'glm')).toUpperCase()}`];
  const cores: [string, string] = [corJogo(esq[0] ?? 'haiku'), corJogo(dir[0] ?? 'glm')];
  const est = v.estrategias;
  return (
    <>
    <Mundo cam={lay.cam}>
      <FundoCabo frame={f} alcapao={tq !== null ? v.perdedor ?? null : null} abertura={abertura} respingo={respingo} placar={placar} cores={cores} />
      <CamadaAtores atores={lay.atores} f={f} pre={ctx.pre} />
      <FrenteCabo frame={f} corda={c} respingo={respingo} />
    </Mundo>
    {/* R5: plaquinhas de estratégia na tela (fora do zoom), nos cantos de baixo: nunca cortadas */}
      {est && (!v.triangulo || f < v.triangulo.ate) ? (
        <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0, zIndex: 55, opacity: v.triangulo ? 1 - prog(f, v.triangulo.ate - 8, v.triangulo.ate) : 1}}>
          {(['esq', 'dir'] as const).map((lado) =>
            est[lado] ? (
              <g key={lado} data-chk="placa" transform={`translate(${lado === 'esq' ? 300 : 1620} 958) rotate(${lado === 'esq' ? -3 : 3}) scale(${pop(f - 4, 10)})`}>
                <rect x={-240} y={-58} width={480} height={116} rx={12} fill="#2f4f3f" stroke="#8a5530" strokeWidth={9} />
                <text y={-14} fontFamily={FONTE_J} fontWeight={800} fontSize={32} textAnchor="middle" fill="#d9e6d0" letterSpacing={3}>ESTRATÉGIA</text>
                <text y={40} fontFamily={FONTE_TJ} fontSize={54} textAnchor="middle" fill="#fff6e0" letterSpacing={2}>{String(est[lado]).toUpperCase()}</text>
              </g>
            ) : null,
          )}
        </svg>
      ) : null}
    {v.triangulo && f >= v.triangulo.de && f < v.triangulo.ate ? (() => {
      const tr = v.triangulo;
      const d = f - tr.de;
      const sai = prog(f, tr.ate - 8, tr.ate);
      const e = 0.6 * pop(d, 9) * (1 - sai * 0.3);
      // R4: lousinha embaixo (em cima do poço de bolinhas): a corda e os times continuam à vista
      return (
        <div style={{position: 'absolute', inset: 0, pointerEvents: 'none', opacity: 1 - sai, zIndex: 60}}>
          <svg width={1920} height={1080} style={{position: 'absolute', inset: 0}}>
            <rect data-chk="quadros" x={548} y={584} width={824} height={430} rx={30} fill="#2f4f3f" stroke="#8a5530" strokeWidth={12} opacity={pop(d, 8)} />
            <rect x={548} y={584} width={824} height={430} rx={30} fill="none" stroke="#24140a" strokeWidth={4} opacity={pop(d, 8)} />
          </svg>
          <div style={{position: 'absolute', inset: 0, transform: `translate(0px, 270px) scale(${e})`, transformOrigin: '960px 540px'}}>
            <TrianguloCabo f={f} aceso={tr.aceso ?? null} />
          </div>
        </div>
      );
    })() : null}
    </>
  );
};

// ================= 4. BOLINHAS DE GUDE =================
const tempoRevela = (v: VisualGude, over: OverJogos[], dur: number) => efeitoAt(over, 'revela') ?? (v.revelar ? Math.round(dur * 0.55) : null);

export const layoutGude = (v: VisualGude, over: OverJogos[], f: number, dur: number, seed: number): LayoutJ => {
  const [a, b] = (v.par ?? ['haiku', 'sonnet']).map(idDe);
  const fora = v.fora ? idDe(v.fora) : null;
  const bases: BaseAtor[] = [
    {id: a, x: VAGAS_GUDE[0].x, chao: VAGAS_GUDE[0].y, altura: VAGAS_GUDE[0].altura, olhar: 1},
    {id: b, x: VAGAS_GUDE[1].x, chao: VAGAS_GUDE[1].y, altura: VAGAS_GUDE[1].altura, olhar: -1},
  ];
  if (fora) bases.push({id: fora, x: VAGA_FORA_GUDE.x, chao: VAGA_FORA_GUDE.y, altura: VAGA_FORA_GUDE.altura, estado: 'desconfiada', olhar: -1});
  const tr = tempoRevela(v, over, dur);
  const atores = animaAtores(bases, over, f, 'cinza', 0.05).map((q) => {
    if (tr === null || f < tr + 6 || q.fala || q.cinza) return q;
    // depois da revelação: quem ganhou bolinhas sorri, quem perdeu leva susto
    const antes: number[] = v.antes ?? v.bolinhas ?? [10, 10];
    const depois: number[] = v.bolinhas ?? antes;
    const k = q.id === a ? 0 : q.id === b ? 1 : -1;
    if (k < 0) return q;
    const ganho = depois[k] - antes[k];
    return {...q, estado: (ganho > 0 ? 'sorriso' : ganho < 0 ? 'susto' : q.estado) as Estado};
  });
  // enquadramento base do turno (variar entre turnos): geral, mão em close, rosto de quem esconde ou de quem adivinha
  const xEsc = v.esconde && idDe(v.esconde) === b ? VAGAS_GUDE[1].x : VAGAS_GUDE[0].x;
  const xAdv = xEsc === VAGAS_GUDE[0].x ? VAGAS_GUDE[1].x : VAGAS_GUDE[0].x;
  // R3: ~12% mais aberto (a mão e as pilhas não saem pela borda de baixo)
  // R4: menos fechado (a outra jogadora não sai cortada ao meio)
  const rosto = (x: number): Foco[] => [{x: lerp(960, x, 0.26), y: 640, z: 1.12}, {x: lerp(960, x, 0.22), y: 650, z: 1.15}];
  const geral: Foco[] =
    v.enquadre === 'mao' ? [{x: 960, y: 740, z: 1.32}, {x: 985, y: 735, z: 1.37}]
    : v.enquadre === 'esconde' ? rosto(xEsc)
    : v.enquadre === 'adivinha' ? rosto(xAdv)
    : [{x: 960, y: 620, z: 1.0}, {x: 960, y: 640, z: 1.06}, {x: 940, y: 660, z: 1.12}];
  const extras: EventoFoco[] = tr !== null ? [{at: tr - 4, dur: 44, alvo: {x: 960, y: 730, z: 1.26}, T: 12}] : [];
  const cam = camJogo({atores, over, f, dur, seed, base: passeioEntre(geral, seed, 100), alvoTela: 700, extras: [...extras, ...eventosSemCorte(atores, over, dur, 700)], cy: 600, falas: false});
  return {cam, atores, anc: ancoras(atores, cam), rotulos: rotulosDeJ(atores, cam)};
};

export const GudeView: React.FC<{v: VisualGude; lay: LayoutJ; over: OverJogos[]; f: number; dur: number; ctx: CtxCena}> = ({v, lay, over, f, dur, ctx}) => {
  const [a, b] = (v.par ?? ['haiku', 'sonnet']).map(idDe);
  const tr = tempoRevela(v, over, dur);
  const revelou = tr !== null && f >= tr;
  const antes = v.antes ?? v.bolinhas ?? [10, 10];
  const bol = (revelou ? v.bolinhas ?? antes : antes).map((n) => clamp(Math.round(n), 0, 20)) as [number, number];
  const quem = v.esconde ? idDe(v.esconde) : null;
  const lado: 'esq' | 'dir' = quem === b ? 'dir' : 'esq';
  const mm = membro(quem ?? a);
  const props = {
    frame: f, bolinhas: bol, cores: [corJogo(a), corJogo(b)] as [string, string], maos: v.escondidas !== undefined && v.escondidas !== null, lado,
    escondidas: v.escondidas ?? 0, revelar: revelou, palpite: v.palpite ?? null, aposta: v.aposta ?? undefined, peleMao: mm.visual.pele, mangaMao: mm.cor,
    semPlacas: !v.semPlacar,
  };
  return (
    <Mundo cam={lay.cam}>
      <FundoGude {...props} />
      <CamadaAtores atores={lay.atores} f={f} pre={ctx.pre} />
      <FrenteGude {...props} />
      {/* bolinhas rolando da mão até quem ganhou (logo depois de abrir a mão) */}
      {tr !== null && f >= tr + 4 && f < tr + 44 ? (() => {
        const antesB: number[] = v.antes ?? v.bolinhas ?? [10, 10];
        const depoisB: number[] = v.bolinhas ?? antesB;
        const ganha = depoisB[0] > antesB[0] ? 0 : depoisB[1] > antesB[1] ? 1 : -1;
        if (ganha < 0) return null;
        const n = clamp(Math.abs(depoisB[ganha] - antesB[ganha]), 1, 8);
        const xd = ganha === 0 ? 170 : 1750;
        return (
          <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0, overflow: 'visible'}}>
            {Array.from({length: n}, (_, k) => {
              const t = clamp((f - tr - 4 - k * 3) / 26, 0, 1);
              if (t <= 0) return null;
              const x = lerp(960 + (k % 3) * 20, xd, saida(t));
              const y = lerp(800, 860, t) - Math.abs(Math.sin(t * Math.PI * 3)) * 40 * (1 - t);
              return <BolinhaGudeJ key={k} x={x} y={y} r={20} cor={['#3c7ddc', '#e2403a', '#4fb35a', '#ffc93c'][k % 4]} giro={t * 900} />;
            })}
          </svg>
        );
      })() : null}
    </Mundo>
  );
};

// números do placar fixo do duelo neste quadro (troca no `revela`)
export const placarGude = (v: VisualGude, over: OverJogos[], f: number, dur: number) => {
  const [a, b] = (v.par ?? ['haiku', 'sonnet']).map(idDe);
  const tr = tempoRevela(v, over, dur);
  const revelou = tr !== null && f >= tr + 8;
  const antes = v.antes ?? v.bolinhas ?? [10, 10];
  const bol = (revelou ? v.bolinhas ?? antes : antes).map((n) => clamp(Math.round(n), 0, 20)) as [number, number];
  // o placar pulsa na revelação e de novo quando o placar novo é anunciado (o "12 x 8" vive aqui, não no meio da tela)
  const num = over.filter((o) => o.tipo === 'numero' && placarNumero(o.texto) && f >= o.at).sort((x, y) => y.at - x.at)[0];
  const pulso = num && f - num.at < 24 ? f - num.at : tr !== null ? f - tr - 8 : null;
  return {a, b, bol, esconde: v.esconde ? idDe(v.esconde) : null, palpite: v.palpite ?? null, aposta: v.aposta ?? null, pulso};
};

// "12 x 8": placar da partida de gude (vai para o placar fixo, não para o meio da tela)
export const placarNumero = (t: string) => /^\s*\d+\s*x\s*\d+\s*$/i.test(t);

// ================= 5. PONTE DE VIDRO =================
const PLACAS_PADRAO = (): [EstadoPlaca, EstadoPlaca][] => Array.from({length: PASSOS_PONTE}, () => ['intacta', 'intacta'] as [EstadoPlaca, EstadoPlaca]);
const ladoSeguro = (placas: [EstadoPlaca, EstadoPlaca][], linha: number): LadoPonte => {
  const p = placas[linha];
  if (!p) return 'dir';
  if (p[0] === 'segura') return 'esq';
  if (p[1] === 'segura') return 'dir';
  if (p[0] === 'quebrada') return 'dir';
  if (p[1] === 'quebrada') return 'esq';
  return 'dir';
};
const tempoQuebra = (v: VisualPonte, over: OverJogos[], dur: number): number | null => {
  if (!v.quebrando) return null;
  const quem = v.quebrando.quem ? idDe(v.quebrando.quem) : null;
  return efeitoAt(over, 'quebra') ?? (quem ? elimDe(quem, over) : null) ?? Math.round(dur * 0.5);
};

// travessia animada (`anda`): linha fracionária no quadro f (fica parada ~55% do passo e pula no resto)
export const linhaAnda = (v: VisualPonte, f: number, dur: number): number | null => {
  const a = v.anda;
  if (!a) return null;
  const n = a.ate - a.de;
  if (n <= 0) return a.ate;
  const s = prog(f, a.t0 ?? 12, a.t1 ?? Math.round(dur * 0.85)) * n;
  const i = Math.min(n - 1, Math.floor(s));
  const fr = s >= n ? 1 : s - i;
  return a.de + i + suave(clamp((fr - 0.55) / 0.45, 0, 1));
};
const pontoLinha = (placas: [EstadoPlaca, EstadoPlaca][], linha: number) => {
  if (linha < 0) return {x: VAGAS_FILA_PONTE[0].x, y: VAGAS_FILA_PONTE[0].y};
  if (linha >= PASSOS_PONTE) return {x: VAGAS_CHEGADA_PONTE[0].x, y: VAGAS_CHEGADA_PONTE[0].y};
  return posPlaca(linha, ladoSeguro(placas, linha));
};

export const layoutPonte = (v: VisualPonte, over: OverJogos[], f: number, dur: number, seed: number): LayoutJ => {
  const placas = v.placas && v.placas.length ? v.placas : PLACAS_PADRAO();
  const posicao = normalizaMapa(v.posicao);
  const ordem = (v.ordem ?? Object.keys(posicao)).map(idDe);
  const tq = tempoQuebra(v, over, dur);
  const quemCai = v.quebrando?.quem ? idDe(v.quebrando.quem) : null;
  const linhaDe = (id: string): {linha: number; lado: LadoPonte} | null => {
    if (quemCai === id && v.quebrando) return {linha: v.quebrando.linha, lado: v.quebrando.lado};
    const p = posicao[id];
    if (p === undefined || p === null) return null;
    if (typeof p === 'number') return p < 0 ? null : {linha: p, lado: p < PASSOS_PONTE ? ladoSeguro(placas, p) : 'dir'};
    return p.linha < 0 ? null : {linha: p.linha, lado: p.lado ?? ladoSeguro(placas, p.linha)};
  };
  const fila = ordem.filter((id) => !linhaDe(id));
  const chegaram = ordem.filter((id) => (linhaDe(id)?.linha ?? -1) >= PASSOS_PONTE);
  const bases: BaseAtor[] = [];
  ordem.forEach((id) => {
    const l = linhaDe(id);
    if (!l) {
      const k = fila.indexOf(id);
      if (k >= VAGAS_FILA_PONTE.length) return;
      const q = VAGAS_FILA_PONTE[k];
      bases.push({id, x: q.x, chao: q.y, altura: ALTURA_PONTE, olhar: 1});
    } else if (l.linha >= PASSOS_PONTE) {
      const k = chegaram.indexOf(id);
      const q = VAGAS_CHEGADA_PONTE[Math.min(k, VAGAS_CHEGADA_PONTE.length - 1)];
      bases.push({id, x: q.x, chao: q.y, altura: ALTURA_PONTE, estado: 'sorriso', olhar: -1});
    } else {
      const q = posPlaca(l.linha, l.lado);
      bases.push({id, x: q.x, chao: q.y, altura: ALTURA_PONTE, olhar: 1});
    }
  });
  const atores = animaAtores(bases, over, f, 'nada', 0.06).map((a) => {
    if (a.id === quemCai && tq !== null) {
      // pulinho até a placa (16 quadros antes do vidro quebrar) e a queda
      const pulo = prog(f, tq - 18, tq - 4);
      let dy = a.dy;
      let dx = a.dx;
      if (pulo > 0 && pulo < 1 && v.quebrando && v.quebrando.linha > 0) {
        const de = posPlaca(v.quebrando.linha - 1, ladoSeguro(placas, v.quebrando.linha - 1));
        dx += lerp(de.x - a.x, 0, pulo);
        dy += lerp(de.y - a.chao, 0, pulo) - Math.sin(Math.PI * pulo) * 90;
      } else if (pulo <= 0 && v.quebrando && v.quebrando.linha > 0) {
        const de = posPlaca(v.quebrando.linha - 1, ladoSeguro(placas, v.quebrando.linha - 1));
        dx += de.x - a.x;
        dy += de.y - a.chao;
      }
      if (f >= tq) {
        const d = f - tq;
        dy += Math.pow(prog(d, 3, 24), 2) * 760;
        return {...a, dy, dx, rot: prog(d, 3, 24) * 70, estado: 'susto' as Estado, visivel: d < 26};
      }
      return {...a, dy, dx};
    }
    const la = a.id === (v.anda ? idDe(v.anda.quem) : '') ? linhaAnda(v, f, dur) : null;
    if (la !== null) {
      const i = Math.floor(la);
      const fr = la - i;
      const p0 = pontoLinha(placas, i);
      const p1 = pontoLinha(placas, i + 1);
      const x = lerp(p0.x, p1.x, fr);
      const y = lerp(p0.y, p1.y, fr);
      return {...a, x, chao: y, dy: a.dy - Math.sin(Math.PI * fr) * 110, estado: (fr > 0.05 && fr < 0.95 ? 'susto' : a.estado) as Estado, olhar: 1};
    }
    return a;
  });
  const naPonte = atores.filter((a) => {
    if (v.anda && a.id === idDe(v.anda.quem)) return true;
    const l = linhaDe(a.id);
    return l && l.linha < PASSOS_PONTE;
  });
  const frente = naPonte.sort((p, q) => q.x - p.x)[0];
  const geral: Foco[] = [
    {x: 960, y: 640, z: 1.06},
    frente ? {x: frente.x, y: frente.chao - ALTURA_PONTE * 0.55, z: 1.55} : chegaram.length ? {x: 1640, y: 600, z: 1.3} : {x: 700, y: 620, z: 1.3},
    chegaram.length && !frente ? {x: 1560, y: 610, z: 1.2} : {x: 330, y: 620, z: 1.4},
  ];
  const extras: EventoFoco[] = [];
  if (tq !== null && v.quebrando) {
    const p = posPlaca(v.quebrando.linha, v.quebrando.lado);
    extras.push({at: tq - 20, dur: 48, alvo: {x: p.x, y: p.y - 80, z: 1.55}, T: 12});
  }
  // R3: câmera lateral seguindo quem atravessa (segue) ou parada na ponte inteira (inteira)
  const quemAnda = v.anda ? idDe(v.anda.quem) : null;
  const baseSegue = (fr: number): Foco => {
    const la = linhaAnda(v, fr, dur) ?? -1;
    const i = Math.floor(la);
    const p0 = pontoLinha(placas, i);
    const p1 = pontoLinha(placas, i + 1);
    const x = lerp(p0.x, p1.x, la - i);
    return {x: clamp(x + 140, 560, 1360), y: 590, z: 1.22}; // R5: mais aberta e mais baixa: os vidros aparecem inteiros
  };
  const base = v.segue && quemAnda ? baseSegue : v.inteira ? passeioEntre([{x: 960, y: 590, z: 1.0}, {x: 975, y: 600, z: 1.03}], seed, 120) : passeioEntre(geral, seed, 105);
  const ext = v.segue || v.inteira ? extras : [...extras, ...eventosSemCorte(atores, over, dur, 560)];
  const cam = camJogo({atores, over, f, dur, seed, base, alvoTela: 560, extras: ext, cy: 600, falas: false});
  // R5: a placa "PROIBIDO CORRER NA PONTE" é texto do cenário: balão e meme não sentam em cima
  const zonas: Caixa[] = [];
  if (!v.segue) {
    const p0 = naTela(cam, {x: 530, y: 360});
    const p1 = naTela(cam, {x: 1070, y: 480});
    zonas.push({left: p0.x, top: p0.y, width: p1.x - p0.x, height: p1.y - p0.y});
  }
  // R6: a plaquinha RACHADURA (próximo vidro) também é texto: balão não senta em cima
  const laD = v.dica ? linhaAnda(v, f, dur) : null;
  if (laD !== null && laD > -0.95) {
    const prox = Math.floor(laD + 0.02) + 1;
    if (prox >= 0 && prox < PASSOS_PONTE) {
      const base = v.placas && v.placas.length ? v.placas : PLACAS_PADRAO();
      const falso: LadoPonte = ladoSeguro(base, prox) === 'esq' ? 'dir' : 'esq';
      const p = posPlaca(prox, falso);
      const q0 = naTela(cam, {x: p.x + 150 - 140, y: p.y - 6 + (falso === 'esq' ? -170 : -250) - 40});
      const q1 = naTela(cam, {x: p.x + 150 + 140, y: p.y - 6 + (falso === 'esq' ? -170 : -250) + 40});
      zonas.push({left: q0.x, top: q0.y, width: q1.x - q0.x, height: q1.y - q0.y});
    }
  }
  return {cam, atores, anc: ancoras(atores, cam), rotulos: rotulosDeJ(atores, cam), zonas};
};

// R5: no próximo passo, o vidro com rachadura (a dica, que no log marca sempre o vidro falso) ganha a rachadura desenhada e a plaquinha;
// o vidro forte onde o Inkling acabou de pisar acende
const DicaPonte: React.FC<{placas: [EstadoPlaca, EstadoPlaca][]; la: number; f: number}> = ({placas, la, f}) => {
  const atual = Math.floor(la + 0.02);
  const prox = atual + 1;
  const pulso = 0.5 + 0.5 * Math.sin(f / 4);
  const el: React.ReactNode[] = [];
  if (prox >= 0 && prox < PASSOS_PONTE) {
    const seguro = ladoSeguro(placas, prox);
    const falso: LadoPonte = seguro === 'esq' ? 'dir' : 'esq';
    const p = posPlaca(prox, falso);
    el.push(
      <g key="r" transform={`translate(${p.x} ${p.y - 6})`}>
        <path d="M-46 -8 L-16 4 L-4 -14 L14 6 L40 -6 M-4 -14 L2 -30 M14 6 L20 18" stroke={TINTA} strokeWidth={9} fill="none" strokeLinecap="round" strokeLinejoin="round" />
        <path d="M-46 -8 L-16 4 L-4 -14 L14 6 L40 -6 M-4 -14 L2 -30 M14 6 L20 18" stroke="#ffffff" strokeWidth={4} fill="none" strokeLinecap="round" strokeLinejoin="round" />
        <g transform={`translate(150 ${falso === 'esq' ? -170 : -250})`}>
          <path d={falso === 'esq' ? 'M-150 160 L-60 30' : 'M-150 240 L-60 30'} stroke={TINTA} strokeWidth={10} strokeLinecap="round" />
          <rect data-chk="item" x={-128} y={-28} width={256} height={58} rx={12} fill="#ffc93c" stroke={TINTA} strokeWidth={6} />
          <text y={16} fontFamily={FONTE_TJ} fontSize={40} textAnchor="middle" fill="#24140a" letterSpacing={2}>RACHADURA</text>
        </g>
      </g>,
    );
  }
  if (atual >= 0 && atual < PASSOS_PONTE) {
    const p = posPlaca(atual, ladoSeguro(placas, atual));
    el.push(<ellipse key="b" cx={p.x} cy={p.y} rx={92} ry={30} fill="#7dff8a" opacity={0.35 + 0.3 * pulso} />);
  }
  return <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0, overflow: 'visible'}}>{el}</svg>;
};

export const PonteView: React.FC<{v: VisualPonte; lay: LayoutJ; over: OverJogos[]; f: number; dur: number; ctx: CtxCena}> = ({v, lay, over, f, dur, ctx}) => {
  const base = v.placas && v.placas.length ? v.placas : PLACAS_PADRAO();
  const tq = tempoQuebra(v, over, dur);
  const q = v.quebrando;
  const placas = base.map((p, i) => {
    if (!q || i !== q.linha) return p;
    const r: [EstadoPlaca, EstadoPlaca] = [p[0], p[1]];
    r[q.lado === 'esq' ? 0 : 1] = tq !== null && f >= tq ? 'quebrada' : 'intacta';
    return r;
  });
  const la = linhaAnda(v, f, dur);
  if (la !== null) {
    // na travessia, o vidro só fica marcado como seguro depois que alguém pisou nele
    const pisou = Math.floor(la + 0.02);
    placas.forEach((p, i) => {
      if (i > pisou) placas[i] = [p[0] === 'segura' ? 'intacta' : p[0], p[1] === 'segura' ? 'intacta' : p[1]];
    });
  }
  const quebrando = q && tq !== null && f >= tq ? {linha: q.linha, lado: q.lado, quadros: f - tq} : null;
  const destaque = v.destaque ?? q?.linha ?? (la !== null ? clamp(Math.round(la), 0, PASSOS_PONTE - 1) : null);
  return (
    <Mundo cam={lay.cam}>
      <FundoPonte frame={f} placas={placas} quebrando={quebrando} destaque={destaque} semAvisos={!!v.segue} />
      {v.dica && la !== null && la > -0.95 ? <DicaPonte placas={base} la={la} f={f} /> : null}
      <CamadaAtores atores={lay.atores} f={f} pre={ctx.pre} />
      <FrentePonte frame={f} />
    </Mundo>
  );
};

// ================= 6. FINAL =================
const zonaArte = (z: VisualFinal['zona']): {c: number; l: number; r: number} | null => {
  if (z === null || z === undefined) return null;
  if (typeof z === 'number') return z >= 2 ? null : {c: 2.5, l: 2.5, r: z === 1 ? 1.62 : 0.78};
  return z;
};
const ARTE_ITENS = ['bola', 'mochila', 'apito'];
const itensFinal = (v: VisualFinal): {tipo: string; c: number; l: number}[] => {
  const it = v.itens;
  if (!it) return [];
  if (Array.isArray(it)) return it.map((x) => ({tipo: x.tipo, c: x.c - 1, l: x.l - 1}));
  return Object.entries(it).map(([k, tipo]) => {
    const [l, c] = k.split(/[,;\s]+/).map(Number);
    return {tipo, c: (c || 1) - 1, l: (l || 1) - 1};
  });
};
const posFinal = (v: VisualFinal): Record<string, {c: number; l: number}> => {
  const r: Record<string, {c: number; l: number}> = {};
  for (const [k, p] of Object.entries(v.posicoes ?? {})) if (Array.isArray(p)) r[idDe(k)] = {l: clamp(p[0] - 1, 0, 4), c: clamp(p[1] - 1, 0, 4)};
  // duas ou mais na mesma casa: lado a lado dentro da casa (o log permite, ex.: as duas finalistas no centro)
  const grupos: Record<string, string[]> = {};
  for (const [id, q] of Object.entries(r)) (grupos[`${q.c},${q.l}`] ??= []).push(id);
  for (const ids of Object.values(grupos)) {
    if (ids.length < 2) continue;
    ids.forEach((id, i) => {
      const off = (i - (ids.length - 1) / 2) * (0.8 / Math.max(1, ids.length - 1)); // R5: mais separadas
      r[id] = {c: r[id].c + off, l: r[id].l - off};
    });
  }
  return r;
};
const ALT_PINO = 190;
const tempoAtaques = (v: VisualFinal, dur: number) => {
  const n = (v.ataques ?? []).length;
  const passo = n ? clamp((dur * 0.6) / n, 22, 54) : 0;
  return (k: number) => {
    const t = v.ataques?.[k]?.at;
    return typeof t === 'number' ? t : 14 + k * passo;
  };
};

export const layoutFinal = (v: VisualFinal, over: OverJogos[], f: number, dur: number, seed: number): LayoutJ => {
  const pos = posFinal(v);
  const ids = Object.keys(pos);
  const baseEm = (id: string) => {
    const p = pos[id];
    if (!p) return null;
    const c = celula(p.c, p.l);
    return {x: c.x, chao: c.y, altura: ALT_PINO};
  };
  const bases: BaseAtor[] = ids.map((id) => ({id, ...(baseEm(id) as {x: number; chao: number; altura: number})}));
  const atores = animaAtores(bases, over, f, 'nada', 0);
  const meio = celula(2, 2);
  const geral: Foco[] = v.perto && v.seta
    ? (() => {
        // tabuleiro mais perto, em volta da seta (ex.: a diagonal do Inkling)
        const a = celula(v.seta.de[1] - 1, v.seta.de[0] - 1);
        const b = celula(v.seta.ate[1] - 1, v.seta.ate[0] - 1);
        const cx = (a.x + b.x) / 2 + 120;
        const cy = (a.y + b.y) / 2 - 40;
        return [{x: cx, y: cy + 60, z: 1.4}, {x: cx + 40, y: cy + 70, z: 1.46}];
      })()
    : [
        {x: meio.x, y: meio.y + 30, z: 1.02},
        {x: meio.x - 160, y: meio.y + 90, z: 1.16},
        {x: meio.x + 160, y: meio.y + 20, z: 1.16},
      ];
  const tA = tempoAtaques(v, dur);
  const extras: EventoFoco[] = (v.ataques ?? []).flatMap((a, k) => {
    const pa = pos[idDe(a.alvo)];
    if (!pa) return [];
    const c = celula(pa.c, pa.l);
    return [{at: Math.round(tA(k)) - 6, dur: v.lento ? 70 : 26, alvo: {x: c.x, y: c.y + 10, z: v.lento ? 1.45 : 1.35}, T: 12}];
  });
  // R4: alvo mais alto na tela (o tabuleiro e a ZONA cabem embaixo de quem fala)
  const cam0 = camJogo({atores, over, f, dur, seed, base: passeioEntre(geral, seed, 120), alvoTela: 300, zMax: 1.6, extras, cy: 600, posEm: (id) => baseEm(id)});
  // R5: tudo o que tem texto (pinos com plaquinha, placa ZONA, nome dos itens) fica dentro da tela, com folga
  const caixasMundo: [number, number, number, number][] = atores.filter((a) => a.visivel).map((a) => [a.x - 80, a.chao - 150, a.x + 80, a.chao + 100]);
  const za0 = zonaArte(v.zona);
  if (za0) {
    const z = celula(za0.c - 0.5, za0.l - 0.5);
    const ry = (za0.r * CH) / Math.SQRT2;
    caixasMundo.push([z.x - 160, z.y + ry + 4, z.x + 160, z.y + ry + 90]);
  }
  for (const it of itensFinal(v).filter((i) => !ARTE_ITENS.includes(i.tipo))) {
    const p = celula(it.c, it.l);
    caixasMundo.push([p.x + 56 - 130, p.y - 110, p.x + 56 + 130, p.y + 10]);
  }
  const cam = (() => {
    if (!caixasMundo.length) return cam0;
    const x0 = Math.min(...caixasMundo.map((b) => b[0]));
    const y0 = Math.min(...caixasMundo.map((b) => b[1]));
    const x1 = Math.max(...caixasMundo.map((b) => b[2]));
    const y1 = Math.max(...caixasMundo.map((b) => b[3]));
    // R6: o mapa fica sempre em tela cheia (escala >= 1, o pátio cobre a tela toda); só o que tem texto é puxado para dentro
    const livre = 70;
    const xMax = 1870;
    const sc = Math.max(1, Math.min(cam0.s, (xMax - 50) / Math.max(1, x1 - x0), (1040 - livre) / Math.max(1, y1 - y0)));
    const wx = (960 - cam0.tx) / cam0.s;
    const wy = (540 - cam0.ty) / cam0.s;
    let tx = 960 - sc * wx;
    let ty = 540 - sc * wy;
    tx = clamp(tx, xMax - sc * x1, 50 - sc * x0);
    ty = clamp(ty, 1040 - sc * y1, livre - sc * y0);
    tx = clamp(tx, 1920 * (1 - sc), 0); // nunca aparece borda do mundo (nada de roxo vazio)
    ty = clamp(ty, 1080 * (1 - sc), 0);
    return {...cam0, s: sc, tx, ty};
  })();
  const anc: Record<string, Pt> = {};
  for (const a of atores) anc[a.id] = naTela(cam, {x: a.x, y: a.chao - 150});
  // R4: o balão evita os pinos (cabeça + plaquinha) de todo mundo no tabuleiro
  const cx = (x0: number, y0: number, x1: number, y1: number): Caixa => {
    const p0 = naTela(cam, {x: x0, y: y0});
    const p1 = naTela(cam, {x: x1, y: y1});
    return {left: p0.x, top: p0.y, width: p1.x - p0.x, height: p1.y - p0.y};
  };
  // R5: pino + plaquinha do nome (que pode descer), a placa ZONA e o nome dos itens: nada cobre
  const zonas: Caixa[] = atores.map((a) => cx(a.x - 80, a.chao - 140, a.x + 80, a.chao + 100));
  const za = zonaArte(v.zona);
  if (za) {
    const z = celula(za.c - 0.5, za.l - 0.5);
    const ry = (za.r * CH) / Math.SQRT2;
    zonas.push(cx(z.x - 160, z.y + ry + 4, z.x + 160, z.y + ry + 90));
  }
  for (const it of itensFinal(v).filter((i) => !ARTE_ITENS.includes(i.tipo))) {
    const p = celula(it.c, it.l);
    zonas.push(cx(p.x + 56 - 130, p.y - 110, p.x + 56 + 130, p.y + 10));
  }
  return {cam, atores, anc, rotulos: [], zonas};
};

const Estilingue: React.FC = () => (
  <g>
    <path d="M0 30 L0 0 M0 0 L-18 -30 M0 0 L18 -30" stroke={TINTA} strokeWidth={14} strokeLinecap="round" fill="none" />
    <path d="M0 30 L0 0 M0 0 L-18 -30 M0 0 L18 -30" stroke="#a86d3c" strokeWidth={8} strokeLinecap="round" fill="none" />
    <path d="M-18 -30 Q0 -6 18 -30" stroke="#e2403a" strokeWidth={5} fill="none" />
  </g>
);
const Tampa: React.FC = () => (
  <g>
    <ellipse cx={0} cy={0} rx={30} ry={30} fill="#cfd4da" stroke={TINTA} strokeWidth={5} />
    <ellipse cx={0} cy={0} rx={20} ry={20} fill="none" stroke="#8b929c" strokeWidth={4} />
    <rect x={-10} y={-5} width={20} height={10} rx={4} fill="#8b929c" stroke={TINTA} strokeWidth={3} />
  </g>
);

// seta grande no tabuleiro (ex.: "ERA SÓ ANDAR NA DIAGONAL"), de [linha, coluna] até [linha, coluna] (1..5 como no log)
const SetaFinal: React.FC<{seta: NonNullable<VisualFinal['seta']>; f: number}> = ({seta, f}) => {
  const d = f - (seta.at ?? 20);
  if (d < 0) return null;
  const p0 = celula(seta.de[1] - 1, seta.de[0] - 1);
  const p1 = celula(seta.ate[1] - 1, seta.ate[0] - 1);
  const a = {x: p0.x, y: p0.y - 30};
  const b = {x: lerp(p0.x, p1.x, 0.86), y: lerp(p0.y, p1.y, 0.86) - 30};
  const cresce = prog(d, 0, 16);
  const bx = lerp(a.x, b.x, cresce);
  const by = lerp(a.y, b.y, cresce);
  const ang = (Math.atan2(b.y - a.y, b.x - a.x) * 180) / Math.PI;
  const pulsa = 1 + 0.06 * Math.sin(f / 4);
  return (
    <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0, overflow: 'visible'}}>
      <path d={`M${a.x} ${a.y} L${bx} ${by}`} stroke={TINTA} strokeWidth={56} strokeLinecap="round" />
      <path d={`M${a.x} ${a.y} L${bx} ${by}`} stroke="#ffd23f" strokeWidth={38} strokeLinecap="round" />
      <g transform={`translate(${bx} ${by}) rotate(${ang}) scale(${pulsa})`}>
        <path d="M-40 -64 L60 0 L-40 64 Z" fill="#ffd23f" stroke={TINTA} strokeWidth={9} strokeLinejoin="round" />
      </g>
      {seta.texto ? (
        // placa ao lado da seta (nunca acima: o HUD fica lá em cima)
        <g transform={`translate(${Math.max(a.x, b.x) + 320} ${Math.min(a.y, b.y) + 10}) scale(${pop(d - 10, 10)}) rotate(-4)`}>
          <rect x={-seta.texto.length * 11 - 22} y={-37} width={seta.texto.length * 22 + 44} height={70} rx={14} fill="#e2403a" stroke={TINTA} strokeWidth={6} />
          <text y={14} fontFamily={FONTE_TJ} fontSize={40} textAnchor="middle" fill="#ffffff" letterSpacing={2}>{seta.texto}</text>
        </g>
      ) : null}
    </svg>
  );
};

export const FinalView: React.FC<{v: VisualFinal; lay: LayoutJ; over: OverJogos[]; f: number; dur: number}> = ({v, lay, over, f, dur}) => {
  const pos = posFinal(v);
  const golpes = normalizaMapa(v.golpes);
  const esc = new Set((v.escondidas ?? []).map(idDe));
  const mortas = new Set((v.mortas ?? []).map(idDe));
  const zona = zonaArte(v.zona);
  const its = itensFinal(v);
  const arte: Item[] = its.filter((i) => ARTE_ITENS.includes(i.tipo)).map((i) => ({tipo: i.tipo as Item['tipo'], c: i.c, l: i.l}));
  const proprios = its.filter((i) => !ARTE_ITENS.includes(i.tipo));
  const tA = tempoAtaques(v, dur);
  const LT = v.lento ? 2.6 : 1; // câmera lenta no duelo final
  const ataquesVistos = (v.ataques ?? []).map((a, k) => ({a, k, t: tA(k)})).filter((x) => f >= x.t + 12 * LT);
  // `golpes` = antes dos ataques da cena; cada balão que acerta nesta cena tira 1 vida quando chega
  const golpesAgora = (id: string) => (golpes[id] ?? 0) + ataquesVistos.filter((x) => idDe(x.a.alvo) === id && x.a.resultado === 'acertou' && f >= x.t + 14 * LT).length;
  const marcadores: Marcador[] = Object.entries(pos).map(([id, p]) => {
    const tE = elimDe(id, over);
    const morto = mortas.has(id) || (tE !== null && f >= tE + 8);
    return {id, c: p.c, l: p.l, vida: clamp(2 - golpesAgora(id), 0, 2), escondido: esc.has(id), morto};
  });
  const ataques: Ataque[] = ataquesVistos.flatMap(({a}) => {
    const de = pos[idDe(a.de)];
    const para = pos[idDe(a.alvo)];
    if (!de || !para) return [];
    return [{de: [de.c, de.l] as [number, number], para: [para.c, para.l] as [number, number], acertou: a.resultado === 'acertou'}];
  });
  // câmera lenta: faixas pretas e a etiqueta enquanto os balões voam
  const tL = v.lento && (v.ataques ?? []).length ? tA(0) : null;
  const lentoP = tL !== null ? prog(f, tL - 4, tL + 4) * (1 - prog(f, tL + 60 * LT * 0.5, tL + 60 * LT * 0.5 + 8)) : 0;
  return (
    <>
    <Mundo cam={lay.cam}>
      <FundoFinal frame={f} zona={zona} itens={arte} turno={v.turno} />
      <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0, overflow: 'visible'}}>
        {proprios.map((it, i) => {
          const p = celula(it.c, it.l);
          const bob = Math.sin(f / 8 + it.c * 2 + it.l) * 6;
          // o nome do item nunca sai pela borda da tela (empurra para dentro em coordenadas do mundo)
          const nome = it.tipo === 'tampa' ? 'TAMPA' : 'ESTILINGUE';
          const sTela = naTela(lay.cam, {x: p.x + 56, y: p.y - 74});
          const meiaL = nome.length * 11 * lay.cam.s + 20;
          const empurra = (clamp(sTela.x, 40 + meiaL, 1880 - meiaL) - sTela.x) / lay.cam.s;
          return (
            <g key={i} transform={`translate(${p.x + 56} ${p.y - 30 + bob})`}>
              <ellipse cx={0} cy={36 - bob} rx={34} ry={12} fill="#fff3a0" opacity={0.4 + 0.3 * Math.sin(f / 5 + i)} />
              {it.tipo === 'tampa' ? <Tampa /> : <Estilingue />}
              <text data-chk="item" x={empurra} y={-44} fontFamily={FONTE_TJ} fontSize={34} textAnchor="middle" fill="#fff6e0" stroke={TINTA} strokeWidth={7} paintOrder="stroke" letterSpacing={1}>{nome}</text>
            </g>
          );
        })}
      </svg>
      {v.alcance ? <AlcanceFinal alc={v.alcance} pos={pos} f={f} /> : null}
      <FrenteFinal frame={f} zona={zona} marcadores={marcadores} ataques={ataques} />
      {v.seta ? <SetaFinal seta={v.seta} f={f} /> : null}
      {/* balão d'água voando e o splash; resultado escrito em cima do alvo */}
      <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0, overflow: 'visible'}}>
        {(v.ataques ?? []).map((a, k) => {
          const de = pos[idDe(a.de)];
          const para = pos[idDe(a.alvo)];
          if (!de || !para) return null;
          const t0 = tA(k);
          const d = (f - t0) / LT;
          if (d < 0 || d > 60) return null;
          const p0 = celula(de.c, de.l);
          const p1 = celula(para.c, para.l);
          const t = clamp(d / 14, 0, 1);
          const x = lerp(p0.x, p1.x, t);
          const y = lerp(p0.y - 140, p1.y - 120, t) - Math.sin(Math.PI * t) * 160;
          const res = a.resultado ?? '';
          const rotulo = res === 'acertou' ? 'SPLASH!' : res.startsWith('bloq') ? 'TAMPA!' : res.startsWith('longe') ? 'LONGE DEMAIS' : 'ERROU';
          const corR = res === 'acertou' ? '#3c7ddc' : res.startsWith('bloq') ? '#9aa1ab' : '#ffc93c';
          return (
            <g key={k}>
              {t < 1 ? (
                <g transform={`translate(${x} ${y}) rotate(${d * 25})`}>
                  <ellipse rx={20} ry={24} fill="#7cc4f2" stroke={TINTA} strokeWidth={5} />
                  <ellipse cx={-6} cy={-8} rx={6} ry={8} fill="#fff" opacity={0.7} />
                </g>
              ) : (
                <g transform={`translate(${p1.x} ${p1.y - 120})`} opacity={1 - prog(d, 40, 60)}>
                  {res === 'acertou'
                    ? Array.from({length: 10}, (_, i) => {
                        const ang = (i / 10) * Math.PI * 2;
                        const r = 20 + prog(d, 14, 30) * 90;
                        return <circle key={i} cx={Math.cos(ang) * r} cy={Math.sin(ang) * r * 0.7} r={10 * (1 - prog(d, 14, 34)) + 2} fill="#7cc4f2" stroke={TINTA} strokeWidth={3} />;
                      })
                    : null}
                  <g transform={`translate(0 -70) scale(${pop(d - 14, 9)}) rotate(-6)`}>
                    <text fontFamily={FONTE_TJ} fontSize={rotulo.length > 8 ? 46 : 62} textAnchor="middle" fill={corR} stroke={TINTA} strokeWidth={9} paintOrder="stroke" letterSpacing={2}>{rotulo}</text>
                  </g>
                </g>
              )}
            </g>
          );
        })}
      </svg>
    </Mundo>
    {lentoP > 0 ? (
      <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0, pointerEvents: 'none'}}>
        {/* R4: sem faixas pretas (cortavam a ZONA); só a etiqueta */}
        <g transform={`translate(1580 ${1000 - 60 * lentoP})`} opacity={lentoP}>
          <rect x={-230} y={-46} width={460} height={88} rx={14} fill="#ffffff" stroke={TINTA} strokeWidth={8} />
          <text y={20} fontFamily={FONTE_TJ} fontSize={60} textAnchor="middle" fill="#24140a" letterSpacing={3}>CÂMERA LENTA</text>
        </g>
      </svg>
    ) : null}
    </>
  );
};

// alcance do estilingue: as casas a até N de distância de quem tem o estilingue acendem
const AlcanceFinal: React.FC<{alc: NonNullable<VisualFinal['alcance']>; pos: Record<string, {c: number; l: number}>; f: number}> = ({alc, pos, f}) => {
  const d = f - (alc.at ?? 20);
  const q = pos[idDe(alc.quem)];
  if (d < 0 || !q) return null;
  const n = alc.casas ?? 2;
  const c0 = Math.round(q.c);
  const l0 = Math.round(q.l);
  const casas: {c: number; l: number; r: number}[] = [];
  for (let c = 0; c < 5; c++) for (let l = 0; l < 5; l++) {
    const r = Math.max(Math.abs(c - c0), Math.abs(l - l0));
    if (r >= 1 && r <= n) casas.push({c, l, r});
  }
  const centro = celula(c0, l0);
  return (
    <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0, overflow: 'visible'}}>
      {casas.map((k, i) => {
        const p = celula(k.c, k.l);
        const ap = pop(d - k.r * 5, 8);
        return (
          <g key={i} transform={`translate(${p.x} ${p.y}) scale(${ap})`} opacity={0.55 + 0.25 * Math.sin(f / 5 + k.r)}>
            <path d="M0 -58 L118 0 L0 58 L-118 0 Z" fill={k.r === 1 ? '#ffd23f' : '#ff9f43'} fillOpacity={0.45} stroke="#ffd23f" strokeWidth={6} strokeDasharray="14 8" />
          </g>
        );
      })}
      <g transform={`translate(${centro.x} ${centro.y + 86}) scale(${pop(d - 12, 10)})`}>
        <rect x={-150} y={-30} width={300} height={58} rx={12} fill="#ff9f43" stroke={TINTA} strokeWidth={5} />
        <text y={14} fontFamily={FONTE_TJ} fontSize={36} textAnchor="middle" fill="#24140a" letterSpacing={2}>{`ALCANCE: ${n} CASAS`}</text>
      </g>
    </svg>
  );
};

// ================= CLOSE (conversa no cenário de um jogo) =================
export const FundoPatio: React.FC<{frame: number}> = ({frame}) => (
  <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0}}>
    <CeuTarde frame={frame} horizonte={560} solX={1600} solY={340} />
    <PredioEscola x={60} y={150} w={1300} h={410} frame={frame} janelas={6} />
    <Arvore x={1580} y={600} s={1.25} frame={frame} />
    <Bandeirinhas x1={-20} y1={150} x2={1940} y2={190} frame={frame} n={22} flecha={90} />
    <rect x={0} y={560} width={1920} height={520} fill="#c9a27a" />
    <path d="M0 560 L1920 560" stroke={TINTA} strokeWidth={6} />
    {Array.from({length: 9}, (_, i) => <path key={i} d={`M${-200 + i * 280} 1080 L${200 + i * 200} 560`} stroke="#9b7656" strokeWidth={3} opacity={0.5} />)}
    <Amarelinha x={540} y={820} s={1.1} />
    <Escorregador x={1420} y={590} s={0.9} />
    <Bebedouro x={180} y={600} s={1} frame={frame} />
    <Pneus x={1680} y={720} s={0.8} />
    <DesenhoCrianca x={300} y={470} tipo="arcoiris" s={0.6} rot={-5} />
    <DesenhoCrianca x={900} y={470} tipo="gato" s={0.6} rot={4} />
    <Rachadura x={1200} y={900} s={1.2} />
    <Mato x={80} y={940} frame={frame} />
    <Pombo x={1200} y={700} s={0.8} frame={frame} />
  </svg>
);

const FundoDoCenario: React.FC<{cenario: Cenario; f: number}> = ({cenario, f}) => {
  switch (cenario) {
    case 'batatinha':
      return <FundoBatatinha frame={f} />;
    case 'cabo':
      return <FundoCabo frame={f} placar={['', '']} />;
    case 'gude':
      return <FundoGude frame={f} />;
    case 'ponte':
      return <FundoPonte frame={f} semAvisos />;
    default:
      return <FundoPatio frame={f} />;
  }
};

const CHAO_CL = 1010;
const ALT_CL = 600;
const inspetorCfg = (v: VisualClose): {estado: EstadoInspetor; texto: string} | null => {
  if (!v.inspetor) return null;
  if (v.inspetor === true) return {estado: 'normal', texto: ''};
  return {estado: v.inspetor.estado ?? (v.inspetor.texto ? 'placa' : 'normal'), texto: v.inspetor.texto ?? ''};
};

export const layoutClose = (v: VisualClose, over: OverJogos[], f: number, dur: number, seed: number): LayoutJ => {
  const defs = (v.atores ?? []).filter((a) => a && typeof a.id === 'string').slice(0, 6);
  const temI = !!inspetorCfg(v);
  const n = defs.length;
  const x0 = n <= 1 ? 960 : 300;
  const x1 = temI ? 1200 : 1620; // a plaquinha do Inspetor não cobre o nome de quem está do lado
  const xs = defs.map((_, i) => (n <= 1 ? (temI ? 760 : 960) : lerp(x0, x1, i / (n - 1))));
  const lot = n >= 5;
  const alt = v.fixa ? ALT_CL * 0.8 : lot ? ALT_CL * 0.92 : ALT_CL; // fixa (fios): menores, sobra espaço para as setas acima das cabeças
  const bases: BaseAtor[] = defs.map((d, i) => ({id: idDe(d.id), x: xs[i], chao: CHAO_CL, altura: alt, estado: d.estado, cinza: d.cinza, virada: d.virada}));
  const atores = animaAtores(bases, over, f, 'alcapao', 0.05);
  const geral: Foco[] = xs.length >= 3 || temI
    ? [{x: 960, y: 560, z: 1.0}, ...xs.map((x) => ({x: lerp(960, x, 0.35), y: 560, z: 1.06})), {x: 960, y: 560, z: 1.02}] // geral com todas inteiras entre os closes
    : xs.length === 2 ? xs.map((x) => ({x: lerp(960, x, 0.5), y: 560, z: 1.12})) : [{x: (xs[0] ?? 960) - 150, y: 560, z: 1.12}, {x: (xs[0] ?? 960) + 150, y: 560, z: 1.12}];
  // fixa: plano geral parado (cena dos "fios" de quem escolheu quem: todas inteiras o tempo todo)
  const baseCl = v.fixa ? [{x: 960, y: 600, z: 1.0}, {x: 975, y: 610, z: 1.03}] : geral;
  const cam = camJogo({atores, over, f, dur, seed, base: passeioEntre(baseCl, seed, 100), extras: v.fixa ? [] : eventosSemCorte(atores, over, dur, 820), cy: 580, falas: false});
  return {cam, atores, anc: ancoras(atores, cam), rotulos: rotulosDeJ(atores, cam)};
};

export const CloseView: React.FC<{v: VisualClose; lay: LayoutJ; f: number; ctx: CtxCena}> = ({v, lay, f, ctx}) => {
  const cen: Cenario = v.cenario ?? 'patio';
  const ins = inspetorCfg(v);
  return (
    <Mundo cam={lay.cam}>
      <div style={{position: 'absolute', inset: 0, filter: 'blur(3px) saturate(0.95) brightness(0.92)', transform: 'scale(1.04)', transformOrigin: '50% 60%'}}>
        <FundoDoCenario cenario={cen} f={f} />
      </div>
      <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0}}>
        <defs>
          <linearGradient id={`${ctx.pre}-chao`} x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#2a1240" stopOpacity={0} />
            <stop offset="100%" stopColor="#2a1240" stopOpacity={0.35} />
          </linearGradient>
        </defs>
        <rect x={0} y={760} width={1920} height={320} fill={`url(#${ctx.pre}-chao)`} />
        {ins ? <Inspetor frame={f} estado={ins.estado} texto={ins.texto} x={1690} y={CHAO_CL + 10} altura={660} /> : null}
      </svg>
      <CamadaAtores atores={lay.atores} f={f} pre={ctx.pre} />
      <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0}}>
        <Folhas frame={f} n={6} y0={300} y1={1000} semente={3} />
        <RaiosSol frame={f} x={1950} y={180} op={0.5} />
        <Vinheta forca={0.45} />
      </svg>
    </Mundo>
  );
};

// pontos na tela para efeitos que saem de um lugar (moedas da eliminação): a cabeça de quem caiu
export const pontoDe = (lay: LayoutJ | null, id: string): Pt => lay?.anc[id] ?? {x: 960, y: 600};
export {ruido};
