// Overlays de "OS JOGOS DA INFÂNCIA" (camada de tela, fora da câmera): balão de fala (HQ, com nome), pensamento (nuvem
// "SÓ VOCÊ VÊ"), selo, meme, número-chave, segredo, indicador de narração, faixa de capítulo (lousa), rótulos de nome,
// placa do Inspetor ("ELIMINADA · motivo"), contador de piada recorrente, selo de inscrito ("ideia de @fulano") e moedas.
// Base: OverlaysPorao (copiado e adaptado; o arquivo do Porão não é editado). Nada de emoji: tudo desenhado.
import React from 'react';
import {Gif} from '@remotion/gif';
import {staticFile} from 'remotion';
import {ruido} from '../porao/estilo';
import {corJogo, nomeJogo, tintaSobre} from './elenco';
import {Inspetor} from './Inspetor';
import {RostoJogo} from './Jogador';
import {
  ALVO_MOEDAS, Caixa, clamp, estimaLinhas, FONTE_J, FONTE_TJ, lerp, MARGEM_J, MemeInfo, pop, prog, Pt, sobrepoe, TINTA_J, vidaOverlay, ZONA_CONTADOR, ZONA_PLACA,
} from './tiposJogos';

const TINTA = TINTA_J;
const FONTE = FONTE_J;
const FONTE_T = FONTE_TJ;

// ---------- posicionamento de balões ----------
// `duras` (HUD, contador, placa) são proibidas para a caixa inteira (com o nome que sobe ~52 px); `evitar` (selo, meme)
// só pesa. Se não couber perto da cabeça, vai para o lado ou fica menor (`escala`), nunca por trás do HUD.
export const CAB_BALAO = 52;
export type CaixaBalao = Caixa & {escala: number};
export const areaBalao = (c: Caixa): Caixa => ({left: c.left - 14, top: c.top - CAB_BALAO, width: c.width + 28, height: c.height + CAB_BALAO + 14});
export const caixaBalao = (anc: Pt | null, w: number, h: number, evitar: Caixa[], acima = 66, duras: Caixa[] = []): CaixaBalao => {
  const livre = (c: Caixa) => !duras.some((z) => sobrepoe(areaBalao(c), z));
  if (!anc) {
    for (const e of [1, 0.92, 0.85]) {
      const c = {left: 960 - (w * e) / 2, top: 1080 - 80 - h * e, width: w * e, height: h * e};
      if (livre(c)) return {...c, escala: e};
    }
    return {left: 960 - w / 2, top: 1080 - 80 - h, width: w, height: h, escala: 1};
  }
  const obs = [...duras, ...evitar];
  const cabeca: Caixa = {left: anc.x - 105, top: anc.y - 90, width: 210, height: 230};
  let melhor: CaixaBalao | null = null;
  let custoMin = Infinity;
  const ov = (a: Caixa, b: Caixa) => Math.max(0, Math.min(a.left + a.width, b.left + b.width) - Math.max(a.left, b.left)) * Math.max(0, Math.min(a.top + a.height, b.top + b.height) - Math.max(a.top, b.top));
  // R5: 1ª volta só posições livres; se não houver, a 2ª aceita encostar no que é fixo, pagando pela área coberta
  for (const duro of [true, false])
  for (const e of duro ? [1, 0.92, 0.85] : [0.85, 0.75]) {
    if (!duro && melhor) break;
    const W = Math.round(w * e);
    const H = Math.round(h * e);
    const topMin = 40 + CAB_BALAO;
    const topMax = 1080 - H - 40;
    const top0 = clamp(anc.y - acima * e - H, topMin, topMax);
    const l0 = clamp(anc.x - W * 0.4, 40, 1880 - W);
    const lefts = [l0, anc.x + 120, anc.x - 120 - W];
    const tops = [top0, anc.y - H / 2, anc.y - H * 0.8];
    for (const b of obs) {
      lefts.push(b.left + b.width + 18, b.left - 18 - W);
      tops.push(b.top + b.height + CAB_BALAO + 8, b.top - H - 18);
    }
    for (const t0 of tops)
      for (const l1 of lefts) {
        const c: Caixa = {left: clamp(l1, 40, 1880 - W), top: clamp(t0, topMin, topMax), width: W, height: H};
        if (duro && !livre(c)) continue;
        const area = areaBalao(c);
        const moles = evitar.filter((z) => sobrepoe(area, z)).length;
        const custo =
          (duro ? 0 : duras.reduce((a, z) => a + ov(area, z) * 8, 0)) +
          Math.abs(c.left - l0) + 2 * Math.abs(c.top - top0) + moles * 3000 + (sobrepoe(c, cabeca) ? 4000 : 0) + (1 - e) * 5000 + (c.top + H > anc.y - 12 ? 600 : 0);
        if (custo < custoMin) {
          custoMin = custo;
          melhor = {...c, escala: e};
        }
      }
  }
  if (melhor) return melhor;
  const W = Math.round(w * 0.85);
  const H = Math.round(h * 0.85);
  const baixo = duras.reduce((m, z) => Math.max(m, z.top + z.height), 0) + CAB_BALAO + 10;
  return {left: anc.x < 960 ? 1880 - W : 40, top: clamp(baixo, 40, 1080 - H - 40), width: W, height: H, escala: 0.85};
};

const medidasFala = (texto: string) => {
  const len = texto.length;
  // R3: letra do balão >= 4% da altura (44 px) mesmo no menor tamanho
  const fs = len <= 70 ? 56 : len <= 140 ? 52 : len <= 220 ? 48 : 46;
  const w = len <= 32 ? 760 : len <= 120 ? 1000 : 1150;
  const pad = 30;
  const linhas = estimaLinhas(texto, w - pad * 2 - 12, fs);
  const h = Math.round(linhas * fs * 1.3 + pad * 2 + 8);
  return {fs, w, h, pad};
};
export const tamanhoFala = (texto: string, pensa: boolean) => {
  const m = medidasFala(texto);
  return pensa ? {w: m.w + 40, h: m.h + 40} : {w: m.w, h: m.h};
};

