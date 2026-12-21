// Balões, pensamentos, selos, números e HUD (camada da tela, fora da câmera). SVG puro; só o meme é HTML.
import React from 'react';
import {ELENCO} from './bonecos';
import {BASE, camera, naTela, ordemDe, slotX} from './cenas';
import {clamp, CREME, elip, escurece, Fita, larg, Papel, pop, prog, quebra, Recorte, recorteD, TINTA, TITULO, Txt} from './papel';
import type {Cena, Over} from './tipos';

const nome = (id?: string) => ELENCO[id ?? '']?.nome ?? '';
const cor = (id?: string) => ELENCO[id ?? '']?.cor ?? '#888888';

// onde está a cabeça de quem fala, na tela
const cabeca = (c: Cena, ia: string, t: number, i: number) => {
  const v = c.visual;
  if (v.tipo === 'mesa') return naTela(camera(c, t, i), slotX(ordemDe(v).indexOf(ia)), BASE - 200);
  if (v.tipo === 'votos') return {x: slotX(ordemDe(v).indexOf(ia)), y: 400};
  if (v.tipo === 'duelo') return ia === v.a ? {x: 400, y: 480} : {x: 1520, y: 480};
  if (v.tipo === 'cabeca') return {x: 430, y: 470};
  if (v.tipo === 'close') return {x: 500, y: 460};
  if (v.tipo === 'cartas') { const k = Object.keys(ELENCO).indexOf(ia); return {x: 270 + (k % 4) * 460, y: 160 + Math.floor(k / 4) * 500}; }
  return {x: 960, y: 500};
};
const some = (o: Over, t: number, e = 9) => clamp((o.at + o.dur - t) / e);

export const Balao: React.FC<{o: Over; c: Cena; t: number; i: number}> = ({o, c, t, i}) => {
  const pensa = o.tipo === 'pensa';
  const p = cabeca(c, o.ia ?? '', t, i);
  const dir = p.x < 960; // balão do lado livre
  const texto = o.texto ?? '';
  const mx = c.visual.tipo === 'duelo' ? 640 : 800;
  let tam = 56;
  let ls = quebra(texto, tam, mx);
  while (ls.length > 5 && tam > 36) { tam -= 4; ls = quebra(texto, tam, mx); }
  const w = Math.min(mx, Math.max(300, ...ls.map((l) => larg(l, tam)))) + 110;
  const h = ls.length * tam * 1.2 + 100;
  const bx = dir ? Math.min(1850 - w, p.x + 190) : Math.max(70, p.x - 190 - w);
  const by = clamp(p.y - h / 2 - 50, 176, 820 - h);
  const e = pop(prog(t, o.at, 10));
  const s = some(o, t, 7);
  const px = dir ? bx : bx + w;
  const py = clamp(p.y, by + 60, by + h - 50);
  const pals = texto.split(' ').length;
  const lida = Math.floor(prog(t, o.at + 2, o.dur - 20) * pals * 1.04);
  let n = 0;
  const l = dir ? -1 : 1;
  return (
    <g opacity={s} transform={`translate(${px} ${py}) scale(${e}) translate(${-px} ${-py})`}>
      {pensa ? [[58, 13], [96, 20]].map(([d, r], k) => <Papel key={k} d={elip(px + l * (110 - d), py + 20 - k * 12, r, r * 0.85)} cor="#2b2233" borda={4} sombra={4} />)
        : <Papel d={`M${px - l * 10} ${py - 36}L${px + l * 74} ${py + 10}L${px - l * 10} ${py + 34}z`} cor={CREME} />}
      <Papel d={recorteD(bx, by, w, h, texto.length, 8)} cor={pensa ? '#2b2233' : CREME} sombra={12} bordaCor={pensa ? cor(o.ia) : '#ffffff'} />
      {!pensa && <path d={`M${px - l * 14} ${py - 30}L${px + l * 58} ${py + 9}L${px - l * 14} ${py + 28}z`} fill={CREME} />}
      <g transform={`translate(${bx + 34} ${by - 6}) rotate(-2)`}>
        <Papel d={recorteD(0, -28, larg(nome(o.ia), 42, 0.5) + (pensa ? 330 : 44), 58, 3, 3)} cor={cor(o.ia)} borda={4} sombra={5} />
        <Txt x={20} y={15} tam={42} fonte={TITULO} anc="start" cor="#fff" contorno={TINTA}>{nome(o.ia)}</Txt>
        {pensa && <Txt x={larg(nome(o.ia), 42, 0.5) + 34} y={12} tam={27} anc="start" cor="#fff" peso={800}>PENSA · SÓ VOCÊ VÊ</Txt>}
      </g>
      {ls.map((linha, k) => (
        <text key={k} xmlSpace="preserve" x={bx + 52} y={by + 50 + tam * 0.92 + k * tam * 1.2} fontSize={tam} fontFamily="Poppins, sans-serif" fontWeight={pensa ? 600 : 800} fontStyle={pensa ? 'italic' : 'normal'}>
          {linha.split(' ').map((q, j) => { n++; return <tspan key={j} fill={pensa ? CREME : TINTA} opacity={n <= lida + 1 ? 1 : 0.36}>{(j ? ' ' : '') + q}</tspan>; })}
        </text>
      ))}
    </g>
  );
};

