// Fábrica de formas com o acabamento do canal: sombra chapada (lado esquerdo), luz (preenchimento deslocado),
// rim light do sol baixo (lado direito, a partir de `rim`) e contorno grosso. Ids únicos por prefixo.
import React from 'react';
import {escurece, RIM, TINTA} from './base';

export type OpForma = {
  sw?: number; // espessura do contorno
  sh?: string; // cor da sombra (padrão: 1 tom mais escuro)
  dx?: number; // largura da faixa de sombra (deslocamento da luz)
  dy?: number;
  rim?: number; // x a partir do qual aparece o rim light (sem: nenhum)
  rimCor?: string;
  rimW?: number;
  semTraco?: boolean;
  op?: number;
};

export const fabricaForma = (base: string) => {
  let n = 0;
  const nid = () => `${base}-${n++}`;
  const F = (d: string, fill: string, o: OpForma = {}) => {
    const id = nid();
    const dx = o.dx ?? 12;
    return (
      <g opacity={o.op}>
        <defs>
          <clipPath id={id}><path d={d} /></clipPath>
          {o.rim !== undefined && <clipPath id={id + 'r'}><rect x={o.rim} y={-4000} width={8000} height={8000} /></clipPath>}
        </defs>
        <path d={d} fill={o.sh ?? escurece(fill)} />
        <g clipPath={`url(#${id})`}>
          <path d={d} fill={fill} transform={`translate(${dx} ${o.dy ?? -3})`} />
          {o.rim !== undefined && (
            <g clipPath={`url(#${id}r)`}>
              <path d={d} fill="none" stroke={o.rimCor ?? RIM} strokeWidth={o.rimW ?? 12} opacity={0.8} />
            </g>
          )}
        </g>
        {!o.semTraco && <path d={d} fill="none" stroke={TINTA} strokeWidth={o.sw ?? 6} strokeLinejoin="round" strokeLinecap="round" />}
      </g>
    );
  };
  // retângulo arredondado como path
  const ret = (x: number, y: number, w: number, h: number, r = 8) =>
    `M${x + r} ${y} L${x + w - r} ${y} Q${x + w} ${y} ${x + w} ${y + r} L${x + w} ${y + h - r} Q${x + w} ${y + h} ${x + w - r} ${y + h} L${x + r} ${y + h} Q${x} ${y + h} ${x} ${y + h - r} L${x} ${y + r} Q${x} ${y} ${x + r} ${y} Z`;
  // elipse como path
  const eli = (cx: number, cy: number, rx: number, ry: number) =>
    `M${cx - rx} ${cy} A${rx} ${ry} 0 1 1 ${cx + rx} ${cy} A${rx} ${ry} 0 1 1 ${cx - rx} ${cy} Z`;
  return {F, nid, ret, eli};
};

// texto com contorno (Bangers/Poppins), legível em cima de qualquer fundo
export const TextoBorda: React.FC<{
  x: number; y: number; t: string; tam: number; cor?: string; borda?: string; bw?: number; fonte?: string; peso?: number; anc?: 'start' | 'middle' | 'end'; esp?: number; rot?: number;
}> = ({x, y, t, tam, cor = '#ffffff', borda = TINTA, bw, fonte = 'Bangers', peso = 400, anc = 'middle', esp = 1, rot = 0}) => (
  <g transform={rot ? `rotate(${rot} ${x} ${y})` : undefined} fontFamily={fonte} fontWeight={peso} fontSize={tam} textAnchor={anc} letterSpacing={esp}>
    <text x={x} y={y} fill={borda} stroke={borda} strokeWidth={bw ?? tam * 0.16} strokeLinejoin="round">{t}</text>
    <text x={x} y={y} fill={cor}>{t}</text>
  </g>
);