// Texto inteiro desde o primeiro quadro; a palavra "da vez" ganha marca-texto.
export const TextoRitmo: React.FC<{texto: string; d: number; dur: number; marca?: (ativo: boolean) => React.CSSProperties}> = ({texto, d, dur, marca}) => {
  const palavras = texto.split(/\s+/).filter(Boolean);
  const total = palavras.reduce((s, p) => s + p.length + 1, 0);
  const pr = clamp((d - 4) / Math.max(8, dur * 0.9 - 4), 0, 1) * total;
  let acc = 0;
  let atual = -1;
  palavras.forEach((p, i) => {
    if (atual < 0 && pr < acc + p.length + 1) atual = i;
    acc += p.length + 1;
  });
  if (d < 4 || d >= dur - 4) atual = -1;
  return (
    <>
      {palavras.map((p, i) => (
        <React.Fragment key={i}>
          <span style={marca ? marca(i === atual) : undefined}>{p}</span>
          {i < palavras.length - 1 ? ' ' : null}
        </React.Fragment>
      ))}
    </>
  );
};
const marcaTexto = (cor: string) => (ativo: boolean): React.CSSProperties => (ativo ? {background: cor, boxShadow: `0 0 0 4px ${cor}`, borderRadius: 6} : {});

const Rabinho: React.FC<{base: Pt; tip: Pt; larg: number; fill: string; cor: string}> = ({base, tip, larg, fill, cor}) => {
  const ang = Math.atan2(tip.y - base.y, tip.x - base.x);
  const nx = -Math.sin(ang) * larg;
  const ny = Math.cos(ang) * larg;
  const a = {x: base.x + nx, y: base.y + ny};
  const b = {x: base.x - nx, y: base.y - ny};
  const curva = `M${a.x} ${a.y} Q${lerp(a.x, tip.x, 0.55) + nx * 0.25} ${lerp(a.y, tip.y, 0.55) + ny * 0.25} ${tip.x} ${tip.y} Q${lerp(b.x, tip.x, 0.45)} ${lerp(b.y, tip.y, 0.45)} ${b.x} ${b.y}`;
  return (
    <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', left: 0, top: 0, overflow: 'visible', pointerEvents: 'none'}}>
      <path d={curva} fill="none" stroke={TINTA} strokeWidth={14} strokeLinejoin="round" strokeLinecap="round" />
      <path d={curva} fill="none" stroke={cor} strokeWidth={6} strokeLinejoin="round" strokeLinecap="round" />
      <path d={`${curva} Z`} fill={fill} />
    </svg>
  );
};

const NomePlaca: React.FC<{ia: string; fs?: number}> = ({ia, fs = 46}) => {
  const cor = corJogo(ia);
  const tx = tintaSobre(cor);
  return (
    <div
      style={{
        background: cor, color: tx, fontFamily: FONTE_T, fontSize: fs, letterSpacing: 2, padding: '0 18px', border: `5px solid ${TINTA}`, borderRadius: 12,
        WebkitTextStroke: tx === '#ffffff' ? `2px ${TINTA}` : undefined, paintOrder: 'stroke fill', lineHeight: 1.15, boxShadow: '0 5px 0 rgba(0,0,0,0.45)', whiteSpace: 'nowrap',
      }}
    >
      {nomeJogo(ia)}
    </div>
  );
};

// ---------- FALA ----------
export const BalaoFala: React.FC<{ia: string; texto: string; d: number; dur: number; caixa: CaixaBalao; anc: Pt | null}> = ({ia, texto, d, dur, caixa, anc}) => {
  const m = medidasFala(texto);
  const escala = caixa.escala;
  const fs = m.fs * escala;
  const pad = m.pad * escala;
  const cor = corJogo(ia);
  const p = pop(d, 9, 5);
  const vida = vidaOverlay(d, dur, 2, 6);
  const {left, top, width: w, height: h} = caixa;
  const flutua = Math.sin(d / 14) * 3;
  const tailBaixo = !!anc && anc.y > top + h;
  const tailCima = !!anc && anc.y < top;
  const baseX = anc ? clamp(anc.x, left + 70, left + w - 70) : left + w / 2;
  const base = {x: baseX, y: tailBaixo ? top + h - 10 : top + 10};
  const tip = anc ? {x: lerp(baseX, anc.x, 0.88), y: tailBaixo ? Math.min(anc.y - 6, top + h + 150) : Math.max(anc.y + 6, top - 150)} : base;
  const sc = 0.35 + 0.65 * p;
  const borda = cor === '#e2e8f0' ? '#94a3b8' : cor;
  return (
    <div style={{position: 'absolute', inset: 0, opacity: vida, transform: `translateY(${flutua}px)`, transformOrigin: `${base.x}px ${base.y}px`}}>
      <div style={{position: 'absolute', inset: 0, transform: `scale(${sc})`, transformOrigin: `${base.x}px ${base.y}px`}}>
        <div
          style={{
            position: 'absolute', left, top, width: w, height: h, boxSizing: 'border-box', background: '#fffaf0', borderRadius: 30,
            border: `7px solid ${TINTA}`, boxShadow: `inset 0 0 0 6px ${borda}, 0 12px 0 rgba(0,0,0,0.35)`, padding: `${pad}px ${pad + 6}px`,
            display: 'flex', alignItems: 'center', justifyContent: 'center',
          }}
        >
          <div style={{fontFamily: FONTE, fontWeight: 600, fontSize: fs, lineHeight: 1.3, color: '#22140b', textAlign: 'center', width: '100%'}}>
            <TextoRitmo texto={texto} d={d} dur={dur} marca={marcaTexto(`${borda}55`)} />
          </div>
          <div style={{position: 'absolute', left: 22, top: -42, transform: 'rotate(-2.5deg)'}}>
            <NomePlaca ia={ia} />
          </div>
        </div>
        {tailBaixo || tailCima ? <Rabinho base={base} tip={tip} larg={26} fill="#fffaf0" cor={borda} /> : null}
      </div>
    </div>
  );
};

