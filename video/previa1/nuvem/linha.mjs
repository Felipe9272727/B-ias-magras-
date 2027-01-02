// Do filme.json (formato do contrato) para a linha.json: tudo em segundos absolutos, que o vídeo (Remotion) e o som (som.py) leem igual.
// Uso: node nuvem/linha.mjs <filme.json> <saida linha.json> [capitulos separados por vírgula ou "todos"] [duracoes.json] [altura] [fps]
import fs from 'node:fs';
import {pathToFileURL} from 'node:url';

export const DEUSAS = ['gpt', 'gemini', 'claude'];
const SINONIMO = {chatgpt: 'gpt', gpt: 'gpt', caranguejo: 'gpt', 'krávi': 'gpt', kravi: 'gpt', gemini: 'gemini', pinguim: 'gemini', nivai: 'gemini', claude: 'claude', polvo: 'claude', octari: 'claude'};
export const deusa = (x) => SINONIMO[String(x ?? '').toLowerCase()] ?? null;
const palavras = (s) => (String(s ?? '').trim().match(/\S+/g) ?? []).length;
const leitura = (s, min = 1.9, max = 9) => Math.min(max, Math.max(min, 0.9 + 0.3 * palavras(s)));
const lista = (x) => (x == null ? [] : Array.isArray(x) ? x : [x]);
const semente = (s) => { let h = 2166136261; for (const c of String(s)) { h ^= c.charCodeAt(0); h = Math.imul(h, 16777619); } return (h >>> 0) / 4294967296; };

function passagem(x) {
  // "corte" | "fusao" | "fusao:1.2" | ["fusao", 1.2] | {tipo, seg}; vale para como o plano ENTRA
  let tipo = 'corte', seg;
  if (typeof x === 'string') { const [a, b] = x.split(/[:\s]+/); tipo = a; seg = b ? parseFloat(b) : undefined; }
  else if (Array.isArray(x)) { [tipo, seg] = x; }
  else if (x) { tipo = x.tipo ?? 'corte'; seg = x.seg ?? x.segundos ?? x.dur; }
  tipo = {'fusão': 'fusao', 'pálpebra': 'palpebra', 'movimento': 'varre'}[tipo] ?? tipo;
  const padrao = {corte: 0, fusao: 1.0, elipse: 3.2, escuro: 1.0, palpebra: 1.0, varre: 0.45};
  if (!(tipo in padrao)) { tipo = 'corte'; }
  return {tipo, seg: tipo === 'corte' ? 0 : +(seg ?? padrao[tipo])};
}

// quanto cada texto de tela precisa durar para dar tempo de ler (nunca menos que isso)
export function tempoDe(o) {
  switch (o.tipo) {
    case 'frase': {
      const a = palavras(o.antes), v = palavras(o.virou), escreve = o.antes ? 0.5 + 0.05 * a : 0;
      if (!o.virou) return escreve + Math.max(1.8, 0.3 * a + 0.7) + 0.5;
      const vira = o.vira != null ? o.vira - (o.ini ?? 0) : escreve + (o.antes ? Math.max(1.4, 0.28 * a) : 0);
      o._vira = vira;
      return vira + (o.antes ? 2.1 : 0.6) + Math.max(1.9, 0.9 + 0.28 * v) + 0.5;
    }
    case 'pensamento': case 'recado': return leitura(o.texto, 2.6, 14) + 0.9;
    case 'nome': return Math.max(3.4, leitura((o.nome ?? '') + ' ' + (o.papel ?? '')) + 0.8);
    case 'selo': return o.discreto ? 3.6 : leitura(o.texto, 2.0, 4.5) + 0.5;
    case 'olho_grande': return 2.6;
    case 'numero': return leitura(o.rotulo, 2.4, 5) + 1.0;
    case 'placar': return 4.6;
    case 'titulo': return 3.8;
    case 'seculo': return 3.6;
    case 'tentativa': return o.discreto ? 3.0 : 3.4;
    case 'chance': return 4.0;
    case 'dupla': return 2.6;
    case 'ano_volta': return 3.2;
    default: return 3;
  }
}

