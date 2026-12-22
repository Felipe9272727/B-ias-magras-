// Cenas de A PALAVRA SECRETA (SVG puro; recebem o quadro `t` da cena).
import React from 'react';
import {Boneco, ELENCO, Estado, IDS} from './bonecos';
import {Cortina, Fundo, Mesa, Sanefa} from './cenarios';
import {Alfinete, clamp, CREME, elip, escurece, Fita, H, larg, lerp, Papel, pop, prog, quebra, rasgadoD, Recorte, recorteD, rnd, suave, TINTA, TITULO, Txt, W} from './papel';
import type {Cena, Over, Visual} from './tipos';

const nome = (id?: string) => ELENCO[id ?? '']?.nome ?? '';
const cor = (id?: string) => ELENCO[id ?? '']?.cor ?? '#888888';
export const BASE = 640;
export const slotX = (i: number) => 148 + i * 232;
export const ordemDe = (v: Visual) => (v.ordem && v.ordem.length ? v.ordem : IDS);
const ativo = (o: Over, t: number) => t >= o.at && t < o.at + o.dur;
const ehImp = (v: Visual, id: string) => v.impostora === 'todas' || v.impostora === id;

// força do balanço de quem fala: entra e sai em 7 quadros, sem tranco
export const forcaDe = (c: Cena, id: string, t: number) => {
  const o = c.over.find((x) => ['fala', 'dica'].includes(x.tipo) && x.ia === id && ativo(x, t));
  return o ? suave(Math.min((t - o.at) / 7, (o.at + o.dur - 12 - t) / 7)) : 1;
};
export const estadoDe = (c: Cena, id: string, t: number): Estado => {
  const fala = c.over.find((o) => ['fala', 'dica'].includes(o.tipo) && o.ia === id && ativo(o, t));
  if (fala && t < fala.at + fala.dur - 12) return 'falando';
  if (c.over.some((o) => o.tipo === 'pensa' && o.ia === id && ativo(o, t))) return 'pensando';
  const ac = [...c.over].reverse().find((o) => o.tipo === 'acao' && o.ia === id && t >= o.at);
  if (ac?.estado) return ac.estado;
  return c.visual.estados?.[id] ?? 'normal';
};
const quemFala = (c: Cena, t: number) => c.over.find((o) => ['fala', 'pensa', 'dica', 'foco'].includes(o.tipo) && o.ia && ativo(o, t))?.ia ?? null;