// ---------- PENSAMENTO (nuvem "SÓ VOCÊ VÊ") ----------
const nuvemBolhas = (w: number, h: number, r: number) => {
  const pts: {x: number; y: number; r: number}[] = [];
  const nx = Math.max(3, Math.round((w - 2 * r) / (r * 1.5)));
  const ny = Math.max(1, Math.round((h - 2 * r) / (r * 1.5)));
  for (let i = 0; i <= nx; i++) {
    const x = r + ((w - 2 * r) * i) / nx;
    pts.push({x, y: r, r: r * (0.9 + 0.25 * ruido(i))});
    pts.push({x, y: h - r, r: r * (0.9 + 0.25 * ruido(i + 40))});
  }
  for (let j = 1; j < ny; j++) {
    const y = r + ((h - 2 * r) * j) / ny;
    pts.push({x: r, y, r: r * (0.95 + 0.2 * ruido(j + 80))});
    pts.push({x: w - r, y, r: r * (0.95 + 0.2 * ruido(j + 120))});
  }
  return pts;
};

const OlhoMini: React.FC<{d: number}> = ({d}) => {
  const pisca = d % 60 < 3 ? 0.15 : 1;
  return (
    <svg width={40} height={26} viewBox="0 0 100 62" style={{overflow: 'visible', display: 'block'}}>
      <path d="M4 31 Q50 -14 96 31 Q50 76 4 31 Z" fill="#fff" stroke={TINTA} strokeWidth={8} transform={`translate(0 ${31 * (1 - pisca)}) scale(1 ${pisca})`} />
      {pisca > 0.5 ? <circle cx={50 + Math.sin(d / 14) * 10} cy={31} r={16} fill="#7c3aed" stroke={TINTA} strokeWidth={5} /> : null}
    </svg>
  );
};

export const BalaoPensa: React.FC<{ia: string; texto: string; d: number; dur: number; caixa: CaixaBalao; anc: Pt | null}> = ({ia, texto, d, dur, caixa, anc}) => {
  const escala = caixa.escala;
  const fs = medidasFala(texto).fs * escala;
  const cor = corJogo(ia);
  const p = pop(d, 10, 4.8);
  const vida = vidaOverlay(d, dur, 2, 6);
  const {left, top, width: w, height: h} = caixa;
  const R = 34 * Math.max(0.75, escala);
  const bolhas = nuvemBolhas(w, h, R);
  const resp = 1 + Math.sin(d / 12) * 0.012;
  const baseX = anc ? clamp(anc.x, left + 80, left + w - 80) : left + w / 2;
  const baseY = top + h - 6;
  const sc = 0.4 + 0.6 * p;
  return (
    <div style={{position: 'absolute', inset: 0, opacity: vida}}>
      {anc && anc.y > baseY
        ? [0.3, 0.58, 0.82].map((t, i) => {
            const ap = pop(d - 3 - i * 4, 10);
            const x = lerp(baseX, anc.x, t) + Math.sin(d / 9 + i) * 4;
            const y = lerp(baseY + 10, anc.y - 10, t);
            const r = [20, 14, 9][i];
            return <div key={i} style={{position: 'absolute', left: x - r, top: y - r, width: r * 2, height: r * 2, borderRadius: '50%', background: '#f3eeff', border: `5px solid ${TINTA}`, boxSizing: 'border-box', transform: `scale(${ap})`, boxShadow: `inset 0 0 0 3px ${cor}66`}} />;
          })
        : null}
      <div style={{position: 'absolute', left, top, width: w, height: h, transform: `scale(${sc * resp})`, transformOrigin: `${baseX - left}px ${h}px`}}>
        <svg width={w} height={h} viewBox={`0 0 ${w} ${h}`} style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}}>
          <g fill={TINTA}>
            {bolhas.map((b, i) => <circle key={i} cx={b.x} cy={b.y} r={b.r + 7} />)}
            <rect x={R} y={R} width={w - 2 * R} height={h - 2 * R} rx={10} />
          </g>
          <g fill="#ffffff">
            {bolhas.map((b, i) => <circle key={i} cx={b.x} cy={b.y} r={b.r} />)}
            <rect x={R * 0.6} y={R * 0.6} width={w - 1.2 * R} height={h - 1.2 * R} rx={20} />
          </g>
          <rect x={R} y={R} width={w - 2 * R} height={h - 2 * R} rx={24} fill="none" stroke="#7c3aed" strokeWidth={4} strokeDasharray="10 10" opacity={0.8} />
        </svg>
        <div style={{position: 'absolute', left: R + 8, top: R, width: w - 2 * R - 16, height: h - 2 * R, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
          <div style={{fontFamily: FONTE, fontWeight: 700, fontSize: fs, lineHeight: 1.3, color: '#1f1230', textAlign: 'center', width: '100%'}}>
            <TextoRitmo texto={texto} d={d} dur={dur} marca={marcaTexto('#c4b5fd88')} />
          </div>
        </div>
        <div style={{position: 'absolute', left: 30, top: -30, display: 'flex', gap: 8, alignItems: 'center', transform: 'rotate(-2deg)'}}>
          <NomePlaca ia={ia} fs={42} />
          <div style={{display: 'flex', alignItems: 'center', gap: 8, background: '#33204f', color: '#efe7ff', fontFamily: FONTE, fontWeight: 900, fontSize: 24, padding: '2px 14px', borderRadius: 14, border: `3px solid ${TINTA}`, whiteSpace: 'nowrap', letterSpacing: 1}}>
            <OlhoMini d={d} />
            SÓ VOCÊ VÊ
          </div>
        </div>
      </div>
    </div>
  );
};

