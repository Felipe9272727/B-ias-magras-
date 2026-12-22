// Junta as cenas numa direção só (pura): usada pelo 3D, pelas telas por cima e pela lista de sons.
import {abertura, ctx, diretor, elenco} from './cenas1';
import {conversa1, conversa2, noite1, noite2} from './cenas2';
import {amigo, conversa3, conversa4, noite3, noite4} from './cenas3';
import {cartas, creditos, meianoite, mimo, noel, resultado} from './cenas4';
import {Direcao} from './direcao';

let pronta: Direcao | null = null;
export const dirige = () => { if (pronta) return pronta; const D = new Direcao(); const C: Record<string, (c: ReturnType<typeof ctx>) => void> = {abertura, diretor, elenco, noite1, conversa1, noite2, conversa2, amigo, noite3, conversa3, noite4, conversa4, meianoite, noel, mimo, resultado, cartas, creditos}; for (const n of Object.keys(C)) C[n](ctx(D, n)); D.alinha(); D.amacia(); pronta = D; return D; };