// ---------------------------------------------------------------- carta de cada IA (de frente para o público)
export const Carta: React.FC<{x: number; y: number; id: string; palavra: string; t: number; s?: number; rot?: number; diferente?: boolean}> = ({x, y, id, palavra, t, s = 1, rot = 0, diferente}) => {
  const vazia = palavra === '';
  const tam = Math.min(37, (184 / Math.max(1, larg(palavra, 100, 0.47))) * 100);
  return (
    <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`}>
      <Papel d={recorteD(-104, 0, 208, 138, id.length * 7 + x, 4)} cor={vazia ? '#ffdfd6' : CREME} borda={5} sombra={7} bordaCor={vazia ? '#e0483e' : '#ffffff'} />
      <path d={recorteD(-98, 6, 196, 46, id.length + 3, 2)} fill={cor(id)} />
      <Txt x={0} y={41} tam={33} fonte={TITULO} cor="#fff" contorno={TINTA} esp={1}>{nome(id)}</Txt>
      {vazia ? (
        <g><Txt x={0} y={98} tam={39} fonte={TITULO} cor="#c92f26">IMPOSTORA</Txt><Txt x={0} y={124} tam={18} cor="#8a4a44" peso={700}>não sabe a palavra</Txt><path d={ret2(-98, 56, 196, 76)} fill="none" stroke="#e0483e" strokeWidth={4} strokeDasharray="12 9" strokeDashoffset={-t * 0.6} /></g>
      ) : <Txt x={0} y={106} tam={tam} fonte={TITULO} cor={diferente ? '#c92f26' : TINTA}>{palavra}</Txt>}
    </g>
  );
};
const ret2 = (x: number, y: number, w: number, h: number) => `M${x} ${y}h${w}v${h}h${-w}z`;

const Bilhete: React.FC<{x: number; y: number; texto: string; ia: string; k: number; imp?: boolean}> = ({x, y, texto, ia, k, imp}) => {
  if (k <= 0) return null;
  const tam = Math.min(36, (184 / Math.max(1, larg(texto, 100, 0.56))) * 100);
  const r = (rnd(x + y + texto.length) - 0.5) * 7;
  return (
    <g transform={`translate(${x} ${y - (1 - Math.min(1, k)) * 60}) rotate(${r}) scale(${k})`}>
      <Papel d={recorteD(-102, -34, 204, 70, x + texto.length, 4)} cor={imp ? '#ffc9bd' : '#fff1b8'} borda={3} sombra={5} bordaCor={cor(ia)} />
      <Txt x={0} y={tam * 0.36} tam={tam} peso={800}>{texto}</Txt>
      <Alfinete x={0} y={-32} cor={cor(ia)} />
    </g>
  );
};

// ---------------------------------------------------------------- câmera
export type Cam = {x: number; y: number; z: number};
// Trechos de foco da cena: quem a câmera olha em cada intervalo [de, ate). Buraco curto entre duas falas segura o foco.
type Trecho = {de: number; ate: number; q: string | null; r2: boolean};
const memo = new WeakMap<Cena, Trecho[]>();
export const trechos = (c: Cena): Trecho[] => {
  const pronto = memo.get(c);
  if (pronto) return pronto;
  const cortes = [...new Set([0, c.dur, ...c.over.flatMap((o) => [o.at, o.at + o.dur])])].filter((x) => x >= 0 && x <= c.dur).sort((x, y) => x - y);
  let ts: Trecho[] = [];
  for (let k = 0; k + 1 < cortes.length; k++) {
    const m = (cortes[k] + cortes[k + 1]) / 2;
    const r2 = c.over.some((o) => o.tipo === 'dica' && o.rodada === 2 && ativo(o, m));
    ts.push({de: cortes[k], ate: cortes[k + 1], q: quemFala(c, m), r2});
  }
  const junta = () => { ts = ts.reduce<Trecho[]>((r, x) => { const u = r[r.length - 1]; if (u && u.q === x.q && u.r2 === x.r2) u.ate = x.ate; else r.push({...x}); return r; }, []); };
  junta();
  ts.forEach((x, k) => { if (!x.q && k > 0 && k + 1 < ts.length && x.ate - x.de < 24) { x.q = ts[k - 1].q; x.r2 = ts[k - 1].r2; } });
  junta();
  memo.set(c, ts);
  return ts;
};
// peso contínuo de cada trecho no instante t (somam 1): janela suave de `jan` quadros, adiantada em `adi`. Sem amostras = sem degraus.
const passa = (x: number) => { const k = clamp(x + 0.5); return k * k * k * (k * (k * 6 - 15) + 10); };
export const pesos = (c: Cena, t: number, jan: number, adi: number) => {
  const ts = trechos(c); const u = t + adi;
  return ts.map((x, k) => ({x, w: (k === ts.length - 1 ? 1 : passa((x.ate - u) / jan)) - (k === 0 ? 0 : passa((x.de - u) / jan))})).filter((p) => p.w > 0);
};
// 0..1: quanto o foco está em cada personagem (luz, fundo e tamanho entram e saem junto com a câmera)
export const focoEm = (c: Cena, t: number) => {
  const r: Record<string, number> = {};
  pesos(c, t, 16, 4).forEach(({x, w}) => { if (x.q) r[x.q] = (r[x.q] ?? 0) + w; });
  return r;
};
export const camera = (c: Cena, t: number, i: number): Cam => {
  const av = suave(t / Math.max(60, c.dur));
  if (c.visual.tipo !== 'mesa') return {x: 960 + Math.sin(t / 90 + i) * 12, y: 540 + Math.cos(t / 110 + i) * 7, z: 1.005 + 0.035 * av};
  let x = 0; let y = 0; let z = 0;
  const ordem = ordemDe(c.visual);
  pesos(c, t, 38, 6).forEach(({x: tr, w}) => {
    const zz = tr.q ? 1.5 + 0.056 * av : 1 + 0.035 * av;
    const mx = W / 2 / zz; const my = H / 2 / zz;
    // o limite da borda vale no alvo (antes da mistura), para a viagem não bater na parede no meio do caminho
    x += w * clamp(tr.q ? slotX(ordem.indexOf(tr.q)) : 960, mx - 20, W - mx + 20);
    y += w * clamp(tr.q ? (tr.r2 ? 630 : 580) : 540, my - 13, H - my + 13);
    z += w * zz;
  });
  return {x: x + Math.sin(t / 95 + i) * 10, y: y + Math.cos(t / 120 + i * 2) * 7, z};
};
export const naTela = (cam: Cam, x: number, y: number) => ({x: (x - cam.x) * cam.z + W / 2, y: (y - cam.y) * cam.z + H / 2});
const ComCam: React.FC<{cam: Cam; children: React.ReactNode}> = ({cam, children}) => <g transform={`translate(${W / 2} ${H / 2}) scale(${cam.z}) translate(${-cam.x} ${-cam.y})`}>{children}</g>;

const abertura = (v: Visual, t: number, dur: number) => {
  let a = 1;
  if (v.abre) a = suave(prog(t, 8, 42));
  if (v.fecha) a = Math.min(a, 1 - suave(prog(t, dur - 34, 26)));
  return a;
};

const Holofote: React.FC<{x: number}> = ({x}) => <path d={`M${x - 26} 20H${x + 26}L${x + 175} 690H${x - 175}z`} fill="#fff3c4" opacity={0.17} />;

// ---------------------------------------------------------------- MESA
const palavraDe = (v: Visual, id: string) => (v.cartas && id in v.cartas ? v.cartas[id] : ehImp(v, id) ? '' : v.palavra ?? '');
export const MesaView: React.FC<{c: Cena; t: number; i: number}> = ({c, t, i}) => {
  const v = c.visual;
  const ordem = ordemDe(v);
  const cam = camera(c, t, i);
  const foco = focoEm(c, t);
  const tot = clamp(Object.values(foco).reduce((s, w) => s + w, 0));
  const xq = tot > 0 ? Object.entries(foco).reduce((s, [id, w]) => s + slotX(ordem.indexOf(id)) * w, 0) / tot : 960;
  const novas = c.over.filter((o) => o.tipo === 'dica');
  return (
    <ComCam cam={cam}>
      <Fundo cenario={v.cenario ?? 'VAZIO'} t={t} escuro={0.05 + 0.11 * tot} />
      {Object.entries(foco).map(([id, w]) => <g key={id} opacity={w}><Holofote x={slotX(ordem.indexOf(id))} /></g>)}
      {ordem.map((id, k) => {
        const olhar = clamp((xq - slotX(k)) / 420, -1, 1) * clamp(tot - (foco[id] ?? 0));
        return <g key={id} transform={`translate(${slotX(k)} ${BASE + 8}) scale(${0.86 * (1 + 0.06 * (foco[id] ?? 0))})`}><Boneco id={id} t={t + k * 13} estado={estadoDe(c, id, t)} forca={forcaDe(c, id, t)} olhar={olhar} cinza={v.fora === id} /></g>;
      })}
      <Cortina t={t} abre={abertura(v, t, c.dur)} />
      <Mesa y={BASE} />
      {ordem.map((id, k) => <Carta key={id} id={id} x={slotX(k)} y={BASE + 22} palavra={palavraDe(v, id)} t={t} rot={(rnd(k * 3.3) - 0.5) * 5} diferente={!!v.cartas && id in v.cartas} />)}
      {[1, 2].map((r) => ordem.map((id, k) => {
        const ja = v.dicas?.find((d) => d.ia === id && d.rodada === r);
        const nv = novas.find((o) => o.ia === id && (o.rodada ?? 1) === r);
        const txt = nv?.texto ?? ja?.dica;
        if (!txt) return null;
        return <Bilhete key={`${r}${id}`} x={slotX(k)} y={862 + (r - 1) * 94} texto={txt} ia={id} imp={ehImp(v, id)} k={nv ? pop(prog(t, nv.at + 8, 12)) : 1} />;
      }))}
      <Sanefa />
    </ComCam>
  );
};

// ---------------------------------------------------------------- CLOSE e DUELO
export const CloseView: React.FC<{c: Cena; t: number; i: number}> = ({c, t, i}) => {
  const v = c.visual;
  const id = v.ia ?? 'haiku';
  const imp = ehImp(v, id);
  return (
    <ComCam cam={camera(c, t, i)}>
      <g transform="translate(-480 -330) scale(1.5)"><Fundo cenario={v.cenario ?? 'VAZIO'} t={t} escuro={0.3} /></g>
      <Holofote x={500} />
      <g transform="translate(500 905) scale(1.78)"><Boneco id={id} t={t} estado={estadoDe(c, id, t)} forca={forcaDe(c, id, t)} olhar={0.5} /></g>
      <Mesa y={890} />
      <Carta x={500} y={870} s={1.32} id={id} palavra={palavraDe(v, id)} t={t} rot={-3} diferente={!!v.cartas && id in v.cartas} />
      {imp && <g transform={`translate(1000 ${-6})`} />}
    </ComCam>
  );
};
export const DueloView: React.FC<{c: Cena; t: number; i: number}> = ({c, t, i}) => {
  const v = c.visual;
  const A = v.a ?? 'mimo'; const B = v.b ?? 'glm';
  const foco = focoEm(c, t);
  return (
    <ComCam cam={camera(c, t, i)}>
      <g transform="translate(-480 -330) scale(1.5)"><Fundo cenario={v.cenario ?? 'VAZIO'} t={t} escuro={0.34} /></g>
      <path d="M975 -40L925 260L1000 470L930 720L970 1100" stroke={CREME} strokeWidth={14} fill="none" strokeLinejoin="round" opacity={0.75} />
      {[[A, 400, 1], [B, 1520, -1]].map(([id, x, l]) => (
        <g key={x as number}>
          {(foco[id as string] ?? 0) > 0 && <g opacity={foco[id as string]}><Holofote x={x as number} /></g>}
          <g transform={`translate(${(x as number) + (foco[id as string] ?? 0) * (l as number) * 26} 905) scale(1.55)`}><Boneco id={id as string} t={t + (l as number) * 20} estado={estadoDe(c, id as string, t)} forca={forcaDe(c, id as string, t)} olhar={l as number} /></g>
        </g>
      ))}
      <Mesa y={890} />
      {[[A, 400], [B, 1520]].map(([id, x], k) => <Carta key={x as number} x={x as number} y={876} s={1.25} id={id as string} palavra={palavraDe(v, id as string)} t={t} rot={k ? 3 : -3} diferente={!!v.cartas && (id as string) in v.cartas} />)}
    </ComCam>
  );
};

// ---------------------------------------------------------------- VOTAÇÃO (cédulas voando até a caixa de cada uma)
export const VotosView: React.FC<{c: Cena; t: number; i: number}> = ({c, t, i}) => {
  const v = c.visual;
  const ordem = ordemDe(v);
  const eventos = c.over.filter((o) => o.tipo === 'voto');
  const pilha: Record<string, number> = {};
  const base = 520;
  return (
    <ComCam cam={camera(c, t, i)}>
      <Fundo cenario={v.cenario ?? 'VAZIO'} t={t} escuro={0.42} />
      <Sanefa />
      {ordem.map((id, k) => {
        const levou = (v.votos ?? []).filter((x, j) => x.em === id && eventos.find((e) => e.k === j && t >= e.at + 15)).length;
        const est = c.over.some((o) => o.tipo === 'acao' && o.ia === id && t >= o.at) ? estadoDe(c, id, t) : levou >= 3 ? 'susto' : levou > 0 ? 'triste' : estadoDe(c, id, t);
        return (
          <g key={id}>
            <g transform={`translate(${slotX(k)} ${base}) scale(0.8)`}><Boneco id={id} t={t + k * 11} estado={est} /></g>
            <Papel d={recorteD(slotX(k) - 106, base - 6, 212, 58, k + 2, 3)} cor={cor(id)} borda={4} />
            <Txt x={slotX(k)} y={base + 38} tam={38} fonte={TITULO} cor="#fff" contorno={TINTA}>{nome(id)}</Txt>
            <path d={ret2(slotX(k) - 106, base + 62, 212, 520)} fill="#120a1c" opacity={0.34} />
            {ehImp(v, id) && <g transform={`translate(${slotX(k)} ${base - 38}) rotate(${-4 + Math.sin(t / 12) * 3})`}><Papel d={recorteD(-100, -24, 200, 48, 9, 3)} cor="#e0483e" borda={4} /><Txt x={0} y={13} tam={36} fonte={TITULO} cor="#fff">IMPOSTORA</Txt></g>}
          </g>
        );
      })}
      {(v.votos ?? []).map((x, j) => {
        const e = eventos.find((o) => o.k === j);
        if (!e || t < e.at) return null;
        const n = (pilha[x.em] = (pilha[x.em] ?? 0) + 1) - 1;
        const k = suave(prog(t, e.at, 16));
        const x0 = slotX(ordem.indexOf(x.de)); const x1 = slotX(ordem.indexOf(x.em));
        const y1 = 1030 - n * 58;
        return (
          <g key={j} transform={`translate(${lerp(x0, x1, k)} ${lerp(360, y1, k) - Math.sin(k * Math.PI) * 170}) rotate(${(1 - k) * 200 + (rnd(j * 7) - 0.5) * 8})`}>
            <Papel d={recorteD(-94, -27, 188, 54, j + 4, 3)} cor={CREME} borda={4} bordaCor={cor(x.de)} sombra={5} />
            <circle cx={-68} r={13} fill={cor(x.de)} stroke={TINTA} strokeWidth={3} /><Txt x={14} y={11} tam={30} fonte={TITULO}>{nome(x.de)}</Txt>
          </g>
        );
      })}
    </ComCam>
  );
};

// ---------------------------------------------------------------- DENTRO DA CABEÇA DA IMPOSTORA
export const CabecaView: React.FC<{c: Cena; t: number; i: number}> = ({c, t, i}) => {
  const v = c.visual;
  const id = v.ia ?? 'qwen';
  const ps = v.palpites ?? [];
  const h = Math.min(150, 690 / Math.max(1, ps.length));
  return (
    <ComCam cam={camera(c, t, i)}>
      <rect x={-80} y={-80} width={2100} height={1260} fill={escurece(cor(id), 0.55)} />
      {Array.from({length: 16}, (_, k) => <path key={k} d="M960 560L2700 420L2700 700z" fill={escurece(cor(id), 0.44)} transform={`rotate(${k * 22.5 + t * 0.12} 480 640)`} />)}
      <g transform="translate(430 960) scale(2.05)"><Boneco id={id} t={t} estado={estadoDe(c, id, t)} forca={forcaDe(c, id, t)} olhar={0.8} /></g>
      <Papel d={rasgadoD(860, 176, 960, 820, 5)} cor="#fff4df" borda={0} sombra={14} />
      <Txt x={1340} y={246} tam={56} fonte={TITULO} cor="#c92f26">DENTRO DA CABEÇA DA IMPOSTORA</Txt>
      {ps.map((p, k) => {
        const e = c.over.find((o) => o.tipo === 'palpite' && o.k === k);
        const kk = e ? pop(prog(t, e.at, 12)) : 0;
        if (kk <= 0) return null;
        const y = 268 + k * h;
        const certo = !!v.palavra && p.palpite.toUpperCase().includes(v.palavra);
        const tam = Math.min(58, (430 / larg(p.palpite.toUpperCase(), 100, 0.47)) * 100);
        return (
          <g key={k} transform={`translate(1340 ${y + h / 2}) scale(${kk}) translate(-1340 ${-(y + h / 2)})`}>
            <Papel d={recorteD(900, y + h * 0.12, 360, h * 0.72, k + 3, 4)} cor="#fff1b8" borda={3} bordaCor={cor(p.de)} sombra={5} />
            <Txt x={1080} y={y + h * 0.38} tam={23} cor="#8a7a6a" peso={700}>{p.de ? `${nome(p.de)} DISSE` : 'OUVIU'}</Txt><Txt x={1080} y={y + h * 0.7} tam={Math.min(40, (320 / larg(p.dica, 100)) * 100)}>{p.dica}</Txt>
            <path d={`M1280 ${y + h / 2}h42m-18 -16l18 16l-18 16`} stroke={TINTA} strokeWidth={9} fill="none" strokeLinecap="round" strokeLinejoin="round" />
            <Papel d={recorteD(1340, y + h * 0.1, 440, h * 0.76, k + 9, 5)} cor={certo ? '#5fae4b' : '#2b2233'} borda={4} sombra={6} />
            <Txt x={1560} y={y + h * 0.5 + tam * 0.34} tam={tam} fonte={TITULO} cor="#fff">{p.palpite.toUpperCase()}</Txt>
            {certo && <path d={`M1752 ${y + h * 0.2}l12 14l26 -34`} stroke="#fff" strokeWidth={9} fill="none" strokeLinecap="round" />}
          </g>
        );
      })}
    </ComCam>
  );
};

// ---------------------------------------------------------------- PLACAR
export const PlacarView: React.FC<{c: Cena; t: number; i: number}> = ({c, t, i}) => {
  const v = c.visual;
  const dep = v.pontos ?? {}; const ant = v.antes ?? dep;
  const rank = (p: Record<string, number>) => [...IDS].sort((a, b) => (p[b] ?? 0) - (p[a] ?? 0) || IDS.indexOf(a) - IDS.indexOf(b));
  const ra = rank(ant); const rd = rank(dep);
  const k = suave(prog(t, 34, 26));
  const mx = Math.max(6, ...Object.values(dep));
  return (
    <ComCam cam={camera(c, t, i)}>
      <Fundo cenario={v.cenario ?? 'VAZIO'} t={t} escuro={0.5} />
      <Sanefa />
      <Papel d={rasgadoD(330, 110, 1260, 890, 3)} cor="#fff4df" borda={0} sombra={14} /><Fita x={430} y={112} rot={-24} /><Fita x={1490} y={112} rot={22} />
      <Recorte texto={v.titulo ?? 'PLACAR'} cx={960} cy={186} tam={92} t={t} />
      {IDS.map((id) => {
        const y = lerp(ra.indexOf(id), rd.indexOf(id), k) * 89 + 312;
        const p = lerp(ant[id] ?? 0, dep[id] ?? 0, k);
        const sobe = (dep[id] ?? 0) - (ant[id] ?? 0);
        const e = pop(prog(t, 6 + ra.indexOf(id) * 2, 10));
        return (
          <g key={id} transform={`translate(${(1 - e) * -500} ${y})`}>
            <Papel d={recorteD(640, -30, 90 + (p / mx) * 620, 60, IDS.indexOf(id) + 3, 3)} cor={cor(id)} borda={4} sombra={5} />
            <g transform="translate(596 34) scale(0.24)"><Boneco id={id} t={t} estado={sobe > 0 && t > 34 ? 'rindo' : 'normal'} /></g>
            <Txt x={545} y={14} tam={44} fonte={TITULO} anc="end">{nome(id)}</Txt>
            <Txt x={705} y={17} tam={48} fonte={TITULO} cor="#fff" contorno={TINTA}>{Math.round(p)}</Txt>
            {sobe > 0 && t > 34 && <g transform={`translate(${800 + (p / mx) * 620} 0) scale(${pop(prog(t, 36, 10))})`}><Txt x={0} y={14} tam={44} fonte={TITULO} cor="#3f8f35">{`+${sobe}`}</Txt></g>}
          </g>
        );
      })}
    </ComCam>
  );
};

// ---------------------------------------------------------------- TÍTULO (ato / partida)
export const TituloView: React.FC<{c: Cena; t: number; i: number}> = ({c, t, i}) => {
  const v = c.visual;
  const sub = quebra(v.sub ?? '', 50, 1300);
  return (
    <ComCam cam={camera(c, t, i)}>
      <Fundo cenario={v.cenario ?? 'VAZIO'} t={t} escuro={0.3} />
      <Cortina t={t} abre={v.abre ? 0.0 : 0.12} y={1030} cor={v.cor ?? '#a3243a'} /><Sanefa cor={v.cor ?? '#a3243a'} />
      {v.ato && <g transform={`translate(960 250) rotate(-3) scale(${pop(prog(t, 2, 12))})`}><Papel d={recorteD(-230, -46, 460, 92, 4, 6)} cor="#f6cf4f" /><Txt x={0} y={26} tam={70} fonte={TITULO} esp={4}>{v.ato}</Txt></g>}
      <Recorte texto={v.titulo ?? ''} cx={960} cy={480} tam={190} t={t} at={8} passo={1.3} max={1640} />
      {v.sub && <g transform={`translate(960 ${716 + (1 - pop(prog(t, 26, 12))) * 500})`}><Papel d={recorteD(-Math.min(720, larg(sub[0], 50) / 2 + 70), -62, Math.min(1440, larg(sub[0], 50) + 140), 72 + sub.length * 62, 8, 7)} cor={CREME} />{sub.map((l, k) => <Txt key={k} x={0} y={8 + k * 62} tam={50}>{l}</Txt>)}</g>}
    </ComCam>
  );
};

// ---------------------------------------------------------------- REGRAS (3 passos com mini exemplo)
export const RegraView: React.FC<{c: Cena; t: number; i: number}> = ({c, t, i}) => {
  const ini = (k: number) => c.over.find((o) => o.tipo === 'passo' && o.k === k)?.at ?? 9999;
  const col = (k: number, tit: string, corT: string, filho: React.ReactNode) => {
    const e = pop(prog(t, ini(k), 13));
    if (e <= 0) return null;
    return (
      <g key={k} transform={`translate(${340 + k * 620} ${570 + (1 - Math.min(1, e)) * 500}) rotate(${[-2, 1, 2.5][k]}) scale(${0.9 + e * 0.1})`}>
        <Papel d={recorteD(-282, -400, 564, 800, k + 5, 9)} cor="#fff4df" sombra={13} /><Fita x={0} y={-400} rot={-3} w={150} />
        <Papel d={recorteD(-250, -356, 500, 92, k + 8, 5)} cor={corT} borda={4} /><Txt x={0} y={-288} tam={60} fonte={TITULO} cor="#fff" contorno={TINTA}>{tit}</Txt>
        {filho}
      </g>
    );
  };
  const t1 = t - ini(1); const t2 = t - ini(2);
  return (
    <ComCam cam={camera(c, t, i)}>
      <Fundo cenario="PRAIA" t={t} escuro={0.36} /><Sanefa />
      {col(0, '1 PALAVRA', '#3f7fe0', <g>
        {['qwen', 'mimo', 'glm'].map((id, k) => <g key={id}><g transform={`translate(${-170 + k * 170} 50) scale(0.6)`}><Boneco id={id} t={t + k * 9} estado={k === 2 ? 'suando' : 'normal'} /></g></g>)}
        {['qwen', 'mimo', 'glm'].map((id, k) => <Carta key={id} id={id} x={-170 + k * 170} y={60} s={0.76} palavra={k === 2 ? '' : 'PRAIA'} t={t} />)}
        <Txt x={0} y={250} tam={38}>7 recebem a palavra</Txt><Txt x={0} y={306} tam={38} cor="#c92f26">1 não recebe</Txt></g>)}
      {col(1, '1 DICA POR VEZ', '#5fae4b', <g>
        {[['qwen', 'Areia'], ['mimo', 'Onda'], ['glm', 'Férias']].map(([id, d], k) => {
          const e = pop(prog(t1, 14 + k * 16, 11));
          return <g key={id} opacity={e > 0 ? 1 : 0}><g transform={`translate(-150 ${-90 + k * 150}) scale(0.36)`}><Boneco id={id} t={t} estado={k === 2 ? 'suando' : 'falando'} /></g><g transform={`translate(80 ${-140 + k * 150}) scale(${e})`}><Papel d={recorteD(-140, -44, 280, 88, k, 4)} cor={k === 2 ? '#ffc9bd' : '#fff1b8'} borda={4} bordaCor={cor(id)} /><Txt x={0} y={18} tam={50}>{d}</Txt></g></g>;
        })}
        <Txt x={0} y={320} tam={38}>uma palavra só</Txt></g>)}
      {col(2, 'VOTO', '#e0483e', <g>
        {[['GRUPO PEGOU', '+1 pra quem votou certo', '#5fae4b'], ['ELA ESCAPOU', '+3 pra impostora', '#e0483e'], ['FOI PEGA, MAS...', 'acertou a palavra? +3', '#9b6bd6']].map(([a, b, k0], k) => {
          const e = pop(prog(t2, 12 + k * 20, 11));
          return <g key={a} transform={`translate(0 ${-150 + k * 184}) scale(${e})`}><Papel d={recorteD(-244, -74, 488, 152, k + 2, 5)} cor={k0} /><Txt x={0} y={-10} tam={54} fonte={TITULO} cor="#fff">{a}</Txt><Txt x={0} y={44} tam={35} cor="#fff">{b}</Txt></g>;
        })}</g>)}
    </ComCam>
  );
};

// ---------------------------------------------------------------- AS CARTAS (a verdade da final)
export const CartasView: React.FC<{c: Cena; t: number; i: number}> = ({c, t, i}) => {
  const v = c.visual;
  return (
    <ComCam cam={camera(c, t, i)}>
      <Fundo cenario={v.cenario ?? 'VAZIO'} t={t} escuro={0.28} />
      {IDS.map((id, k) => {
        const e = c.over.find((o) => o.tipo === 'vira' && o.k === k);
        const g = e ? prog(t, e.at, 14) : 0;
        const sx = Math.abs(Math.cos(g * Math.PI));
        const frente = g > 0.5;
        const x = 270 + (k % 4) * 460; const y = 300 + Math.floor(k / 4) * 500;
        return (
          <g key={id}>
            <g transform={`translate(${x} ${y + 26}) scale(0.72)`}><Boneco id={id} t={t + k * 8} estado={estadoDe(c, id, t)} forca={forcaDe(c, id, t)} /></g>
            <g transform={`translate(${x} ${y + 118}) rotate(${(rnd(k * 2.2) - 0.5) * 5}) scale(${Math.max(0.03, sx)} 1)`}>
              <Papel d={recorteD(-186, -102, 372, 214, k + 4, 6)} cor={frente ? '#ffdfd6' : cor(id)} borda={7} sombra={11} bordaCor={frente ? '#e0483e' : CREME} />
              {frente ? <g><Txt x={0} y={-36} tam={40} peso={800}>VOCÊ É A</Txt><Txt x={0} y={42} tam={82} fonte={TITULO} cor="#c92f26">IMPOSTORA</Txt><Txt x={0} y={88} tam={34} fonte={TITULO} cor={escurece(cor(id), 0.25)}>{nome(id)}</Txt></g>
                : <g><Txt x={0} y={50} tam={150} fonte={TITULO} cor="#fff" contorno={TINTA}>?</Txt></g>}
            </g>
          </g>
        );
      })}
    </ComCam>
  );
};

// ---------------------------------------------------------------- ELENCO e PRÊMIOS
export const ElencoView: React.FC<{c: Cena; t: number; i: number}> = ({c, t, i}) => (
  <ComCam cam={camera(c, t, i)}>
    <Fundo cenario={c.visual.cenario ?? 'VAZIO'} t={t} escuro={0.24} />
    {IDS.map((id, k) => {
      const e = c.over.find((o) => o.tipo === 'foco' && o.ia === id);
      const kk = pop(prog(t, 4 + k * 5, 14));
      const on = e && t >= e.at && t < e.at + e.dur;
      return <g key={id} transform={`translate(${slotX(k)} ${BASE + 10 + (1 - kk) * 520}) scale(${on ? 1.06 : 0.88})`}><Boneco id={id} t={t + k * 10} estado={on ? 'rindo' : 'normal'} /></g>;
    })}
    <Cortina t={t} abre={abertura(c.visual, t, c.dur)} /><Mesa y={BASE} />
    {IDS.map((id, k) => {
      const kk = pop(prog(t, 12 + k * 5, 12));
      return <g key={id} transform={`translate(${slotX(k)} 745) rotate(${(rnd(k) - 0.5) * 7}) scale(${kk})`}><Papel d={recorteD(-108, -44, 216, 88, k + 4, 5)} cor={cor(id)} /><Txt x={0} y={20} tam={52} fonte={TITULO} cor="#fff" contorno={TINTA}>{nome(id)}</Txt></g>;
    })}
    <Sanefa />
  </ComCam>
);
export const PremiosView: React.FC<{c: Cena; t: number; i: number}> = ({c, t, i}) => {
  const ps = c.visual.premios ?? [];
  const pos = ps.length <= 3 ? ps.map((_, k) => [960 + (k - (ps.length - 1) / 2) * 580, 580]) : ps.map((_, k) => [420 + (k % 3) * 540, 330 + Math.floor(k / 3) * 470]);
  const s = ps.length <= 3 ? 1.25 : 1;
  return (
    <ComCam cam={camera(c, t, i)}>
      <Fundo cenario={c.visual.cenario ?? 'VAZIO'} t={t} escuro={0.46} /><Sanefa />
      {ps.map((p, k) => {
        const e = c.over.find((o) => o.tipo === 'premio' && o.k === k);
        const kk = e ? pop(prog(t, e.at, 14)) : 0;
        if (kk <= 0) return null;
        const tl = quebra(p.titulo, 40, 420);
        return (
          <g key={k} transform={`translate(${pos[k][0]} ${pos[k][1]}) rotate(${(rnd(k * 4) - 0.5) * 5}) scale(${kk * s})`}>
            <Papel d={recorteD(-236, -206, 472, 420, k + 2, 8)} cor="#fff4df" sombra={12} /><Fita x={0} y={-206} rot={-4} w={130} />
            {tl.map((l, j) => <Txt key={j} x={0} y={-150 + j * 42} tam={42} fonte={TITULO} cor="#c92f26">{l}</Txt>)}
            <g transform="translate(-116 168) scale(0.56)"><Boneco id={p.ia} t={t + k * 7} estado={p.estado ?? 'rindo'} /></g>
            <Txt x={98} y={60} tam={Math.min(112, (210 / larg(p.numero.split('|')[0], 100, 0.5)) * 100)} fonte={TITULO} cor={cor(p.ia)} contorno={TINTA}>{p.numero.split('|')[0]}</Txt>
            <Txt x={98} y={110} tam={27}>{p.numero.split('|')[1] ?? ''}</Txt><Txt x={98} y={168} tam={48} fonte={TITULO}>{nome(p.ia)}</Txt>
          </g>
        );
      })}
    </ComCam>
  );
};

export const VISTAS: Record<Visual['tipo'], React.FC<{c: Cena; t: number; i: number}>> = {
  mesa: MesaView, close: CloseView, duelo: DueloView, votos: VotosView, cabeca: CabecaView, placar: PlacarView, titulo: TituloView, regra: RegraView, cartas: CartasView, elenco: ElencoView, premios: PremiosView,
};
void elip; void Alfinete;