// ---------- SELO ----------
export const Selo: React.FC<{texto: string; cor?: string; d: number; dur: number; caixa: Caixa}> = ({texto, cor = '#dc2626', d, dur, caixa: c}) => {
  const len = texto.length;
  // R5: a letra encolhe até caber numa linha só (nada de "A ÚLTIMA LEV")
  const fs = Math.min(len <= 12 ? 84 : len <= 20 ? 68 : len <= 30 ? 54 : 44, Math.floor((c.width - 20 - 74 - 2 * len) / (0.58 * len)));
  const p = pop(d, 12, 4);
  const vida = 1 - prog(d, dur - 6, dur);
  const brilho = ((d * 28) % 900) - 200;
  const tx = tintaSobre(cor.length === 7 ? cor : '#dc2626');
  return (
    <div style={{position: 'absolute', left: c.left, top: c.top, width: c.width, height: c.height, display: 'flex', alignItems: 'center', justifyContent: 'flex-end', pointerEvents: 'none'}}>
      <div
        data-chk="selo"
        style={{
          position: 'relative', transform: `scale(${p * vida}) rotate(${-5 - (1 - p) * 16 + Math.sin(d / 20) * 1.2}deg)`, transformOrigin: '50% 50%',
          background: cor, color: tx, fontFamily: FONTE_T, fontSize: fs, letterSpacing: 2, lineHeight: 1.05, padding: '10px 30px 6px',
          border: `7px solid ${TINTA}`, borderRadius: 16, boxShadow: `inset 0 0 0 5px rgba(255,255,255,0.75), 0 10px 0 rgba(0,0,0,0.45)`,
          WebkitTextStroke: tx === '#ffffff' ? `2.5px ${TINTA}` : undefined, paintOrder: 'stroke fill', overflow: 'hidden', textAlign: 'center', maxWidth: c.width - 20, whiteSpace: 'nowrap',
        }}
      >
        {texto}
        <div style={{position: 'absolute', top: -20, bottom: -20, left: brilho, width: 60, background: 'rgba(255,255,255,0.35)', transform: 'skewX(-20deg)'}} />
      </div>
    </div>
  );
};

// ---------- SELO DE INSCRITO ("ideia de @fulano") ----------
const Sino: React.FC<{d: number}> = ({d}) => (
  <svg width={46} height={46} viewBox="0 0 46 46" style={{display: 'block', transform: `rotate(${Math.sin(d / 2.5) * 14 * Math.max(0, 1 - d / 40)}deg)`, transformOrigin: '50% 10%'}}>
    <path d="M23 5 C13 5 10 14 10 22 L10 30 L5 36 L41 36 L36 30 L36 22 C36 14 33 5 23 5 Z" fill="#ffc93c" stroke={TINTA} strokeWidth={4} strokeLinejoin="round" />
    <circle cx={23} cy={40} r={4.5} fill="#ffc93c" stroke={TINTA} strokeWidth={3} />
    <path d="M15 16 Q17 11 22 10" stroke="#fff6d0" strokeWidth={3} fill="none" strokeLinecap="round" />
  </svg>
);
export const SeloInscrito: React.FC<{nome: string; texto?: string | null; d: number; dur: number; caixa: Caixa}> = ({nome, texto, d, dur, caixa: c}) => {
  const p = pop(d, 12, 4.2);
  const vida = 1 - prog(d, dur - 6, dur);
  const arroba = nome.startsWith('@') ? nome : `@${nome}`;
  const fs = clamp(Math.floor(560 / Math.max(8, arroba.length * 0.6)), 30, 50);
  const ini = arroba.replace('@', '').slice(0, 1).toUpperCase();
  const corAv = ['#ef4444', '#3c7ddc', '#4fb35a', '#a855f7', '#f97316'][Math.floor(ruido(arroba.length) * 5)];
  return (
    <div style={{position: 'absolute', left: c.left, top: c.top, width: c.width, height: c.height, display: 'flex', alignItems: 'center', justifyContent: 'flex-end', pointerEvents: 'none'}}>
      <div
        style={{
          transform: `translateX(${(1 - p) * 500}px) scale(${vida}) rotate(${-3 + Math.sin(d / 22)}deg)`, display: 'flex', alignItems: 'center', gap: 16,
          background: '#ffffff', border: `6px solid ${TINTA}`, borderRadius: 22, padding: '12px 22px 12px 14px', boxShadow: '0 10px 0 rgba(0,0,0,0.45)', maxWidth: c.width - 10,
        }}
      >
        <div style={{width: 86, height: 86, borderRadius: '50%', background: corAv, border: `5px solid ${TINTA}`, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: FONTE_T, fontSize: 56, color: '#fff', WebkitTextStroke: `2px ${TINTA}`, flex: 'none'}}>{ini}</div>
        <div style={{display: 'flex', flexDirection: 'column', gap: 2, minWidth: 0}}>
          <div style={{display: 'flex', alignItems: 'center', gap: 10}}>
            <div style={{background: '#dc2626', color: '#fff', fontFamily: FONTE, fontWeight: 900, fontSize: 22, padding: '2px 12px', borderRadius: 8, border: `3px solid ${TINTA}`, letterSpacing: 1}}>{(texto || 'IDEIA DE').toUpperCase()}</div>
            <Sino d={d} />
          </div>
          <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: fs, color: '#111', whiteSpace: 'nowrap', lineHeight: 1.15}}>{arroba}</div>
        </div>
      </div>
    </div>
  );
};

// ---------- MEME ----------
export const Meme: React.FC<{id: string; info?: MemeInfo | null; d: number; dur: number; caixa: Caixa}> = ({id, info, d, dur, caixa: c}) => {
  const file = info?.file || `${id}.gif`;
  const ar = (info?.width || 480) / Math.max(1, info?.height || 360);
  let w = c.width - 40;
  let h = w / ar;
  if (h > c.height - 50) {
    h = c.height - 50;
    w = h * ar;
  }
  w = Math.round(w);
  h = Math.round(h);
  const p = pop(d, 13, 4.5);
  const sai = prog(d, dur - 7, dur);
  const rot = 3 - (1 - p) * 14 + Math.sin(d / 18) * 0.8;
  return (
    <div style={{position: 'absolute', left: c.left, top: c.top, width: c.width, height: c.height, display: 'flex', alignItems: 'center', justifyContent: 'center', pointerEvents: 'none'}}>
      <div
        style={{
          position: 'relative', width: w + 28, height: h + 70, background: '#fdf6e3', border: `5px solid ${TINTA}`, borderRadius: 6, boxShadow: '0 18px 30px rgba(0,0,0,0.6)',
          transform: `translateX(${(1 - p) * 420 + sai * 500}px) rotate(${rot + sai * 12}deg) scale(${0.6 + 0.4 * p})`, opacity: 1 - sai,
        }}
      >
        <div style={{position: 'absolute', left: 12, top: 12, width: w, height: h, overflow: 'hidden', border: `3px solid ${TINTA}`, background: '#000'}}>
          <Gif src={staticFile(`gifs/${file}`)} width={w} height={h} fit="cover" style={{width: w, height: h}} />
        </div>
        <div style={{position: 'absolute', left: -26, top: -14, width: 110, height: 34, background: 'rgba(245,222,160,0.85)', transform: 'rotate(-32deg)', border: '2px solid rgba(80,60,30,0.4)'}} />
        <div style={{position: 'absolute', right: -26, top: -14, width: 110, height: 34, background: 'rgba(245,222,160,0.85)', transform: 'rotate(30deg)', border: '2px solid rgba(80,60,30,0.4)'}} />
      </div>
    </div>
  );
};

