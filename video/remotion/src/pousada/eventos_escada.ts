// Pisadas do teste da escada, para o som cair no quadro certo.
import {ANDANCAS, DUR_E} from './escada';
const VE: Record<string, [number, number]> = {desce: [0, 5.5], espreita: [5.5, 9.6], sobe: [9.6, 14], persegue: [9.6, 14], dona: [14, 16], cozinheiro: [16, 18]};
const passos = Object.entries(ANDANCAS).flatMap(([n, A]) => A.P.filter((p) => p.t >= VE[n][0] && p.t < VE[n][1]).map((p) => ({t: p.t, x: p.c[0], tipo: p.tipo, quem: n, escada: p.tipo === 'desce' || p.tipo === 'sobe'}))).sort((a, b) => a.t - b.t);
console.log(JSON.stringify({DUR: DUR_E, FIM: DUR_E, passos}));
