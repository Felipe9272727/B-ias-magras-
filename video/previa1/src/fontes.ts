import {staticFile} from 'remotion';

// Spectral e Barlow Condensed (SIL Open Font License), guardadas em public/fontes
const F: [string, string, string, string][] = [
  ['Spectral', '500', 'normal', 'spectral-latin-500-normal'], ['Spectral', '500', 'italic', 'spectral-latin-500-italic'],
  ['Spectral', '600', 'normal', 'spectral-latin-600-normal'], ['Spectral', '600', 'italic', 'spectral-latin-600-italic'],
  ['Barlow Condensed', '500', 'normal', 'barlow-condensed-latin-500-normal'], ['Barlow Condensed', '600', 'normal', 'barlow-condensed-latin-600-normal'], ['Barlow Condensed', '700', 'normal', 'barlow-condensed-latin-700-normal'],
];
export const fontes = Promise.all(F.map(async ([fam, weight, style, arq]) => {
  const f = new FontFace(fam, `url(${staticFile(`fontes/${arq}.woff2`)}) format('woff2')`, {weight, style, display: 'block'});
  await f.load(); document.fonts.add(f);
}));

let ctx: CanvasRenderingContext2D | null = null;
export const largura = (texto: string, fonte: string) => { ctx ??= document.createElement('canvas').getContext('2d')!; ctx.font = fonte; return ctx.measureText(texto).width; };
// quebra equilibrada: o menor bloco que mantém o mesmo número de linhas
export function quebra(pal: string[], fonte: string, max: number): {linha: number; x: number; w: number}[] & {linhas: number; larg: number[]} {
  const w = pal.map((p) => largura(p, fonte)), esp = largura(' ', fonte);
  const faz = (m: number) => { const L: number[][] = [[]]; let x = 0; w.forEach((wi, i) => { const a = L[L.length - 1]; if (a.length && x + esp + wi > m) { L.push([i]); x = wi; } else { x += (a.length ? esp : 0) + wi; a.push(i); } }); return L; };
  const n = faz(max).length; let a = Math.max(...w, 1), b = max; for (let k = 0; k < 18; k++) { const m = (a + b) / 2; if (faz(m).length <= n) b = m; else a = m; }
  const L = faz(b), R: any = []; const larg: number[] = [];
  L.forEach((ids, l) => { let x = 0; ids.forEach((i) => { R[i] = {linha: l, x, w: w[i]}; x += w[i] + esp; }); larg[l] = x - esp; });
  R.linhas = L.length; R.larg = larg; return R;
}