// ---------- NÚMERO-CHAVE ----------
export const Numero: React.FC<{texto: string; sub?: string | null; d: number; dur: number; cx?: number; cy?: number; fsMax?: number; largura?: number}> = ({texto, sub, d, dur, cx = 960, cy = 560, fsMax = 300, largura = 1500}) => {
  const p = pop(d, 10, 4);
  const vida = vidaOverlay(d, dur, 2, 7);
  const len = texto.length;
  const fs = Math.min(fsMax, len <= 3 ? 300 : len <= 6 ? 230 : len <= 10 ? 170 : 120, Math.floor(1700 / Math.max(1, len * 0.58))); // nunca estoura as bordas
  const treme = d < 14 ? (1 - d / 14) * 14 : 2;
  const tx = Math.sin(d * 2.3) * treme;
  const ty = Math.cos(d * 1.9) * treme;
  const onda = prog(d, 0, 18);
  return (
    <div style={{position: 'absolute', inset: 0, opacity: vida, pointerEvents: 'none'}}>
      <div style={{position: 'absolute', inset: 0, background: `radial-gradient(ellipse ${fs * 3.2}px ${fs * 1.9}px at ${cx}px ${cy}px, rgba(30,6,30,0.62), rgba(30,6,30,0.25) 60%, transparent 80%)`}} />
      <svg width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0}}>
        <circle cx={cx} cy={cy} r={120 + onda * 700} fill="none" stroke="#ffc93c" strokeWidth={24 * (1 - onda)} opacity={1 - onda} />
        {Array.from({length: 12}).map((_, i) => {
          const a = (i / 12) * Math.PI * 2 + 0.2;
          const r0 = 200 + onda * 260;
          const r1 = r0 + 90 * (1 - onda);
          return <line key={i} x1={cx + Math.cos(a) * r0} y1={cy + Math.sin(a) * r0 * 0.6} x2={cx + Math.cos(a) * r1} y2={cy + Math.sin(a) * r1 * 0.6} stroke="#fff1c4" strokeWidth={10 * (1 - onda)} strokeLinecap="round" />;
        })}
      </svg>
      <div style={{position: 'absolute', left: cx - 960, width: 1920, top: cy - fs * 0.62, display: 'flex', flexDirection: 'column', alignItems: 'center', transform: `translate(${tx}px, ${ty}px)`}}>
        <div data-chk="numero" style={{fontFamily: FONTE_T, fontSize: fs, lineHeight: 1, color: '#ffc93c', letterSpacing: 6, WebkitTextStroke: `${fs * 0.05}px ${TINTA}`, paintOrder: 'stroke fill', textShadow: `0 ${fs * 0.05}px 0 ${TINTA}, 0 0 60px rgba(255,180,60,0.6)`, transform: `scale(${2.4 - 1.4 * p})`}}>
          {texto}
        </div>
        {sub ? (
          <div data-chk="numero" style={{marginTop: 18, fontFamily: FONTE, fontWeight: 900, fontSize: 60, color: '#fff', WebkitTextStroke: `7px ${TINTA}`, paintOrder: 'stroke fill', opacity: prog(d, 6, 14), transform: `translateY(${(1 - prog(d, 6, 16)) * 40}px)`, textAlign: 'center', maxWidth: largura}}>
            {sub}
          </div>
        ) : null}
      </div>
    </div>
  );
};

// ---------- carimbo ----------
export const Carimbo: React.FC<{texto: string; d: number; cor?: string; fs?: number; rot?: number}> = ({texto, d, cor = '#c81e1e', fs = 64, rot = -9}) => {
  if (d < 0) return null;
  const p = pop(d, 9, 5);
  return (
    <div
      style={{
        display: 'inline-block', transform: `scale(${2.4 - 1.4 * p}) rotate(${rot}deg)`, opacity: Math.min(1, d / 3), color: cor, fontFamily: FONTE_T, fontSize: fs, letterSpacing: 3,
        padding: '2px 22px', border: `7px solid ${cor}`, borderRadius: 12, outline: `3px solid ${cor}`, outlineOffset: 5, lineHeight: 1.1, background: 'rgba(255,240,230,0.35)', whiteSpace: 'nowrap',
      }}
    >
      {texto}
    </div>
  );
};