// Som discreto das telas desenhadas, feito só de gravações da natureza (areia, concha, alga): a tela pertence ao mundo dos bichos.
const SEC = JSON.parse(fs.readFileSync(new URL('../dados/seculos.json', import.meta.url), 'utf8')), CORPOS = JSON.parse(fs.readFileSync(new URL('../dados/corpos.json', import.meta.url), 'utf8')), k2 = (n, m) => String((n % m) + 1).padStart(2, '0');
function sonsDeTela(planos, sobre) {
  const S = [], poe = (arq, t, vol_db, plano) => S.push({arq: arq + '.wav', t, ate: t + 3, dur: null, vol_db, laco: false, plano, tela: true});
  for (const o of sobre) {
    if (o.mudo) continue;
    if (o.tipo === 'selo') poe('areia_baque_' + k2(Math.round(o.t), 4), o.t + 0.06, -8, o.plano);
    if (o.tipo === 'frase' && o.antes && o.virou) { poe('areia_cai_' + k2(Math.round(o.t), 7), o.t + o._vira + 0.16, -11, o.plano); poe('areia_cai_' + k2(Math.round(o.t) + 3, 7), o.t + o._vira + 0.5, -15, o.plano); }
    if (o.tipo === 'recado') { poe('alga_seca_02', o.t + 0.2, -17, o.plano); poe('alga_seca_08', o.t + 1.12, -13, o.plano); }
    if (o.tipo === 'tentativa' && !o.discreto) { poe('casca_raspa_03', o.t + 0.36, -6, o.plano); poe('areia_baque_02', o.t + 0.42, -14, o.plano); }
    if (o.tipo === 'seculo') DEUSAS.forEach((d, i) => poe('alga_aperta_' + k2(i * 2 + 1, 7), o.t + 1.05 + i * 0.2 + (o.olhos[d] ? 0.1 : 0.45), o.olhos[d] ? -17 : -12, o.plano));
    if (o.tipo === 'chance') { poe('casca_bate_02', o.t + 0.95, -15, o.plano); poe('casca_bate_05', o.t + 1.23, -15, o.plano); poe('casca_estalo_04', o.t + 1.6, -12, o.plano); }
    if (o.tipo === 'ano_volta') poe('areia_puxa_06', o.t + 0.5, -9, o.plano);
    if (o.tipo === 'nome' && o.marca !== null) poe('areia_puxa_' + k2(Math.round(o.t), 10), o.t + 0.1, -15, o.plano);
  }
  for (const p of planos) {
    const f = p.fonte; if (f.tipo !== 'tela' || f.mudo) continue;
    if (f.tela === 'mapa' && f.dono) for (const e of f.eventos ?? []) e.regioes.forEach((r, n) => { if (e.tipo !== 'pisca') poe(e.tipo === 'apaga' ? 'areia_cai_' + k2(r, 7) : 'pata_areia_' + k2(r * 5, 11), p.ini + e.ini + n * (e.passo ?? 0.25) + 0.1, e.tipo === 'apaga' ? -10 : -14, p.id); });
    if (f.tela === 'corpo') { const t0 = p.ini + (f.vira ?? 0.75), b = f.bicho; for (let i = 0; i < 7; i++) poe(b === 'caranguejo' ? 'casca_estalo_' + k2(i * 3, 8) : b === 'pinguim' ? 'alga_seca_' + k2(i * 2, 9) : i % 2 ? 'agua_bolha_' + k2(i, 6) : 'pata_molhada_' + k2(i, 5), t0 + 0.02 + i * 0.155, (i === 0 ? -7 : -10) - i * 0.6, p.id); poe(b === 'polvo' ? 'agua_pinga_03' : 'areia_baque_01', t0 + 1.25, -13, p.id); }
    if (f.tela === 'escada' && f.antes) DEUSAS.forEach((d, i) => { if (f.antes[d] !== f.niveis[d]) poe(f.niveis[d] > f.antes[d] ? 'casca_bate_02' : 'areia_baque_03', p.ini + (f.muda ?? 1.3) + 0.9, -9, p.id); });
    if (f.tela === 'painel' && f.acende) DEUSAS.forEach((d, i) => { for (const x of Object.values(f.acende[d] ?? {})) if (x > 0) poe('casca_bate_' + k2(i * 2, 5), p.ini + x, -12, p.id); });
    for (const b of lista(f.barras)) { const um = f.barras.length === 1; for (let i = 0; i < (um ? b.valor : 1); i++) poe('casca_bate_' + k2(i * 2, 5), p.ini + (b.ini ?? 0.5) + i * 0.13 + 0.08, um ? -15 : -13, p.id); }
    if (f.tela === 'mapa' && !f.dono && f.de != null) { const a = SEC[f.de].mapa, b = SEC[f.seculo ?? 0].mapa, n = [...a].filter((c, i) => c !== b[i]).length, passo = n > 1 ? Math.min(0.32, (f.muda_seg ?? 3) / n) : 0; for (let i = 0; i < n; i++) poe('pata_areia_' + k2(i * 5, 11), p.ini + (f.muda ?? 1.2) + i * passo + 0.1, -15, p.id); }
    if (f.tela === 'balanca') { const q = [f.esq, f.dir].map((l) => l ?? {}), nu = q.reduce((s, l) => s + (l.uniao ?? 0), 0), n = nu + q.reduce((s, l) => s + (l.inteligencia ?? 0), 0); for (let i = 0; i < n; i++) poe('casca_bate_' + k2(i * 2, 5), p.ini + (i < nu || f.inteligencia_ini == null ? (f.pesos_ini ?? 0.7) + i * (f.passo ?? 0.085) + (i >= nu ? f.pausa ?? 0.9 : 0) : f.inteligencia_ini + (i - nu) * (f.passo ?? 0.085)) + 0.34, i < nu ? -12 : -16, p.id); }
  }
  return S;
}

