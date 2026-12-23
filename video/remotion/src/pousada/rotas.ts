// Onde fica cada coisa na pousada e por onde se anda: pontos de cada cômodo, ligações sem móvel no meio e o caminho mais curto entre dois pontos.
import {PISO2} from './casarao';
import {V3} from './obra';
import {Andar, degrau, ESC, Pisada, Plano} from './passada';
export type Comodo = 'SALAO' | 'SAGUAO' | 'COZINHA' | 'DEPOSITO' | 'CORREDOR' | 'QUARTO AZUL' | 'QUARTO ROXO';
/** x, z, para onde a pessoa olha quando para ali (0 = para a câmera da frente, +z) */
type No = [number, number, number]; const HP = Math.PI / 2, PI = Math.PI;
export const NOS: Record<string, No> = {
  'SALAO.porta': [-4.6, 1, -HP], 'SALAO.s1': [-5.2, 1.7, -HP], 'SALAO.s2': [-5.25, -0.6, -HP], 'SALAO.sofa': [-6.35, -1.45, 2.36], 'SALAO.lareira': [-7.5, -2.35, PI], 'SALAO.poltrona': [-8.65, -1.5, -2.3], 'SALAO.estante': [-9.95, -1.5, -HP], 'SALAO.s3': [-9.7, 0.7, HP], 'SALAO.vaso': [-9.85, 2.9, -0.85], 'SALAO.s4': [-7.4, 2.75, PI], 'SALAO.janela': [-6, 3.2, 0], 'SALAO.meio': [-7.5, -1.1, 0],
  'SAGUAO.portaO': [-3.4, 1, HP], 'SAGUAO.portaL': [3.4, 0, -HP], 'SAGUAO.m1': [-1, 0.6, 0], 'SAGUAO.m2': [1.2, 0, 0], 'SAGUAO.b1': [3.1, -1.5, PI], 'SAGUAO.base': [3.15, -3.15, -HP], 'SAGUAO.balcao': [2.5, 0.35, 0], 'SAGUAO.b2': [1.2, 2.3, HP], 'SAGUAO.atras': [2.6, 2.15, PI], 'SAGUAO.frente': [0, 3.3, 0], 'SAGUAO.vaso': [-2.95, 2.85, -0.8], 'SAGUAO.relogio': [-2.85, -2.25, -HP], 'SAGUAO.vaso2': [2.9, 2.95, 0.9],
  'COZINHA.porta': [4.6, 0, HP], 'COZINHA.k1': [5.4, -1.5, HP], 'COZINHA.bancada': [5.75, -2.8, PI], 'COZINHA.pia': [7.5, -2.8, PI], 'COZINHA.geladeira': [10.2, -2.75, PI], 'COZINHA.k4': [9.9, -0.9, 0], 'COZINHA.k2': [5.4, 1.4, HP], 'COZINHA.mesa': [7.6, 1.15, PI], 'COZINHA.k3': [9.7, 1.3, HP], 'COZINHA.fundos': [10.6, 0.8, HP], 'COZINHA.vaso': [9.85, 2.9, 0.85],
  'DEPOSITO.fora': [11.7, 0.8, HP], 'DEPOSITO.deque': [13, 0.8, HP], 'DEPOSITO.porta': [14.4, 0.8, HP], 'DEPOSITO.meio': [16, 0.6, HP], 'DEPOSITO.sacos': [17.75, -0.9, HP], 'DEPOSITO.prateleira': [16.2, -1.35, PI], 'DEPOSITO.lenha': [17.75, 2.1, HP], 'DEPOSITO.poco': [15.7, 1.6, 0],
  'CORREDOR.topo': [-2.75, -2.75, 0], 'CORREDOR.c1': [-2.9, 0, 0], 'CORREDOR.azul': [-3.45, 0, -HP], 'CORREDOR.quadro': [-3.1, 1.85, -HP], 'CORREDOR.c2': [-2.8, 2.85, HP], 'CORREDOR.c3': [0.6, 3.1, HP], 'CORREDOR.roxo': [3.45, 3.05, HP], 'CORREDOR.parapeito': [-2.3, 0.7, HP], 'CORREDOR.vista': [0.8, 2.75, PI],
  'QUARTO AZUL.porta': [-4.6, 0, -HP], 'QUARTO AZUL.tapete': [-6.9, 0.1, 0], 'QUARTO AZUL.armario': [-5.75, -2.7, PI], 'QUARTO AZUL.cama': [-8.35, -2.1, -HP], 'QUARTO AZUL.janela': [-10.3, 0, -HP],
  'QUARTO ROXO.porta': [4.6, 3.05, HP], 'QUARTO ROXO.r1': [5.7, 2.1, HP], 'QUARTO ROXO.r2': [5.4, -0.8, PI], 'QUARTO ROXO.armario': [5.85, -2.7, PI], 'QUARTO ROXO.r3': [9.2, 1.7, PI], 'QUARTO ROXO.r4': [9.5, -0.6, PI], 'QUARTO ROXO.cama': [8.35, -2.2, HP], 'QUARTO ROXO.gaveta': [8.1, -2.85, 2.7], 'QUARTO ROXO.tapete': [7.3, 1.4, PI],
};
const LIGA: [string, string][] = [];
const linha = (s: string) => s.split(';').forEach((l) => { const p = l.trim().split(/\s*-\s*/); for (let i = 1; i < p.length; i++) LIGA.push([p[i - 1], p[i]]); });
const em = (c: Comodo, s: string) => linha(s.replace(/[A-Za-z]\w*/g, (x) => `${c}.${x}`));
em('SALAO', 'porta-s1-s4-vaso-s3-estante-poltrona-lareira-sofa-s2-porta; s1-s2; s4-janela-s1; poltrona-meio-sofa; meio-lareira'); em('SAGUAO', 'portaO-m1-m2-portaL-b1-base; m2-b1; m2-balcao-portaL; m2-b2-atras-vaso2; b2-frente-vaso-portaO; m1-frente; m1-relogio-portaO; m1-b2');
em('COZINHA', 'porta-k1-bancada-pia-geladeira-k4-k3-fundos-k4; porta-k2-mesa-k3-vaso; k1-pia'); em('DEPOSITO', 'fora-deque-porta-meio-sacos; meio-prateleira-porta; meio-lenha; porta-poco-meio'); em('CORREDOR', 'topo-c1-azul; c1-c2-c3-roxo; c1-quadro-c2; c1-parapeito-c2; c3-vista-roxo');
em('QUARTO AZUL', 'porta-tapete-cama; porta-armario-tapete-janela'); em('QUARTO ROXO', 'porta-r1-r2-armario; r1-tapete-r3-r4-cama-gaveta; r1-r3');
linha('SALAO.porta-SAGUAO.portaO; SAGUAO.portaL-COZINHA.porta; COZINHA.fundos-DEPOSITO.fora; SAGUAO.base-CORREDOR.topo; CORREDOR.azul-QUARTO AZUL.porta; CORREDOR.roxo-QUARTO ROXO.porta');
for (const [a, b] of LIGA) for (const n of [a, b]) if (!NOS[n]) throw new Error(`ponto que não existe: ${n}`);
export const comodoDe = (n: string) => n.split('.')[0] as Comodo;
export const andarDe = (c: string) => (c === 'CORREDOR' || c.startsWith('QUARTO') ? PISO2 : 0);
/** pontos onde dá para procurar ou esconder alguma coisa */
export const MOVEIS: Record<Comodo, string[]> = {SALAO: ['sofa', 'poltrona', 'estante', 'vaso'], SAGUAO: ['vaso', 'atras', 'relogio', 'vaso2'], COZINHA: ['pia', 'bancada', 'geladeira', 'vaso'], DEPOSITO: ['sacos', 'prateleira', 'lenha'], CORREDOR: ['quadro', 'parapeito'], 'QUARTO AZUL': ['cama', 'armario', 'janela'], 'QUARTO ROXO': ['gaveta', 'armario', 'cama']};
const viz: Record<string, [string, number][]> = {}; for (const [a, b] of LIGA) { const esc = a === 'SAGUAO.base' && b === 'CORREDOR.topo', d = esc ? 6.5 : Math.hypot(NOS[a][0] - NOS[b][0], NOS[a][1] - NOS[b][1]); (viz[a] ??= []).push([b, d]); (viz[b] ??= []).push([a, d]); }
export const caminho = (a: string, b: string): string[] => {
  const D: Record<string, number> = {[a]: 0}, de: Record<string, string> = {}, F = new Set([a]); while (F.size) { let u = ''; for (const x of F) if (!u || D[x] < D[u]) u = x; F.delete(u); if (u === b) break; for (const [v, d] of viz[u] ?? []) if (D[u] + d < (D[v] ?? 1e9)) { D[v] = D[u] + d; de[v] = u; F.add(v); } }
  if (a !== b && !de[b]) throw new Error(`sem caminho de ${a} para ${b}`); const R = [b]; while (R[0] !== a) R.unshift(de[R[0]]); return R;
};
export type Modo = 'anda' | 'apressa' | 'furtivo' | 'corre';
const JEITO: Record<Modo, {passo: number; dt: number; tipo: 'anda' | 'corre'; pula: number; dtE: number; H: number; duty: number}> = {
  anda: {passo: 0.56, dt: 0.43, tipo: 'anda', pula: 1, dtE: 0.36, H: 0.955, duty: 0.62}, apressa: {passo: 0.66, dt: 0.34, tipo: 'anda', pula: 1, dtE: 0.27, H: 0.95, duty: 0.58}, furtivo: {passo: 0.46, dt: 0.56, tipo: 'anda', pula: 1, dtE: 0.5, H: 0.95, duty: 0.66}, corre: {passo: 0.8, dt: 0.185, tipo: 'corre', pula: 2, dtE: 0.19, H: 0.89, duty: 0.42},
};
/** pontos livres (x, z) podem substituir o nome de um ponto: 'SALAO@-7.1,0.4,1.57' */
export const ponto = (n: string): {p: V3; g: number; c: Comodo; no?: string} => { const [c, r] = n.split('@'); if (r) { const [x, z, g] = r.split(',').map(Number); return {p: [x, andarDe(c), z], g: g ?? 0, c: c as Comodo}; } const q = NOS[n]; if (!q) throw new Error(`ponto que não existe: ${n}`); return {p: [q[0], andarDe(comodoDe(n)), q[1]], g: q[2], c: comodoDe(n), no: n}; };
const perto = (c: Comodo, x: number, z: number) => Object.keys(NOS).filter((n) => comodoDe(n) === c && viz[n]).sort((a, b) => Math.hypot(NOS[a][0] - x, NOS[a][1] - z) - Math.hypot(NOS[b][0] - x, NOS[b][1] - z))[0];
/** monta as pisadas de A até B; `lado` afasta quem anda em grupo do meio do caminho; começa e termina com os dois pés juntos */
export const trajeto = (de: string, para: string, modo: Modo, alt: number, lado = 0, reto = false): {pl: Plano; dur: number} => {
  const J = JEITO[modo], A = ponto(de), B = ponto(para), k = 0.55 + 0.45 * alt; const a = A.no ?? perto(A.c, A.p[0], A.p[2]), b = B.no ?? perto(B.c, B.p[0], B.p[2]); let N = reto || (A.c === B.c && !A.no && !B.no && Math.hypot(A.p[0] - B.p[0], A.p[2] - B.p[2]) < 2.2) ? [] : caminho(a, b);
  const xz = (n: string): [number, number] => [NOS[n][0], NOS[n][1]]; if (N.length > 1 && !A.no) { const [p, q] = [xz(N[0]), xz(N[1])]; if (Math.hypot(A.p[0] - q[0], A.p[2] - q[1]) < Math.hypot(p[0] - q[0], p[1] - q[1])) N = N.slice(1); }
  const P: Pisada[] = []; let t = 0; const poe = (c: V3, dt: number, H: number, tipo: Pisada['tipo']) => { if (P.length) t += dt; P.push({t, c, H, tipo}); }; const chao = (pts: [number, number][], y: number) => { const u = pts.filter((p, i) => !i || Math.hypot(p[0] - pts[i - 1][0], p[1] - pts[i - 1][1]) > 0.05); if (u.length < 2) return; const pl = new Plano(0).chao(u, y, J.passo * k, J.dt, J.tipo); const Q = pl.P, n = Q.length; Q.forEach((q, i) => { if (!i && P.length) return; const v = Q[Math.min(n - 1, i + 1)].c, w = Q[Math.max(0, i - 1)].c, l = Math.hypot(v[0] - w[0], v[2] - w[2]) || 1, f = lado * Math.min(1, i / 3, (n - 1 - i) / 3); poe([q.c[0] - ((v[2] - w[2]) / l) * f, q.c[1], q.c[2] + ((v[0] - w[0]) / l) * f], J.dt, q.H, q.tipo); }); };
  poe(A.p, 0, 0.965, J.tipo); poe([...A.p] as V3, J.dt * 0.6, J.tipo === 'anda' ? 0.965 : 0.93, J.tipo); let pts: [number, number][] = [[A.p[0], A.p[2]]], y = A.p[1];
  for (let i = 0; i < N.length; i++) { const n = N[i], ant = N[i - 1]; if ((ant === 'SAGUAO.base' && n === 'CORREDOR.topo') || (ant === 'CORREDOR.topo' && n === 'SAGUAO.base')) { const sobe = n === 'CORREDOR.topo', H = J.H, z = ESC.zc + Math.max(-0.25, Math.min(0.25, lado)); if (sobe) { chao([...pts.slice(0, -1), [3.12, z + 0.1]], y); for (let e = ESC.n - 2; e >= 1; e -= J.pula) poe(degrau(e, z), J.dtE, H, 'sobe'); pts = [[P[P.length - 1].c[0], P[P.length - 1].c[2]], [-1.85, z + 0.1], xz(n)]; y = PISO2; } else { chao([...pts, [-1.95, z + 0.05]], y); for (let e = J.pula; e <= ESC.n - 1; e += J.pula) poe(degrau(e, z), J.dtE, H, 'desce'); pts = [[P[P.length - 1].c[0], P[P.length - 1].c[2]], [3.2, z + 0.1], [3.15, -2.3]]; y = 0; } P[P.length - 1].c[1] = Math.max(0, P[P.length - 1].c[1]); continue; } if (i || !A.no) pts.push(xz(n)); }
  if (!B.no || !N.length) { if (N.length > 1 && B.no === undefined) { const u = pts[pts.length - 1], v = pts[pts.length - 2]; if (v && Math.hypot(B.p[0] - v[0], B.p[2] - v[1]) < Math.hypot(u[0] - v[0], u[1] - v[1])) pts.pop(); } pts.push([B.p[0], B.p[2]]); } chao(pts, y); const f = P[P.length - 1]; poe([...f.c] as V3, J.dt * 0.85, 0.965, 'anda'); return {pl: Object.assign(new Plano(0), {P, t}), dur: t};
};
export const andar = (pl: Plano, em0: number, alt: number, modo: Modo) => { pl.P.forEach((p) => { p.t += em0; }); return new Andar(pl, alt, JEITO[modo].duty, JEITO[modo].tipo === 'corre'); };