// ---------- SEGREDO "SÓ VOCÊ VÊ" ----------
export const Segredo: React.FC<{texto: string; d: number; dur: number}> = ({texto, d, dur}) => {
  const len = texto.length;
  const fs = len <= 60 ? 50 : len <= 120 ? 42 : 36;
  const p = pop(d, 14, 4.5);
  const sai = prog(d, dur - 7, dur);
  return (
    <div style={{position: 'absolute', inset: 0, pointerEvents: 'none'}}>
      <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(ellipse at 50% 55%, rgba(40,0,40,0.25), rgba(20,0,20,0.6) 75%)', opacity: Math.min(1, d / 6) * (1 - sai)}} />
      <div style={{position: 'absolute', left: 960 - 520, top: 320, width: 1040, transform: `translateY(${(1 - p) * 500 + sai * 600}px) rotate(${-3 + (1 - p) * 8}deg)`, opacity: 1 - sai}}>
        <div data-chk="segredo" style={{position: 'relative', background: '#f3e6c4', border: `6px solid ${TINTA}`, borderRadius: 10, padding: '74px 60px 46px 150px', boxShadow: '0 22px 0 rgba(0,0,0,0.45)', minHeight: 200, backgroundImage: 'repeating-linear-gradient(0deg, transparent 0 46px, #9cc0e8 46px 49px)'}}>
          <div style={{position: 'absolute', left: 30, top: -44, width: 300, height: 50, background: '#e2cf9f', border: `6px solid ${TINTA}`, borderBottom: 'none', borderRadius: '14px 14px 0 0', fontFamily: FONTE, fontWeight: 800, fontSize: 20, color: '#6b4b2a', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
            CADERNO DO INSPETOR
          </div>
          <div style={{position: 'absolute', left: 40, top: 84}}>
            <svg width={80} height={50} viewBox="0 0 100 62" style={{overflow: 'visible'}}>
              <path d="M4 31 Q50 -14 96 31 Q50 76 4 31 Z" fill="#fff" stroke={TINTA} strokeWidth={6} />
              <circle cx={50 + Math.sin(d / 14) * 10} cy={31} r={15} fill="#c81e1e" stroke={TINTA} strokeWidth={4} />
              <circle cx={50 + Math.sin(d / 14) * 10} cy={31} r={6} fill={TINTA} />
            </svg>
          </div>
          <div style={{fontFamily: FONTE, fontWeight: 800, fontSize: fs, lineHeight: 1.28, color: '#2a1608'}}>{texto}</div>
          <div style={{position: 'absolute', right: 30, top: -40}}>
            <Carimbo texto="SÓ VOCÊ VÊ" d={d - 8} />
          </div>
        </div>
      </div>
    </div>
  );
};

// ---------- NARRAÇÃO (indicador discreto) ----------
export const Narra: React.FC<{d: number; dur: number}> = ({d, dur}) => {
  const vida = vidaOverlay(d, dur, 8, 8);
  return (
    <div style={{position: 'absolute', left: 26, bottom: 24, width: 92, height: 62, borderRadius: 14, background: 'rgba(47,79,63,0.88)', border: `4px solid ${TINTA}`, boxShadow: 'inset 0 0 0 3px #8a5530', display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 6, opacity: vida * 0.92}}>
      {[0, 1, 2, 3, 4].map((i) => {
        const h = 10 + 30 * Math.abs(Math.sin(d / (3 + i * 0.7) + i * 1.3));
        return <div key={i} style={{width: 8, height: h, borderRadius: 4, background: '#fff6e0', boxShadow: '0 0 8px rgba(255,240,200,0.7)'}} />;
      })}
    </div>
  );
};

// ---------- faixa de capítulo (lousa com moldura de madeira, logo abaixo do HUD) ----------
export const ZONA_CAPITULO_J: Caixa = {left: 200, top: 240, width: 1520, height: 280};
export const FaixaCapitulo: React.FC<{texto: string; rotulo: string; d: number; dur: number; top?: number}> = ({texto, rotulo, d, dur, top = 290}) => {
  if (d >= dur) return null;
  const p = pop(d, 12, 4.5);
  const sai = prog(d, dur - 10, dur);
  const fs = clamp(Math.floor(1340 / Math.max(6, texto.length * 0.54)), 40, 70);
  return (
    <div style={{position: 'absolute', left: MARGEM_J, right: MARGEM_J, top, display: 'flex', justifyContent: 'center', pointerEvents: 'none'}}>
      <div data-chk="capitulo" style={{transform: `translateY(${-(1 - p) * 360 - sai * 460}px) rotate(${-1.5 + Math.sin(d / 10) * 1.2}deg)`, display: 'flex', flexDirection: 'column', alignItems: 'center', maxWidth: 1920 - 2 * MARGEM_J}}>
        <svg width={420} height={34} viewBox="0 0 420 34" style={{display: 'block'}}>
          <line x1={60} y1={0} x2={90} y2={34} stroke={TINTA} strokeWidth={6} />
          <line x1={360} y1={0} x2={330} y2={34} stroke={TINTA} strokeWidth={6} />
        </svg>
        <div style={{background: '#2f4f3f', border: `9px solid #8a5530`, outline: `5px solid ${TINTA}`, borderRadius: 12, padding: '4px 46px 8px', boxShadow: '0 12px 0 rgba(0,0,0,0.45)', position: 'relative'}}>
          <div style={{fontFamily: FONTE, fontWeight: 800, fontSize: 24, color: '#d9e6d0', textAlign: 'center', letterSpacing: 5}}>{rotulo}</div>
          <div style={{fontFamily: FONTE_T, fontSize: fs, color: '#fff6e0', textAlign: 'center', lineHeight: 1.05, letterSpacing: 2, whiteSpace: 'nowrap', textShadow: '0 0 6px rgba(255,255,255,0.35)'}}>{texto}</div>
          <div style={{position: 'absolute', right: 26, bottom: -4, width: 44, height: 10, borderRadius: 3, background: '#f8fafc', border: `2px solid ${TINTA}`}} />
        </div>
      </div>
    </div>
  );
};

// ---------- RÓTULOS DE NOME (camada de tela) ----------
export type RotuloPosJ = {id: string; nome: string; cor: string; x: number; y: number; y2?: number};
type RotuloCaixa = RotuloPosJ & {w: number; h: number; left: number; top: number; vis: number};

export const Rotulos: React.FC<{lista: RotuloPosJ[]; evitar?: Caixa[]; fs?: number}> = ({lista, evitar = [], fs = 34}) => {
  const M = 40;
  const colocadas: RotuloCaixa[] = [];
  const caixas = [...lista].sort((a, b) => a.x - b.x).map((r) => {
    const w = Math.round(r.nome.length * fs * 0.68 + 2 * 12 + 40); // R5: medida real (nada de passar da borda)
    const h = Math.round(fs * 1.2 + 14);
    const left = clamp(r.x - w / 2, M, 1920 - M - w);
    const fora = Math.max(0, M - r.x - 40, r.x - (1920 - M) - 40);
    const vis = clamp(1 - fora / 90, 0, 1) * clamp((r.y + 60) / 60, 0, 1) * clamp((1040 - r.y) / 60, 0, 1);
    return {...r, w, h, left, top: r.y - h - 6, vis};
  });
  const cobre = (a: Caixa, b: Caixa) => Math.max(0, Math.min(a.left + a.width, b.left + b.width) - Math.max(a.left, b.left)) * Math.max(0, Math.min(a.top + a.height, b.top + b.height) - Math.max(a.top, b.top));
  for (const c of caixas) {
    if (c.vis <= 0) continue;
    let top = c.top;
    let menor = Infinity;
    const alturas = [0, -1, -2, -3].map((dl) => ({t: c.top + dl * (c.h + 6), pena: Math.abs(dl) * 10}));
    if (c.y2 !== undefined) alturas.push({t: c.y2 + 6, pena: 45}, {t: c.y2 + 12 + c.h, pena: 60});
    for (const {t: t0, pena} of alturas) {
      const t = clamp(t0, 24, 1080 - M - c.h);
      const cx: Caixa = {left: c.left - 3, top: t - 3, width: c.w + 6, height: c.h + 6};
      const custo = colocadas.reduce((sm, o) => sm + cobre(cx, {left: o.left, top: o.top, width: o.w, height: o.h}), 0) + evitar.reduce((sm, z) => sm + 2 * cobre(cx, z), 0) + pena;
      if (custo < menor) {
        menor = custo;
        top = t;
      }
      if (custo === pena) break;
    }
    for (const z of evitar) if (sobrepoe({left: c.left, top, width: c.w, height: c.h}, z) && z.top <= 0) top = Math.max(top, z.top + z.height + 6);
    // R5: se ainda fica embaixo de selo, número, balão ou outro nome, o nome some (nunca fica por baixo de nada)
    const fim: Caixa = {left: c.left, top, width: c.w, height: c.h};
    const resto = evitar.reduce((sm, z) => sm + cobre(fim, z), 0) + colocadas.reduce((sm, o) => sm + cobre(fim, {left: o.left, top: o.top, width: o.w, height: o.h}), 0);
    if (resto > 0.08 * c.w * c.h) continue;
    colocadas.push({...c, top});
  }
  return (
    <>
      {colocadas.map((c) => (
        <div key={c.id} style={{position: 'absolute', left: c.left, top: c.top, width: c.w, display: 'flex', justifyContent: 'center', opacity: c.vis, pointerEvents: 'none'}}>
          <div data-chk="rotulo" style={{background: '#fff4d6', border: `5px solid ${c.cor === '#e2e8f0' ? '#94a3b8' : c.cor}`, outline: `3px solid ${TINTA}`, borderRadius: 10, padding: '0px 12px', fontFamily: FONTE, fontWeight: 800, fontSize: fs, lineHeight: 1.2, color: '#24140a', whiteSpace: 'nowrap', boxShadow: '0 5px 0 rgba(0,0,0,0.45)'}}>
            {c.nome}
          </div>
        </div>
      ))}
    </>
  );
};

// ---------- PLACA DO INSPETOR ("ELIMINADA · motivo") ----------
// O Inspetor entra pela direita apitando e levanta a placa; fica o tempo de leitura e sai.
export const DUR_PLACA = 84;
export const PlacaInspetor: React.FC<{ias: string[]; motivo?: string | null; d: number; dur: number; desloca?: number; desce?: number}> = ({ias, motivo, d, dur, desloca = 0, desce = 0}) => {
  const vida = Math.max(dur, DUR_PLACA);
  if (d >= vida || !ias.length) return null;
  const ent = pop(d, 12, 4.5);
  const sai = prog(d, vida - 10, vida);
  const x = lerp(2300, 1730 + desloca, ent) + sai * 600;
  const sobe = pop(d - 8, 12, 4);
  const mot = (motivo ?? '').trim();
  const fsM = mot.length <= 26 ? 34 : mot.length <= 50 ? 28 : 24;
  const varias = ias.length > 1;
  const nomes = ias.map((id) => nomeJogo(id).toUpperCase()).join(', ');
  const fsN = nomes.length <= 14 ? 40 : nomes.length <= 26 ? 32 : 26;
  const cor = corJogo(ias[0]);
  const R = varias ? 52 : 64;
  return (
    <div style={{position: 'absolute', inset: 0, pointerEvents: 'none'}}>
      <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}}>
        <Inspetor frame={d} estado={d < 26 ? 'apitando' : 'normal'} x={x} y={1110} altura={480} />
      </svg>
      <div
        style={{
          position: 'absolute', left: ZONA_PLACA.left + 10, top: ZONA_PLACA.top + 40, width: 560,
          transform: `translate(${(x - 1730) * 0.9}px, ${(1 - sobe) * 420 + desce}px) rotate(${-4 + Math.sin(d / 9) * 1.5}deg)`, transformOrigin: '80% 100%',
        }}
      >
        <svg width={40} height={400} style={{position: 'absolute', left: 460, top: 160}}>
          <rect x={12} y={0} width={16} height={400} rx={6} fill="#8a5530" stroke={TINTA} strokeWidth={4} />
        </svg>
        <div data-chk="placa" style={{position: 'relative', background: '#fff6e0', border: `8px solid ${TINTA}`, borderRadius: 14, boxShadow: `inset 0 0 0 6px #e2403a, 0 14px 0 rgba(0,0,0,0.45)`, padding: '18px 22px 20px', display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 6}}>
          <div style={{fontFamily: FONTE_T, fontSize: varias ? 66 : 74, lineHeight: 1, color: '#c81e1e', letterSpacing: 3}}>{varias ? 'ELIMINADAS' : 'ELIMINADA'}</div>
          <div style={{display: 'flex', gap: 6}}>
            {ias.slice(0, 6).map((id) => (
              <svg key={id} width={R} height={R} viewBox="0 0 64 64" style={{flex: 'none', overflow: 'visible'}}>
                <circle cx={32} cy={32} r={30} fill={corJogo(id)} stroke={TINTA} strokeWidth={4} />
                <RostoJogo id={id} tam={56} x={4} y={4} estado="susto" frame={d} />
                <path d="M40 40 L60 60 M60 40 L40 60" stroke={TINTA} strokeWidth={9} strokeLinecap="round" />
                <path d="M40 40 L60 60 M60 40 L40 60" stroke="#e2403a" strokeWidth={5} strokeLinecap="round" />
              </svg>
            ))}
          </div>
          <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: fsN, color: '#24140a', lineHeight: 1.1, textAlign: 'center', borderBottom: `5px solid ${cor === '#e2e8f0' ? '#94a3b8' : cor}`}}>{nomes}</div>
          {mot ? <div style={{fontFamily: FONTE, fontWeight: 800, fontSize: fsM, color: '#5b2a1a', lineHeight: 1.15, textAlign: 'center', maxWidth: 500}}>{mot}</div> : null}
        </div>
      </div>
    </div>
  );
};

