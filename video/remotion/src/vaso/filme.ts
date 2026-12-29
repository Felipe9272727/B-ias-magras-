// Junta as cenas numa direção só (pura): usada pelo 3D e pelas telas por cima.
import {CENAS} from './cenas';
import {Direcao} from './direcao';
import {ctx} from './pecas';
import {TL} from './tempo';
let pronta: Direcao | null = null;
export const dirige = () => { if (pronta) return pronta; const D = new Direcao(); for (const c of TL.cenas) CENAS[c.nome](ctx(D, c.nome)); D.esquece(); D.enxuga(); D.alinha(); D.amacia(); D.esquece(); pronta = D; return D; };