const FUNDO = {seculo: [0.42, 0.72], ano_volta: [0.6, 0.58], olho_grande: [0.85, 0.74], frase: [0.9, 0.62], pensamento: [0.7, 0.52], recado: [0.45, 0.42], numero: [0.5, 0.45], placar: [0.55, 0.5], titulo: [0.12, 0.4]};

export function monta(filme, op = {}) {
  const fps = op.fps ?? filme.fps ?? 30, durs = op.duracoes ?? {}, avisos = [], planos = [], falas = [], sons = [], musicas = [], silencios = [], sobre = [], fundo = [];
  const arq = {imagens: new Set(), videos: new Set(), voz: new Set(), sons: new Set(), musica: new Set(), corpos: new Set()};
  const quero = op.capitulos?.length ? new Set(op.capitulos.map(String)) : null;
  const caps = filme.capitulos.filter((c) => !quero || quero.has(String(c.id)));
  if (!caps.length) throw new Error('nenhum capítulo escolhido existe no filme.json');
  const vistos = new Set(); let t = 0; const capT = [];
  for (const c of caps) {
    const c0 = t;
    for (const [i, p] of c.planos.entries()) {
      if (vistos.has(p.id)) avisos.push(`id repetido: ${p.id}`);
      vistos.add(p.id);
      // falas: "ini" é opcional; sem ele, uma vem depois da outra com um respiro
      let cur = p.respiro ?? 0.5; const fs_ = [];
      for (const f of lista(p.falas)) {
        const d = durs[f.arq] ?? f.dur ?? null, ini = f.ini ?? cur; cur = ini + (d ?? 3) + 0.35;
        fs_.push({arq: f.arq, ini, dur: d, quem: f.quem ?? 'N', eco: !!f.eco, vol_db: f.vol_db ?? 0, etiqueta: f.etiqueta ?? null});
        if (d == null) avisos.push(`${p.id}: fala ${f.arq} sem duração conhecida`);
      }
      const fimFala = Math.max(0, ...fs_.map((f) => f.ini + (f.dur ?? 3)));
      let dur = p.dur; if (!(dur > 0)) { dur = +(fimFala + 0.7).toFixed(3) || 4; }
      const ps = passagem(p.passagem), fonte = {...p.fonte}; if (fonte.tipo === 'tela') fonte.tela = fonte.tela ?? fonte.nome ?? fonte.arq;
      const q0 = Math.round(t * fps), q1 = Math.round((t + dur) * fps);
      const P = {id: p.id, cap: c.id, ini: q0 / fps, fim: q1 / fps, q0, q1, cauda: 0, estado: p.estado ?? 'pronto', chave: p.chave ?? null, fonte, camera: p.camera ?? null, curva: p.curva ?? 'suave', profundidade: p.profundidade ?? 1,
        passagem: ps, ar: p.ar ?? null, luz: p.luz ?? null, mao: p.mao ?? 0, acaso: semente(p.id), ano: p.ano ?? null, lado: p.lado ?? null, canto: p.canto ?? null};
      if (planos.length && ps.seg > 0) { const a = planos[planos.length - 1]; a.cauda = Math.min(ps.tipo === 'fusao' || ps.tipo === 'elipse' ? ps.seg : ps.seg / 2, Math.max(0.1, dur)); if (ps.seg > dur) avisos.push(`${p.id}: a passagem (${ps.seg} s) é maior que o plano`); }
      if (!planos.length && ps.tipo !== 'escuro' && ps.tipo !== 'palpebra') P.passagem = {tipo: 'corte', seg: 0};
      if (fonte.tipo === 'imagem') arq.imagens.add(fonte.arq); else if (fonte.tipo === 'video') arq.videos.add(fonte.arq); else if (fonte.tipo === 'tela') { if (fonte.fundo) arq.imagens.add(fonte.fundo); if (fonte.tela === 'escada') arq.imagens.add('L_paredao.jpg'); if (fonte.tela === 'corpo') { const r = CORPOS.pares[`${fonte.de}>${fonte.para}`]; if (!r) throw new Error(`${p.id}: não conheço a mudança de corpo ${fonte.de} > ${fonte.para}`); for (const x of [r.a, r.b]) { arq.imagens.add(CORPOS.fotos[x].arq); arq.corpos.add(CORPOS.fotos[x].arq); } } } else avisos.push(`${p.id}: fonte sem tipo conhecido (${fonte.tipo})`);
      planos.push(P);
      for (const f of fs_) { falas.push({...f, t: P.ini + f.ini, plano: p.id}); arq.voz.add(f.arq); }
      for (const s of lista(p.sons)) { sons.push({arq: s.arq, t: P.ini + (s.ini ?? 0), ate: s.dur ? P.ini + (s.ini ?? 0) + s.dur : P.fim, dur: s.dur ?? null, vol_db: s.vol_db ?? -20, laco: s.laco ?? null, plano: p.id}); arq.sons.add(s.arq); }
      if (p.silencio) { const z = p.silencio === true ? {ini: 0, dur} : p.silencio; silencios.push([P.ini + (z.ini ?? 0), P.ini + (z.ini ?? 0) + (z.dur ?? dur - (z.ini ?? 0)), z.so ?? 'tudo']); }
      for (const o0 of lista(p.sobre)) {
        const o = {...o0}; if (o.tipo === 'número') o.tipo = 'numero'; if (o.tipo === 'título') o.tipo = 'titulo';
        o.deusa = deusa(o.deusa) ?? o.deusa; o.de = o.tipo === 'recado' ? deusa(o.de) : o.de; o.para = o.tipo === 'recado' ? deusa(o.para) : o.para;
        if (o.tipo === 'olho' && o.grande) { o.tipo = 'olho_grande'; o.estados = (o.estados ?? [[0.3, !!o.aberto]]).map((e) => (Array.isArray(e) ? {t: e[0], aberto: !!e[1]} : e)); o.antes = o.antes ?? !o.estados[0].aberto; o.dur = Math.max(o.dur ?? 0, o.estados[o.estados.length - 1].t + 2.3); }
        if (o.tipo === 'olho' || o.tipo === 'ano') { sobre.push({...o, plano: p.id, t: P.ini, rel: o.ini ?? (o.tipo === 'olho' ? 0.5 : 0), fimP: P.fim, iP: planos.length - 1}); continue; }
        if (o.tipo === 'preto') { sobre.push({...o, plano: p.id, cap: c.id, t: P.ini + (o.ini ?? 0), dur: o.seg ?? o.dur ?? 0.5, iP: planos.length - 1}); continue; }
        if (!['frase', 'pensamento', 'recado', 'nome', 'selo', 'numero', 'placar', 'titulo', 'olho_grande', 'seculo', 'tentativa', 'chance', 'dupla', 'ano_volta'].includes(o.tipo)) { avisos.push(`${p.id}: tipo de sobre desconhecido: ${o.tipo}`); continue; }
        let ini = o.ini ?? 0.6; o.ini = ini; let min = tempoDe(o); if (o.exato) min = o.dur; let d = Math.max(o.dur ?? 0, min);
        if (o.dur && o.dur < min - 0.05) avisos.push(`${p.id}: ${o.tipo} pedia ${o.dur} s, precisa de ${min.toFixed(1)} s para dar tempo de ler`);
        if (ini + d > dur - 0.15) { const novo = Math.max(0.15, dur - 0.15 - d); if (novo < ini - 0.01 && o.vira == null && !o.preso) { avisos.push(`${p.id}: ${o.tipo} adiantado de ${ini.toFixed(1)} para ${novo.toFixed(1)} s, para não ser cortado`); ini = novo; } if (ini + d > dur + 0.02) avisos.push(`${p.id}: ${o.tipo} passa ${(ini + d - dur).toFixed(1)} s do fim do plano (continua por cima do seguinte)`); }
        sobre.push({...o, plano: p.id, cap: c.id, t: P.ini + ini, dur: d, iP: planos.length - 1});
      }
      t = q1 / fps;
    }
    capT.push({id: c.id, titulo: c.titulo, ini: c0, fim: t, ano_de: c.ano_de, ano_ate: c.ano_ate});
    for (const m of lista(c.musica)) { const x = typeof m === 'string' ? {arq: m} : m; musicas.push({arq: x.arq ?? x.faixa, t: c0 + (x.ini ?? 0), ate: x.fim != null ? c0 + x.fim : t, vol_db: x.vol_db ?? -17, pula: x.pula ?? 0, cap: c.id}); arq.musica.add(x.arq ?? x.faixa); }
  }
  // dois textos de centro de tela nunca se cruzam: o segundo espera o primeiro sair
  const centro = sobre.filter((o) => o.tipo in FUNDO).sort((a, b) => a.t - b.t);
  for (const o of centro) { const p = planos[o.iP], a = planos[o.iP - 1]; if (a?.fonte.tipo === 'tela' && p.passagem.seg > 0 && o.t < p.ini + p.passagem.seg * 0.8 && o.t >= p.ini) { const x = p.ini + p.passagem.seg * 0.8 - o.t; o.t += x; if (o._vira != null && o.vira != null) o._vira = Math.max(0.8, o._vira - x); } }   // número não entra em cima do mapa que ainda está saindo
  for (let i = 1; i < centro.length; i++) { const a = centro[i - 1], b = centro[i], x = a.t + a.dur - 0.25 - b.t; if (x > 0) { avisos.push(`${b.plano}: ${b.tipo} esperou ${x.toFixed(1)} s para não cair por cima de ${a.tipo} (${a.plano})`); b.t += x; if (b._vira != null && b.vira != null) b._vira = Math.max(0.8, b._vira - x); } }
  for (const o of centro) { const fu = FUNDO[o.tipo]; if (o.fundo !== false) fundo.push({a: o.t, b: o.t + o.dur, desfoque: o.desfoque ?? fu[0], escuro: o.escuro ?? fu[1], pensa: o.tipo === 'pensamento' ? 1 : 0}); }
  // QUEM FALA: toda voz que não é a do narrador ganha etiqueta; fala colada da mesma boca vira uma etiqueta só; com a frase na tela, a etiqueta dura o que a frase durar
  const quem = [];
  for (const f of [...falas].sort((a, b) => a.t - b.t)) { if (!f.etiqueta) continue; const e = f.etiqueta, ini = Math.max(0, f.t - 0.12), fim = f.t + (f.dur ?? 3) + 0.3, u = quem[quem.length - 1]; if (u && u.nome === e.nome && u.faz === e.faz && ini - u.fim < 0.9) u.fim = fim; else quem.push({ini, fim, de: e.de, nome: e.nome, faz: e.faz, tipo: e.tipo}); }
  for (const o of sobre) {
    if (o.tipo === 'pensamento') { const q = quem.find((x) => (x.tipo === 'P' || x.tipo === 'S') && x.ini < o.t + o.dur && x.fim > o.t - 0.4); if (q) { o.semnome = true; const prox = quem.find((x) => x.ini > q.ini), ate = Math.min(o.t + o.dur, prox ? prox.ini - 0.1 : 1e9); q.ini = Math.min(q.ini, Math.max(o.t, quem[quem.indexOf(q) - 1]?.fim ?? 0)); q.fim = Math.max(q.fim, ate); } }
    if (o.tipo === 'frase') { if (o.antes && quem.some((x) => x.tipo === 'E' && x.ini < o.t + 1.2 && x.fim > o.t)) o.rotulo = ''; const tv = o.t + (o._vira ?? 1e9); if (o.virou && !o.conserta && quem.some((x) => x.tipo === 'V' && x.ini < tv + 1.5 && x.fim > tv - 0.3)) o.rotulo_virou = ''; }
  }
  for (const o of sobre.filter((x) => x.tipo === 'nome')) for (const q of quem) {   // o nome do bicho sai da frente da etiqueta (as duas moram embaixo, à esquerda)
    if (o.t >= q.fim || o.t + o.dur <= q.ini) continue; if (q.ini - o.t >= 2.5) o.dur = Math.max(2.5, q.ini - o.t + 0.2); else o.lado = 'direita'; }
  for (const o of sobre.filter((x) => x.tipo === 'tentativa')) for (const q of quem) if (o.t < q.fim && o.t + o.dur > q.ini) avisos.push(`${o.plano}: a tentativa ${o.n} cai junto da etiqueta de quem fala (${q.nome} ${q.faz})`);
  // OLHO: planos seguidos com a mesma deusa viram um olho só na tela, que abre e fecha no lugar
  const olhos = [], sabe = {};
  for (const o of sobre.filter((x) => x.tipo === 'olho' && x.fica)) {   // olho com tempo próprio: atravessa cortes
    const ini = o.t + o.rel, fim = Math.min(ini + o.fica, planos[planos.length - 1].fim), ocup = new Set(olhos.filter((z) => z.ini < fim + 0.3 && z.fim > ini - 0.3).map((z) => z.vaga)); let vaga = 0; while (ocup.has(vaga)) vaga++;
    const est = (o.estados ?? [[0.5, !!o.aberto]]).map((e) => ({t: ini + e[0], aberto: !!e[1]})); olhos.push({deusa: o.deusa, nome: o.nome ?? null, vaga, ini, fim, iP: -9, antes: o.antes ?? est[0].aberto, estados: est}); sabe[o.deusa] = est[est.length - 1].aberto;
  }
  for (const o of sobre.filter((x) => x.tipo === 'olho' && !x.fica)) {
    const vaga = sobre.filter((x) => x.tipo === 'olho' && x.iP === o.iP).indexOf(o); let s = olhos.find((z) => z.deusa === o.deusa && z.iP === o.iP - 1 && z.vaga === vaga && z.nome === (o.nome ?? null));
    const estado = {t: o.t + o.rel, aberto: !!o.aberto};
    if (s) { const u = s.estados[s.estados.length - 1]; if (u.aberto !== estado.aberto) s.estados.push(estado); s.fim = o.fimP; s.iP = o.iP; }
    else { const antes = sabe[o.deusa] ?? true; olhos.push({deusa: o.deusa, nome: o.nome ?? null, vaga, ini: o.t + Math.min(0.15, o.rel), fim: o.fimP, iP: o.iP, antes: o.antes ?? antes, estados: [estado]}); }
    sabe[o.deusa] = !!o.aberto;
  }
  const anos = [];
  for (const o of sobre.filter((x) => x.tipo === 'ano')) {
    const de = o.de ?? o.ano, ate = o.ate ?? o.ano, a = anos[anos.length - 1];
    if (o.fica) { const ini = o.t + o.rel, seg = o.dur ?? (Math.abs(ate - de) >= 50 ? 2.4 : 1.2); if (a && a.fim > ini) a.fim = ini; anos.push({ini, fim: ini + o.fica, iP: -9, passos: [{t: ini, v: de, seg: 0}, ...(ate !== de ? [{t: ini + 0.45, v: ate, seg}] : [])], grande: false}); continue; }
    if (a && a.iP === o.iP - 1) { const u = a.passos[a.passos.length - 1]; if (u.v !== de || de !== ate) a.passos.push({t: o.t + o.rel, v: ate, seg: o.dur ?? (Math.abs(ate - u.v) >= 50 ? 2.4 : 0.9)}); a.fim = o.fimP; a.iP = o.iP; }
    else anos.push({ini: o.t + Math.min(0.1, o.rel), fim: o.fimP, iP: o.iP, passos: [{t: o.t, v: de, seg: 0}, ...(ate !== de ? [{t: o.t + o.rel + 0.3, v: ate, seg: o.dur ?? 2.4}] : [])], grande: !!o.grande});
  }
  // ETIQUETA DO CANTO: ano (ou século) e os três olhinhos; contínua enquanto nada muda; nasce quando o cartão do século acaba; quem entra pelo preto ou pela pálpebra só nasce no meio dela, junto com a imagem
  const cantos = [];
  for (const p of planos) { if (!p.canto) continue; const k = JSON.stringify([p.canto.texto, p.canto.olhos]), u = cantos[cantos.length - 1], cartao = sobre.find((o) => o.tipo === 'seculo' && o.t >= p.ini - 0.01 && o.t < p.fim), ini = cartao ? cartao.t + cartao.dur - 0.06 : p.ini + (['escuro', 'palpebra'].includes(p.passagem.tipo) ? p.passagem.seg / 2 : 0); if (u && !cartao && u.k === k && Math.abs(u.fim - p.ini) < 1e-6) u.fim = p.fim; else { if (u && !cartao && Math.abs(u.fim - p.ini) < 1e-6) u.fim = ini > p.ini ? ini - 0.01 : ini; cantos.push({k, ini, fim: p.fim, texto: p.canto.texto, olhos: p.canto.olhos, ...(cartao ? {chega: 0.05} : {})}); } }
  // etiqueta RASCUNHO: contínua enquanto os planos seguidos forem rascunho
  const rascunhos = [];
  for (const p of planos) { if (p.estado !== 'rascunho') continue; const u = rascunhos[rascunhos.length - 1]; if (u && Math.abs(u[1] - p.ini) < 1e-6) u[1] = p.fim; else rascunhos.push([p.ini, p.fim]); }
  // tela de fundo das telas desenhadas: a última imagem que passou, fora de foco
  let ult = null; for (const p of planos) { if (p.fonte.tipo === 'imagem') ult = p.fonte.arq; else if (p.fonte.tipo === 'tela' && p.fonte.tela !== 'mapa' && !p.fonte.fundo && ult) p.fonte.fundo = ult; }
  // conferências de ritmo
  const selos = new Map(); for (const o of sobre) if (o.tipo === 'selo') { const k = o.texto.toUpperCase(); if (selos.has(k)) avisos.push(`selo repetido: "${o.texto}" em ${selos.get(k)} e ${o.plano}`); selos.set(k, o.plano); }
  const tent = sobre.filter((o) => o.tipo === 'tentativa').map((o) => o.n); if (tent.some((n, i) => i && n !== tent[i - 1] + 1)) avisos.push(`tentativas fora de ordem: ${tent}`);
  for (let i = 2; i < planos.length; i++) { const k = (p) => (p.fonte.tipo === 'tela' ? 'tela ' + p.fonte.tela : p.fonte.arq); if (k(planos[i]) === k(planos[i - 1]) && k(planos[i]) === k(planos[i - 2])) avisos.push(`três planos seguidos com a mesma tela: ${planos[i - 2].id} a ${planos[i].id} (${k(planos[i])})`); }
  falas.sort((a, b) => a.t - b.t); for (let i = 1; i < falas.length; i++) { const a = falas[i - 1]; if (a.dur && a.t + a.dur > falas[i].t + 0.05) avisos.push(`fala por cima de fala: ${a.arq} e ${falas[i].arq} (${(a.t + a.dur - falas[i].t).toFixed(2)} s)`); }
  if (filme.sons_de_tela !== false) for (const x of sonsDeTela(planos, sobre)) { sons.push(x); arq.sons.add(x.arq); }
  const i0 = filme.capitulos.indexOf(caps[0]), pulaT = filme.capitulos.slice(0, i0).reduce((s, c) => s + c.planos.reduce((u, p) => u + p.dur, 0), 0), seguidos = caps.every((c, n) => filme.capitulos[i0 + n] === c);
  if (filme.trilha && !seguidos) avisos.push('capítulos fora de sequência: a trilha do SOM não serve, usei a reserva');
  const trilha = filme.trilha && seguidos ? {...filme.trilha, pula: pulaT} : null;   // trilha do SOM: um wav com a duração do filme; quando existe, toma o lugar dos sons e da música da reserva
  const ult_ = falas.filter((f) => f.t + (f.dur ?? 3) > planos[planos.length - 1].fim + 0.02); for (const f of ult_) avisos.push(`a fala ${f.arq} passa do fim do filme`);
  const falado = falas.reduce((s, f) => s + (f.dur ?? 0), 0);
  const total = planos[planos.length - 1].q1, esc = (op.altura ?? filme.altura ?? 1080) / 1080;
  return {fps, largura: Math.round(1920 * esc / 2) * 2, altura: Math.round(1080 * esc / 2) * 2, total, dur: total / fps, falado: +(falado / (total / fps)).toFixed(3), capitulos: capT, planos, olhos, anos, sobre: sobre.filter((o) => o.tipo !== 'olho' && o.tipo !== 'ano'), fundo, rascunhos, cantos, quem, fim: filme.fim ? passagem(filme.fim).seg || 1.2 : 0, falas, sons, musicas, silencios, trilha,
    arquivos: Object.fromEntries(Object.entries(arq).map(([k, v]) => [k, [...v]])), avisos};
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const [ent, sai, caps = 'todos', dj = '', alt = '', fps = ''] = process.argv.slice(2);
  const L = monta(JSON.parse(fs.readFileSync(ent, 'utf8')), {capitulos: caps === 'todos' || !caps ? null : caps.split(','), duracoes: dj && fs.existsSync(dj) ? JSON.parse(fs.readFileSync(dj, 'utf8')) : {}, altura: alt ? +alt : undefined, fps: fps ? +fps : undefined});
  fs.writeFileSync(sai, JSON.stringify(L));
  console.log(`${L.planos.length} planos, ${L.dur.toFixed(1)} s, ${L.total} quadros, fala em ${(L.falado * 100).toFixed(0)}% do tempo`);
  for (const a of L.avisos) console.log('  aviso:', a);
}