// ---------- CONTADOR de piada recorrente (canto de baixo à esquerda, até o fim da cena) ----------
export const ZONA_CONTADOR_TOPO: Caixa = {left: 40, top: 296, width: 1060, height: 130};
export const Contador: React.FC<{texto: string; valor: number | string; d: number; dur: number; passo?: number | null; topo?: boolean}> = ({texto, valor, d, dur, passo = null, topo = false}) => {
  const p = pop(d, 12, 4.5);
  const sai = prog(d, dur - 6, dur);
  const num = typeof valor === 'number' ? valor : Number(valor);
  const anterior = Number.isFinite(num) ? String(num - 1) : '';
  // passo (0..1 dentro do degrau atual): o número vira a cada vidro; sem passo, vira uma vez na entrada
  const vira = passo != null ? clamp(passo / 0.25, 0, 1) : prog(d, 10, 22);
  const mostra = passo != null ? String(valor) : vira < 0.5 && anterior !== '' && d < 22 ? anterior : String(valor);
  const giro = Math.sin(Math.PI * vira) * 90;
  const c = topo ? ZONA_CONTADOR_TOPO : ZONA_CONTADOR;
  const lv = String(valor).length;
  return (
    <div style={{position: 'absolute', left: c.left, top: c.top, width: c.width, height: c.height, display: 'flex', alignItems: 'center', pointerEvents: 'none', transform: `translateY(${(topo ? -1 : 1) * ((1 - p) * 160 + sai * 160)}px)`}}>
      <div data-chk="contador" style={{display: 'flex', alignItems: 'center', gap: 14, background: '#2f4f3f', border: `6px solid #8a5530`, outline: `4px solid ${TINTA}`, borderRadius: 12, padding: '6px 10px 6px 20px', boxShadow: '0 8px 0 rgba(0,0,0,0.45)', maxWidth: c.width - 12}}>
        <div style={{fontFamily: FONTE_T, fontSize: lv > 10 ? 44 : lv > 4 ? 46 : 52, letterSpacing: 1, color: '#fff6e0', lineHeight: 1.0, maxWidth: lv > 4 ? 420 : 520}}>{texto}</div>
        <div style={{minWidth: 84, height: 76, borderRadius: 10, background: '#ffc93c', border: `5px solid ${TINTA}`, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: FONTE_T, fontSize: lv > 12 ? 50 : lv > 6 ? 56 : 72, whiteSpace: 'nowrap', color: '#24140a', transform: `rotateX(${giro}deg) scale(${1 + 0.3 * Math.sin(Math.PI * vira)})`, padding: '0 10px'}}>
          {mostra}
        </div>
      </div>
      {/* a sorte da Luna: pop-up grande com trevo a cada sorte nova */}
      {/sorte/i.test(texto) && d >= 8 && d < 64 ? (
        <svg width={520} height={320} viewBox="0 0 520 320" style={{position: 'absolute', left: 120, top: topo ? 140 : -330, overflow: 'visible', opacity: 1 - prog(d, 54, 64)}}>
          <g transform={`translate(150 170) scale(${pop(d - 8, 10, 4)}) rotate(${Math.sin(d / 5) * 6})`}>
            {[0, 90, 180, 270].map((r) => (
              <g key={r} transform={`rotate(${r + 45})`}>
                <path d="M0 0 C-10 -30 -54 -40 -54 -80 C-54 -112 -14 -118 0 -88 C14 -118 54 -112 54 -80 C54 -40 10 -30 0 0 Z" fill="#3fb950" stroke={TINTA} strokeWidth={9} strokeLinejoin="round" />
              </g>
            ))}
            <path d="M0 0 Q20 60 6 110" stroke={TINTA} strokeWidth={16} fill="none" strokeLinecap="round" />
            <path d="M0 0 Q20 60 6 110" stroke="#2f8f3f" strokeWidth={8} fill="none" strokeLinecap="round" />
            <circle r={18} fill="#ffe27a" stroke={TINTA} strokeWidth={6} />
          </g>
          <g transform={`translate(380 150) scale(${pop(d - 14, 10, 4)}) rotate(-6)`}>
            <text fontFamily={FONTE_T} fontSize={110} textAnchor="middle" fill="#ffe27a" stroke={TINTA} strokeWidth={14} paintOrder="stroke">+1</text>
            <text y={70} fontFamily={FONTE_T} fontSize={58} textAnchor="middle" fill="#ffffff" stroke={TINTA} strokeWidth={10} paintOrder="stroke" letterSpacing={2}>SORTE</text>
          </g>
        </svg>
      ) : null}
    </div>
  );
};