// a dica dita em voz alta: palavra enorme em letras recortadas
export const DicaGrande: React.FC<{o: Over; c: Cena; t: number; i: number}> = ({o, c, t, i}) => {
  const p = cabeca(c, o.ia ?? '', t, i);
  const dir = p.x < 960;
  const mx = Math.min(1000, (dir ? 1850 - p.x : p.x - 70) - 170);
  const cx = dir ? p.x + 170 + mx / 2 : p.x - 170 - mx / 2;
  const s = some(o, t, 8);
  return (
    <g opacity={s}>
      <Recorte texto={(o.texto ?? '').toUpperCase()} cx={cx} cy={400} tam={170} t={t} at={o.at} passo={1.1} max={mx} />
      {o.palpite && (
        <g transform={`translate(${cx} ${556}) scale(${pop(prog(t, o.at + 14, 11))})`}>
          <Papel d={recorteD(-Math.min(mx, 640) / 2, -52, Math.min(mx, 640), 112, 6, 6)} cor="#2b2233" bordaCor="#e0483e" sombra={9} />
          <Txt x={0} y={-14} tam={28} cor="#ffb3a8">ELA ACHA QUE A PALAVRA É</Txt>
          <Txt x={0} y={42} tam={Math.min(54, ((Math.min(mx, 640) - 60) / larg(o.palpite.toUpperCase(), 100, 0.5)) * 100)} fonte={TITULO} cor="#fff">{o.palpite.toUpperCase()}</Txt>
        </g>
      )}
    </g>
  );
};

