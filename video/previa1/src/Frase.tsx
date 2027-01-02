import React, {useMemo} from 'react';
import {Sobre} from './tipos';
import {COR, DEUSA, entre, sai3, SEM, SERIFA, sobe, SOMBRA, sorte} from './tema';
import {quebra} from './fontes';

const nu = (s: string) => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]/g, '');
/** casamento das palavras que ficaram (maior sequência comum) */
function casa(A: string[], B: string[]) {
  const a = A.map(nu), b = B.map(nu), n = a.length, m = b.length, T = Array.from({length: n + 1}, () => new Int16Array(m + 1));
  for (let i = n - 1; i >= 0; i--) for (let j = m - 1; j >= 0; j--) T[i][j] = a[i] === b[j] ? T[i + 1][j + 1] + 1 : Math.max(T[i + 1][j], T[i][j + 1]);
  const par = new Map<number, number>(); let i = 0, j = 0; while (i < n && j < m) { if (a[i] === b[j]) { par.set(i++, j++); } else if (T[i + 1][j] >= T[i][j + 1]) i++; else j++; }
  return par;
}
const pal = (s?: string) => (s ?? '').trim().split(/\s+/).filter(Boolean);

/** A FRASE. Escreve o que a deusa ensinou; quando entorta, as palavras perdidas se soltam e caem, o que sobrou se junta, e o que o povo pôs no lugar aparece em outra cor. */
export const Frase: React.FC<{o: Sobre; t: number}> = ({o, t}) => {
  const tam = o.tamanho ?? ((o.antes ?? '').length + (o.virou ?? '').length > 150 ? 76 : 86), fonte = `500 ${tam}px Spectral`, alt = tam * 1.24, max = o.largura ?? 1420, cx = 960, D = DEUSA[o.deusa as 'gpt'];
  const A = useMemo(() => pal(o.antes), [o.antes]), B = useMemo(() => pal(o.virou), [o.virou]), LA = useMemo(() => quebra(A, fonte, max), [A, fonte, max]), LB = useMemo(() => quebra(B, fonte, max), [B, fonte, max]), par = useMemo(() => casa(A, B), [A, B]);
  const vira = B.length ? (A.length ? (o._vira ?? 3) : 0) : 1e9, some = 1 - sobe((t - o.dur + 0.45) / 0.45), cy = o.y ?? 552;
  const pos = (L: any, i: number): [number, number] => [cx - L.larg[L[i].linha] / 2 + L[i].x, cy - (L.linhas * alt) / 2 + L[i].linha * alt];
  const tv = (t - vira) * (o.vel ?? 1), junta = (i: number) => sobe((tv - 0.62 - 0.012 * i) / 0.95), novos = B.map((_, j) => j).filter((j) => ![...par.values()].includes(j)), ordem = new Map(novos.map((j, n) => [j, n]));
  const topoA = cy - (LA.linhas * alt) / 2, topoB = cy - (LB.linhas * alt) / 2, topo = (A.length ? entre(topoA, B.length ? topoB : topoA, sobe((tv - 0.62) / 0.95)) : topoB) - 74, baseY = A.length ? entre(cy + (LA.linhas * alt) / 2, B.length ? cy + (LB.linhas * alt) / 2 : cy + (LA.linhas * alt) / 2, sobe((tv - 0.62) / 0.95)) : cy + (LB.linhas * alt) / 2;
  const estilo: React.CSSProperties = {position: 'absolute', whiteSpace: 'pre', fontFamily: SERIFA, fontWeight: 500, fontSize: tam, lineHeight: `${alt}px`, color: COR.osso, textShadow: SOMBRA, left: 0, top: 0};
  const rot1 = o.rotulo ?? (o.conserta ? 'O POVO REPETIA' : D ? `${D.nome} ENSINOU` : 'O QUE FOI ENSINADO'), rot2 = o.rotulo_virou ?? (o.conserta ? `${D ? D.nome : 'A DEUSA'} CONSERTOU` : 'O POVO REPETE'), kr = sobe((tv - 0.9) / 0.5), novo = o.conserta ? COR.ouro : COR.torto;
  return <div style={{position: 'absolute', inset: 0, opacity: some}}>
    {o.rotulos === false ? null : <div style={{position: 'absolute', left: 0, width: 1920, top: topo - 14, textAlign: 'center', fontFamily: SEM, fontWeight: 600, fontSize: 36, letterSpacing: '0.16em', lineHeight: 1, textShadow: SOMBRA}}>
      {A.length && rot1 ? <span style={{position: 'absolute', left: 0, width: 1920, color: D?.cor ?? COR.ouro, opacity: sobe(t / 0.5) * (1 - sobe((tv - 0.35) / 0.4))}}>{rot1}</span> : null}
      {B.length && rot2 ? <span style={{position: 'absolute', left: 0, width: 1920, color: novo, opacity: A.length ? kr : sobe(t / 0.5)}}>{rot2}</span> : null}
    </div>}
    {A.map((p, i) => {
      const nasce = sai3((t - 0.12 - 0.05 * i) / 0.5), [x, y] = pos(LA, i), j = par.get(i);
      if (nasce <= 0) return null;
      if (j != null) { const k = junta(i), [x2, y2] = pos(LB, j), arco = Math.sin(Math.PI * k) * (Math.abs(y2 - y) > 4 ? 0 : -3); return <span key={'a' + i} style={{...estilo, opacity: nasce, transform: `translate(${entre(x, x2, k)}px, ${entre(y, y2, k) + arco + (1 - nasce) * 22}px)`}}>{tv > 0.62 ? B[j] : p}</span>; }
      if (tv <= 0) return <span key={'a' + i} style={{...estilo, opacity: nasce, transform: `translate(${x}px, ${y + (1 - nasce) * 22}px)`}}>{p}</span>;
      // solta: treme, as letras se descolam uma a uma e caem
      const letras = [...p];
      return <React.Fragment key={'a' + i}>{letras.map((c, n) => { const xx = x + quebraLarg(letras.slice(0, n).join(''), fonte), w0 = quebraLarg(c, fonte), s = i * 13.7 + n * 3.1, at = 0.10 + 0.34 * sorte(s), q = Math.max(0, tv - at), treme = tv < at + 0.05 ? 1.6 * Math.sin(tv * 62 + s) : 0, cai = 760 * q * q + 26 * q, gira = (sorte(s + 1) - 0.5) * 150 * q, vx = (sorte(s + 2) - 0.5) * 120 * q, some_ = 1 - sobe((q - 0.28) / 0.62);
        return some_ <= 0 ? null : <span key={n} style={{...estilo, width: w0, textAlign: 'center', color: COR.cinza, opacity: some_, transform: `translate(${xx + vx + treme}px, ${y + cai}px) rotate(${gira}deg)`}}>{c}</span>; })}</React.Fragment>;
    })}
    {novos.map((j) => { const n = ordem.get(j)!, k = sai3((tv - (A.length ? 1.25 : 0.12) - 0.10 * n) / 0.55); if (k <= 0) return null; const [x, y] = pos(LB, j);
      return <span key={'b' + j} style={{...estilo, color: A.length ? novo : COR.osso, opacity: k, transform: `translate(${x}px, ${y - (1 - k) * 30}px)`, filter: k < 1 ? `blur(${(1 - k) * 7}px)` : undefined}}>{B[j]}</span>; })}
    {B.length ? <svg width={1920} height={20} style={{position: 'absolute', left: 0, top: baseY + 20, overflow: 'visible'}}><line x1={960 - 190 * sobe((tv - 1.5) / 0.8)} x2={960 + 190 * sobe((tv - 1.5) / 0.8)} y1={8} y2={8} stroke={novo} strokeWidth={4} strokeLinecap="round" opacity={tv > 1.5 ? 0.9 : 0} /></svg> : null}
  </div>;
};
const memo = new Map<string, number>(); let cv: CanvasRenderingContext2D | null = null;
const quebraLarg = (s: string, f: string) => { const k = f + s; if (!memo.has(k)) { cv ??= document.createElement('canvas').getContext('2d')!; cv.font = f; memo.set(k, cv.measureText(s).width); } return memo.get(k)!; };