// ---------- MOEDAS voando até o cofrinho do HUD ----------
export const MoedasVoando: React.FC<{de: Pt; d: number; n?: number; ate?: Pt}> = ({de, d, n = 9, ate = ALVO_MOEDAS}) => {
  if (d < 0 || d > 46) return null;
  return (
    <svg width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0, pointerEvents: 'none', overflow: 'visible'}}>
      {Array.from({length: n}, (_, i) => {
        const t = clamp((d - i * 2.2) / 26, 0, 1);
        if (t <= 0 || t >= 1) return null;
        const e = t * t * (3 - 2 * t);
        const x0 = de.x + (ruido(i) - 0.5) * 90;
        const y0 = de.y + (ruido(i + 9) - 0.5) * 60;
        const x = lerp(x0, ate.x, e);
        const y = lerp(y0, ate.y, e) - Math.sin(Math.PI * t) * (220 + ruido(i + 3) * 120);
        const esq = Math.abs(Math.cos(d / 2 + i));
        return (
          <g key={i} transform={`translate(${x} ${y}) scale(${0.35 + esq * 0.65} 1)`}>
            <circle r={20} fill="#f7c948" stroke={TINTA} strokeWidth={4} />
            <circle r={12} fill="none" stroke="#d4a017" strokeWidth={3} />
            <path d="M-5 -6 L-5 6 M5 -6 L5 6" stroke="#b8860b" strokeWidth={3} />
          </g>
        );
      })}
    </svg>
  );
};