export const Selo: React.FC<{o: Over; c: Cena; t: number}> = ({o, c, t}) => {
  const tx = o.texto ?? '';
  // na votação o selo fica do lado oposto da pilha de cédulas
  const v = c.visual;
  const cont: Record<string, number> = {};
  (v.votos ?? []).forEach((x) => { cont[x.em] = (cont[x.em] ?? 0) + 1; });
  const alvo = Object.keys(cont).sort((a, b) => cont[b] - cont[a])[0];
  const vt = v.tipo === 'votos' && !!alvo;
  const col = vt ? slotX(ordemDe(v).indexOf(alvo)) : 0;
  const mm = !vt && v.tipo !== 'duelo' ? c.over.find((m) => m.tipo === 'meme' && m.at < o.at + o.dur && m.at + m.dur > o.at) : undefined;
  const livre = vt ? Math.max(col, 1920 - col) - 160 : mm ? 1330 : 1340;
  const tam = Math.min(88, (Math.min(1340, livre - 90) / larg(tx, 100, 0.47)) * 100);
  const cx = vt ? (col > 960 ? (col - 130) / 2 : (col + 130 + 1920) / 2) : mm ? (mm.lado === 'esq' ? 1205 : 715) : 960;
  const w = larg(tx, tam, 0.47) + 110;
  const k = prog(t, o.at, 7);
  return (
    <g opacity={Math.min(clamp(k * 3), some(o, t, 7))} transform={`translate(${cx} ${vt ? 860 : 948}) rotate(-2.5) scale(${1 + (1 - k) * (1 - k) * 1.3})`}>
      <Papel d={recorteD(-w / 2, -66, w, 132, tx.length, 8)} cor={o.cor ?? '#e0483e'} borda={8} sombra={13} />
      <Txt x={0} y={tam * 0.35} tam={tam} fonte={TITULO} cor="#fff" contorno={TINTA} esp={1}>{tx}</Txt>
    </g>
  );
};
export const Numero: React.FC<{o: Over; t: number}> = ({o, t}) => {
  const s = some(o, t, 8);
  return (
    <g opacity={s}>
      <rect width={1920} height={1080} fill="#150d22" opacity={0.62 * clamp(prog(t, o.at, 8))} />
      <Recorte texto={o.texto ?? ''} cx={960} cy={o.sub ? 470 : 540} tam={330} t={t} at={o.at} passo={2} max={1600} />
      {o.sub && <g transform={`translate(960 770) scale(${pop(prog(t, o.at + 12, 11))})`}><Papel d={recorteD(-larg(o.sub, 60) / 2 - 50, -56, larg(o.sub, 60) + 100, 112, 5, 6)} cor={CREME} /><Txt x={0} y={21} tam={60}>{o.sub}</Txt></g>}
    </g>
  );
};
export const Comentario: React.FC<{o: Over; t: number}> = ({o, t}) => {
  const ls = quebra(o.texto ?? '', 46, 900);
  const e = pop(prog(t, o.at, 12));
  const h = 130 + ls.length * 58;
  return (
    <g opacity={some(o, t, 8)} transform={`translate(960 ${800 + (1 - e) * 500}) rotate(-1.5)`}>
      <Papel d={recorteD(-520, -h / 2, 1040, h, 12, 7)} cor="#ffffff" sombra={13} bordaCor="#ffffff" /><Fita x={-420} y={-h / 2} rot={-20} />
      <circle cx={-450} cy={-h / 2 + 66} r={32} fill="#3f7fe0" /><Txt x={-450} y={-h / 2 + 80} tam={40} cor="#fff">{(o.nome ?? '?')[0].toUpperCase()}</Txt>
      <Txt x={-400} y={-h / 2 + 78} tam={36} anc="start" cor="#6b6675">{`@${o.nome}`}</Txt>
      {ls.map((l, k) => <Txt key={k} x={-470} y={-h / 2 + 146 + k * 58} tam={46} anc="start" peso={600}>{l}</Txt>)}
    </g>
  );
};

const Tag: React.FC<{x: number; w: number; cor: string; cima: string; baixo: string; corB: string; t: number; f: number}> = ({x, w, cor: cc, cima, baixo, corB, t, f}) => (
  <g transform={`rotate(${Math.sin(t / 33 + f) * 1.1} ${x + w / 2} 0)`}>
    <path d={`M${x + 34} -10V26M${x + w - 34} -10V26`} stroke="#e9d3a0" strokeWidth={6} />
    <Papel d={recorteD(x, 22, w, 118, f * 3 + 1, 5)} cor={cc} sombra={9} />
    <Txt x={x + w / 2} y={60} tam={28} cor={corB} peso={800} esp={1}>{cima}</Txt>
    <Txt x={x + w / 2} y={122} tam={Math.min(64, ((w - 50) / larg(baixo, 100, 0.48)) * 100)} fonte={TITULO} cor={corB === CREME ? '#fff' : TINTA}>{baixo}</Txt>
  </g>
);
export const Hud: React.FC<{c: Cena; t: number}> = ({c, t}) => {
  const v = c.visual;
  if (!v.partida || ['titulo', 'regra', 'elenco', 'premios', 'placar', 'cartas'].includes(v.tipo)) return null;
  const e = v.abre ? 1 - pop(prog(t, 30, 14)) : 0;
  return (
    <g transform={`translate(0 ${-e * 190})`}>
      <Tag x={56} w={390} cor="#f6cf4f" cima={`PARTIDA ${v.partida} DE 11`} baixo={(v.categoria ?? '').toUpperCase()} corB={TINTA} t={t} f={1} />
      {!v.esconde && <Tag x={1364} w={500} cor={v.palavra ? '#2f7d4a' : '#c92f26'} cima={v.palavra ? 'PALAVRA SECRETA · SÓ VOCÊ VÊ' : 'SÓ VOCÊ SABE'} baixo={v.palavra ?? 'NÃO EXISTE PALAVRA'} corB={CREME} t={t} f={2} />}
    </g>
  );
};
void escurece;
