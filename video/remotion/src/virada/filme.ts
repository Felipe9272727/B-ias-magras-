// Junta as cenas numa direção só (pura): usada pelo 3D, pelas telas por cima e pela lista de sons.
import {capas, CENAS} from './cenas';
import {Direcao} from './direcao';
import {ctx} from './pecas';
import {TL} from './tempo';
let pronta: Direcao | null = null;
export const dirige = () => { if (pronta) return pronta; const D = new Direcao(); for (const c of TL.cenas) { if (!CENAS[c.nome]) throw new Error(`cena sem encenação: ${c.nome}`); CENAS[c.nome](ctx(D, c.nome)); } D.enxuga(); capas(D); D.alinha(); D.amacia(); D.casa(); pronta = D; return D; };
