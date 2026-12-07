// Overlays do "Porão": balão de fala (HQ), pensamento (nuvem), rádio (listrado com chiado), grito da dona,
// selo, meme, número-chave, segredo "SÓ VOCÊ VÊ", pista em close, indicador de narração e faixa de capítulo.
// Todos recebem `d` (quadro local desde o início do overlay) e respeitam o próprio `dur` (entram e saem dentro dele).
import React from 'react';
import {Gif} from '@remotion/gif';
import {staticFile} from 'remotion';
import {TRACO, ruido} from './estilo';
import {
  Caixa, clamp, corIA, DONA, estimaLinhas, FONTE, FONTE_T, lerp, MARGEM, MemeInfo, nomeIA, NOME_SALA, pop, prog, Pt, sobrepoe, TINTA, vidaOverlay,
} from './tiposPorao';

// ---------- posicionamento de balões ----------
// Caixa do balão na tela. `duras` (o HUD) são proibidas para a caixa INTEIRA, contando o cabeçalho com o nome que sobe
// ~50 px acima dela; `evitar` (selo, meme) só pesa na escolha. Se não couber perto da cabeça, o balão vai para o lado
// (por exemplo, à direita do HUD) ou fica menor (`escala`), nunca por baixo do HUD.
export const CAB_BALAO = 52;
export type CaixaBalao = Caixa & {escala: number};
export const areaBalao = (c: Caixa): Caixa => ({left: c.left - 14, top: c.top - CAB_BALAO, width: c.width + 28, height: c.height + CAB_BALAO + 14});
export const caixaBalao = (anc: Pt | null, w: number, h: number, evitar: Caixa[], acima = 66, duras: Caixa[] = []): CaixaBalao => {
  const livre = (c: Caixa) => !duras.some((z) => sobrepoe(areaBalao(c), z));
  if (!anc) {
    for (const e of [1, 0.86, 0.74, 0.62]) {
      const c = {left: 960 - (w * e) / 2, top: 1080 - 80 - h * e, width: w * e, height: h * e};
      if (livre(c)) return {...c, escala: e};
    }
    return {left: 960 - w / 2, top: 1080 - 80 - h, width: w, height: h, escala: 1};
  }
  const obs = [...duras, ...evitar];
  const cabeca: Caixa = {left: anc.x - 105, top: anc.y - 90, width: 210, height: 230};
  let melhor: CaixaBalao | null = null;
  let custoMin = Infinity;
  for (const e of [1, 0.86, 0.74, 0.62]) {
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
      tops.push(b.top + b.height + CAB_BALAO + 8);
    }
    for (const t0 of tops)
      for (const l1 of lefts) {
        const c: Caixa = {left: clamp(l1, 40, 1880 - W), top: clamp(t0, topMin, topMax), width: W, height: H};
        if (!livre(c)) continue;
        const area = areaBalao(c);
        const moles = evitar.filter((z) => sobrepoe(area, z)).length;
        const custo =
          Math.abs(c.left - l0) + 2 * Math.abs(c.top - top0) + moles * 3000 + (sobrepoe(c, cabeca) ? 4000 : 0) + (1 - e) * 5000 + (c.top + H > anc.y - 12 ? 600 : 0);
        if (custo < custoMin) {
          custoMin = custo;
          melhor = {...c, escala: e};
        }
      }
  }
  if (melhor) return melhor;
  // último recurso: o menor balão logo abaixo do HUD, do lado oposto ao de quem fala
  const W = Math.round(w * 0.62);
  const H = Math.round(h * 0.62);
  const baixo = duras.reduce((m, z) => Math.max(m, z.top + z.height), 0) + CAB_BALAO + 10;
  return {left: anc.x < 960 ? 1880 - W : 40, top: clamp(baixo, 40, 1080 - H - 40), width: W, height: H, escala: 0.62};
};

const medidasFala = (texto: string) => {
  const len = texto.length;
  const fs = len <= 70 ? 46 : len <= 140 ? 40 : len <= 220 ? 35 : 31;
  const w = len <= 45 ? 620 : len <= 120 ? 780 : 900;
  const pad = 30;
  const linhas = estimaLinhas(texto, w - pad * 2 - 12, fs);
  const h = Math.round(linhas * fs * 1.3 + pad * 2 + 8);
  return {fs, w, h, pad};
};
export const tamanhoFala = (texto: string, pensa: boolean) => {
  const m = medidasFala(texto);
  return pensa ? {w: m.w + 40, h: m.h + 40} : {w: m.w, h: m.h};
};

// Texto inteiro visível desde o primeiro quadro; a palavra "da vez" (no ritmo da fala) ganha um marca-texto.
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
const marcaTexto = (cor: string) => (ativo: boolean): React.CSSProperties =>
  ativo ? {background: cor, boxShadow: `0 0 0 4px ${cor}`, borderRadius: 6} : {};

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

const Cabecalho: React.FC<{nome: string; cor: string; sub?: string}> = ({nome, cor, sub}) => (
  <div style={{position: 'absolute', left: 22, top: -42, display: 'flex', alignItems: 'center', gap: 10, transform: 'rotate(-2.5deg)'}}>
    <div style={{background: cor, color: '#fff', fontFamily: FONTE_T, fontSize: 46, letterSpacing: 2, padding: '0 18px', border: `5px solid ${TINTA}`, borderRadius: 12, WebkitTextStroke: `2px ${TINTA}`, paintOrder: 'stroke fill', lineHeight: 1.15, boxShadow: '0 5px 0 rgba(0,0,0,0.45)', whiteSpace: 'nowrap'}}>
      {nome}
    </div>
    {sub ? <div style={{background: '#f5e6c8', color: TINTA, fontFamily: FONTE, fontWeight: 800, fontSize: 18, padding: '1px 10px', border: `3px solid ${TINTA}`, borderRadius: 8}}>{sub}</div> : null}
  </div>
);

// ---------- FALA (HQ) ----------
export const BalaoFala: React.FC<{ia: string; texto: string; d: number; dur: number; caixa: Caixa; anc: Pt | null; nome?: string; sub?: string; escala?: number}> = ({ia, texto, d, dur, caixa, anc, nome, sub, escala = 1}) => {
  const m = medidasFala(texto);
  const fs = m.fs * escala;
  const pad = m.pad * escala;
  const cor = corIA(ia);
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
  return (
    <div style={{position: 'absolute', inset: 0, opacity: vida, transform: `translateY(${flutua}px)`, transformOrigin: `${base.x}px ${base.y}px`}}>
      <div style={{position: 'absolute', inset: 0, transform: `scale(${sc})`, transformOrigin: `${base.x}px ${base.y}px`}}>
        <div
          style={{
            position: 'absolute', left, top, width: w, height: h, boxSizing: 'border-box', background: '#fffaf0', borderRadius: 30,
            border: `7px solid ${TINTA}`, boxShadow: `inset 0 0 0 6px ${cor}, 0 12px 0 rgba(0,0,0,0.35)`, padding: `${pad}px ${pad + 6}px`,
            display: 'flex', alignItems: 'center', justifyContent: 'center',
          }}
        >
          <div style={{fontFamily: FONTE, fontWeight: 600, fontSize: fs, lineHeight: 1.3, color: '#22140b', textAlign: 'center', width: '100%'}}>
            <TextoRitmo texto={texto} d={d} dur={dur} marca={marcaTexto(`${cor}55`)} />
          </div>
          <Cabecalho nome={nome ?? nomeIA(ia)} cor={cor} sub={sub} />
        </div>
        {tailBaixo || tailCima ? <Rabinho base={base} tip={tip} larg={26} fill="#fffaf0" cor={cor} /> : null}
      </div>
    </div>
  );
};

// ---------- PENSAMENTO (nuvem com bolinhas) ----------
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

export const BalaoPensa: React.FC<{ia: string; texto: string; d: number; dur: number; caixa: Caixa; anc: Pt | null; nome?: string; escala?: number}> = ({ia, texto, d, dur, caixa, anc, nome, escala = 1}) => {
  const fs = medidasFala(texto).fs * escala;
  const cor = corIA(ia);
  const p = pop(d, 10, 4.8);
  const vida = vidaOverlay(d, dur, 2, 6); // legível até o fim: só esmaece nos últimos 6 quadros
  const {left, top, width: w, height: h} = caixa;
  const R = 34 * Math.max(0.75, escala);
  const bolhas = nuvemBolhas(w, h, R);
  const resp = 1 + Math.sin(d / 12) * 0.012;
  const baseX = anc ? clamp(anc.x, left + 80, left + w - 80) : left + w / 2;
  const baseY = top + h - 6;
  const sc = 0.4 + 0.6 * p;
  return (
    <div style={{position: 'absolute', inset: 0, opacity: vida}}>
      {/* bolinhas até a cabeça */}
      {anc && anc.y > baseY
        ? [0.3, 0.58, 0.82].map((t, i) => {
            const ap = pop(d - 3 - i * 4, 10);
            const x = lerp(baseX, anc.x, t) + Math.sin(d / 9 + i) * 4;
            const y = lerp(baseY + 10, anc.y - 10, t);
            const r = [20, 14, 9][i];
            return (
              <div key={i} style={{position: 'absolute', left: x - r, top: y - r, width: r * 2, height: r * 2, borderRadius: '50%', background: '#f3eeff', border: `5px solid ${TINTA}`, boxSizing: 'border-box', transform: `scale(${ap})`, boxShadow: `inset 0 0 0 3px ${cor}66`}} />
            );
          })
        : null}
      <div style={{position: 'absolute', left, top, width: w, height: h, transform: `scale(${sc * resp})`, transformOrigin: `${baseX - left}px ${h}px`}}>
        <svg width={w} height={h} viewBox={`0 0 ${w} ${h}`} style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}}>
          <g fill={TINTA}>
            {bolhas.map((b, i) => <circle key={i} cx={b.x} cy={b.y} r={b.r + 7} />)}
            <rect x={R} y={R} width={w - 2 * R} height={h - 2 * R} rx={10} />
          </g>
          <g fill="#f3eeff">
            {bolhas.map((b, i) => <circle key={i} cx={b.x} cy={b.y} r={b.r} />)}
            <rect x={R * 0.6} y={R * 0.6} width={w - 1.2 * R} height={h - 1.2 * R} rx={20} />
          </g>
          <rect x={R} y={R} width={w - 2 * R} height={h - 2 * R} rx={24} fill="none" stroke={cor} strokeWidth={3} strokeDasharray="10 10" opacity={0.55} />
        </svg>
        <div style={{position: 'absolute', left: R + 8, top: R, width: w - 2 * R - 16, height: h - 2 * R, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
          <div style={{fontFamily: FONTE, fontWeight: 600, fontSize: fs, lineHeight: 1.3, color: '#33204f', textAlign: 'center', width: '100%'}}>
            <TextoRitmo texto={texto} d={d} dur={dur} marca={marcaTexto(`${cor}44`)} />
          </div>
        </div>
        <div style={{position: 'absolute', left: 30, top: -30, display: 'flex', gap: 8, alignItems: 'center', transform: 'rotate(-2deg)'}}>
          <div style={{background: cor, color: '#fff', fontFamily: FONTE_T, fontSize: 42, letterSpacing: 1.5, padding: '0 16px', border: `5px solid ${TINTA}`, borderRadius: 18, WebkitTextStroke: `2px ${TINTA}`, paintOrder: 'stroke fill', lineHeight: 1.15, whiteSpace: 'nowrap'}}>{nome ?? nomeIA(ia)}</div>
          <div style={{background: '#33204f', color: '#efe7ff', fontFamily: FONTE, fontWeight: 800, fontSize: 22, padding: '2px 14px', borderRadius: 14, border: `3px solid ${TINTA}`, whiteSpace: 'nowrap'}}>pensando</div>
        </div>
      </div>
    </div>
  );
};

// ---------- RÁDIO: caixa de transmissão embaixo, texto grande, cabeçalho "ESPIÃO (MiniMax) → DONA" ----------
export const tamanhoRadio = (texto: string) => {
  const len = texto.length;
  const fs = len <= 60 ? 58 : len <= 120 ? 52 : len <= 180 ? 47 : 43;
  const w = len <= 50 ? 1160 : 1560;
  const linhas = estimaLinhas(texto, w - 110, fs, 0.6);
  return {fs, w, h: Math.round(linhas * fs * 1.24 + 76)};
};
// posição padrão da caixa do rádio: centrada, presa embaixo (acima da faixa de rótulo quando houver)
export const caixaRadio = (texto: string): Caixa => {
  const t = tamanhoRadio(texto);
  return {left: 960 - t.w / 2, top: 1080 - 46 - t.h, width: t.w, height: t.h};
};

const SetaRadio: React.FC<{d: number; w?: number}> = ({d, w = 150}) => (
  <svg width={w} height={44} viewBox={`0 0 ${w} 44`} style={{display: 'block', flex: 'none', overflow: 'visible'}}>
    <path d={`M6 22 H${w - 34}`} stroke={TINTA} strokeWidth={16} strokeLinecap="round" />
    <path d={`M6 22 H${w - 34}`} stroke="#ffcf5a" strokeWidth={8} strokeLinecap="round" strokeDasharray="16 10" strokeDashoffset={-d * 3} />
    <path d={`M${w - 44} 4 L${w - 4} 22 L${w - 44} 40 Z`} fill="#ffcf5a" stroke={TINTA} strokeWidth={5} strokeLinejoin="round" />
  </svg>
);

const ChipPapel: React.FC<{papel: string; nome: string; cor: string}> = ({papel, nome, cor}) => (
  <div style={{display: 'flex', alignItems: 'baseline', gap: 8, background: cor, border: `5px solid ${TINTA}`, borderRadius: 12, padding: '0 16px', boxShadow: '0 5px 0 rgba(0,0,0,0.45)', whiteSpace: 'nowrap'}}>
    <span style={{fontFamily: FONTE_T, fontSize: 42, letterSpacing: 1.5, color: '#fff', WebkitTextStroke: `2px ${TINTA}`, paintOrder: 'stroke fill', lineHeight: 1.2}}>{papel}</span>
    <span style={{fontFamily: FONTE, fontWeight: 800, fontSize: 26, color: '#fff', textShadow: `0 2px 0 ${TINTA}`}}>({nome})</span>
  </div>
);

// faixa "ESPIÃO (MiniMax) → DONA (Sonnet)" (tela dividida e cabeçalho da caixa do rádio)
export const FaixaRadio: React.FC<{de: string; d: number}> = ({de, d}) => (
  <div style={{display: 'flex', alignItems: 'center', gap: 10}}>
    <ChipPapel papel="ESPIÃO" nome={nomeIA(de)} cor={corIA(de)} />
    <SetaRadio d={d} />
    <ChipPapel papel="DONA" nome={nomeIA(DONA)} cor={corIA(DONA)} />
  </div>
);

export const BalaoRadio: React.FC<{texto: string; d: number; dur: number; caixa: Caixa; anc: Pt | null; de?: string}> = ({texto, d, dur, caixa, anc, de = 'minimax'}) => {
  const {fs} = tamanhoRadio(texto);
  const vida = vidaOverlay(d, dur, 2, 6);
  const p = pop(d, 9, 5);
  const {left, top, width: w, height: h} = caixa;
  const glitch = d % 23 < 2 ? (ruido(Math.floor(d / 23)) - 0.5) * 12 : 0;
  const listra = (d * 2) % 40;
  // fio de rádio do aparelho do espião até a caixa (só se o espião estiver na tela, acima da caixa)
  const raio =
    anc && anc.y < top - 40 && anc.x > 0 && anc.x < 1920
      ? (() => {
          const bx = clamp(anc.x, left + 80, left + w - 80);
          const n = 6;
          return Array.from({length: n + 1}, (_, i) => {
            const t = i / n;
            const x = lerp(anc.x, bx, t) + (i % 2 ? 1 : -1) * (i > 0 && i < n ? 16 : 0);
            return `${x},${lerp(anc.y, top - 30, t)}`;
          }).join(' ');
        })()
      : null;
  return (
    <div style={{position: 'absolute', inset: 0, opacity: vida, pointerEvents: 'none'}}>
      {raio ? (
        <svg width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0}}>
          <polyline points={raio} fill="none" stroke={TINTA} strokeWidth={12} strokeLinejoin="round" strokeDasharray="22 10" strokeDashoffset={-d * 3} />
          <polyline points={raio} fill="none" stroke="#ffcf5a" strokeWidth={5} strokeLinejoin="round" strokeDasharray="22 10" strokeDashoffset={-d * 3} />
        </svg>
      ) : null}
      <div style={{position: 'absolute', left: left + glitch, top, width: w, height: h, transform: `translateY(${(1 - p) * 120}px) scale(${0.6 + 0.4 * p})`, transformOrigin: '50% 100%'}}>
        <div
          style={{
            position: 'absolute', inset: 0, borderRadius: 20, border: '12px solid transparent', boxSizing: 'border-box',
            background: `linear-gradient(#0d130b, #0d130b) padding-box, repeating-linear-gradient(45deg, #111 0 14px, #f59e0b 14px 28px) border-box`,
            backgroundPosition: `0 0, ${listra}px 0`, boxShadow: `0 0 0 4px ${TINTA}, 0 12px 0 rgba(0,0,0,0.4)`, overflow: 'hidden',
          }}
        >
          <div style={{position: 'absolute', inset: 0, background: 'repeating-linear-gradient(0deg, rgba(255,255,255,0.03) 0 2px, transparent 2px 6px)'}} />
          {[0, 1].map((i) => {
            const y = ((ruido(Math.floor(d / 3) * 3 + i) * (h + 40)) | 0) - 20;
            return <div key={i} style={{position: 'absolute', left: 0, right: 0, top: y, height: 3 + 6 * ruido(i + d), background: 'rgba(200,255,190,0.08)'}} />;
          })}
          <div style={{position: 'absolute', left: 44, right: 44, top: 30, bottom: 18, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
            <div style={{fontFamily: FONTE, fontWeight: 800, fontSize: fs, lineHeight: 1.24, color: '#fff4cf', textAlign: 'center', WebkitTextStroke: `${Math.max(3, fs * 0.08)}px #000`, paintOrder: 'stroke fill', textShadow: '0 3px 0 #000'}}>
              <TextoRitmo texto={texto} d={d} dur={dur} marca={(ativo) => (ativo ? {color: '#ffd34d'} : {})} />
            </div>
          </div>
        </div>
        {/* cabeçalho: rádio piscando + quem fala com quem */}
        <div style={{position: 'absolute', left: 0, right: 0, top: -52, display: 'flex', justifyContent: 'center', alignItems: 'center', gap: 12}}>
          <svg width={54} height={60} viewBox="0 0 54 60" style={{overflow: 'visible', flex: 'none'}}>
            {[0, 1, 2].map((i) => {
              const t = ((d + i * 8) % 24) / 24;
              return <path key={i} d={`M${36 + t * 14} ${10 - t * 8} q${8 + t * 8} ${18 + t * 6} 0 ${36 + t * 14}`} stroke="#ffcf5a" strokeWidth={5} fill="none" opacity={1 - t} strokeLinecap="round" />;
            })}
            <rect x={4} y={18} width={30} height={40} rx={6} fill="#3f4a3a" stroke={TINTA} strokeWidth={4} />
            <path d="M26 18 L32 0" stroke={TINTA} strokeWidth={5} strokeLinecap="round" />
            <circle cx={19} cy={31} r={5} fill={d % 10 < 5 ? '#ef4444' : '#7f1d1d'} stroke={TINTA} strokeWidth={2} />
          </svg>
          <FaixaRadio de={de} d={d} />
        </div>
      </div>
    </div>
  );
};

// ---------- GRITO DA DONA (pela grade do teto) ----------
export const tamanhoDona = (texto: string) => {
  const len = texto.length;
  const fs = len <= 50 ? 66 : len <= 110 ? 54 : len <= 180 ? 46 : 40;
  const w = len <= 40 ? 820 : 1040;
  const linhas = estimaLinhas(texto.toUpperCase(), w - 220, fs, 0.5);
  return {fs, w, h: Math.round(linhas * fs * 1.12 + 150)};
};

export const GritoDona: React.FC<{texto: string; d: number; dur: number; caixa: Caixa; fonte: Pt | null}> = ({texto, d, dur, caixa, fonte}) => {
  const {fs} = tamanhoDona(texto);
  const vida = vidaOverlay(d, dur, 3, 6);
  const p = pop(d, 10, 4.2);
  const {left, top, width: w, height: h} = caixa;
  const forte = d < 16 ? 1 : 0.4;
  const tx = Math.sin(d * 2.1) * 6 * forte;
  const ty = Math.cos(d * 2.7) * 4 * forte;
  const rot = Math.sin(d * 1.3) * 1.4 * forte;
  const cx = w / 2;
  const cy = h / 2;
  const N = 26;
  const fase = Math.floor(d / 3);
  const pts = Array.from({length: N * 2}, (_, i) => {
    const a = (i / (N * 2)) * Math.PI * 2;
    const r = i % 2 ? 0.86 : 1 + (ruido(i + fase * 13) - 0.5) * 0.1;
    return `${cx + Math.cos(a) * (w / 2 + 24) * r},${cy + Math.sin(a) * (h / 2 + 30) * r}`;
  }).join(' ');
  const src = fonte ?? {x: left + w / 2, y: -40};
  const raio = (() => {
    const bx = left + w / 2;
    const by = src.y < top ? top + 10 : top + h - 10;
    const n = 5;
    return Array.from({length: n + 1}, (_, i) => {
      const t = i / n;
      return `${lerp(src.x, bx, t) + (i > 0 && i < n ? (i % 2 ? 22 : -22) : 0)},${lerp(src.y, by, t)}`;
    }).join(' ');
  })();
  return (
    <div style={{position: 'absolute', inset: 0, opacity: vida, transform: `translate(${tx}px, ${ty}px)`}}>
      <svg width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}}>
        <polyline points={raio} fill="none" stroke={TINTA} strokeWidth={26} strokeLinejoin="miter" />
        <polyline points={raio} fill="none" stroke="#fde68a" strokeWidth={13} strokeLinejoin="miter" />
        {/* grade de onde sai o grito */}
        <g transform={`translate(${src.x} ${src.y})`}>
          <rect x={-70} y={-16} width={140} height={32} rx={5} fill="#120c08" stroke={TINTA} strokeWidth={5} />
          {[0, 1, 2, 3, 4, 5].map((i) => <line key={i} x1={-55 + i * 22} y1={-14} x2={-55 + i * 22} y2={14} stroke="#9aa0aa" strokeWidth={5} />)}
        </g>
      </svg>
      <div style={{position: 'absolute', left, top, width: w, height: h, transform: `scale(${0.2 + 0.8 * p}) rotate(${rot}deg)`, transformOrigin: `50% ${src.y < top ? 0 : 100}%`}}>
        <svg width={w} height={h} style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}}>
          <polygon points={pts} fill={TINTA} transform={`translate(0 10)`} opacity={0.4} />
          <polygon points={pts} fill="#fff3c4" stroke={TINTA} strokeWidth={9} strokeLinejoin="round" />
          <polygon points={pts} fill="none" stroke="#c2410c" strokeWidth={4} strokeLinejoin="round" transform={`translate(${cx} ${cy}) scale(0.94) translate(${-cx} ${-cy})`} />
        </svg>
        <div style={{position: 'absolute', left: 110, right: 110, top: 70, bottom: 60, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
          <div style={{fontFamily: FONTE_T, fontSize: fs, lineHeight: 1.08, color: '#9a1b0b', textAlign: 'center', letterSpacing: 1.5, WebkitTextStroke: `1.5px ${TINTA}`}}>
            <TextoRitmo texto={texto.toUpperCase()} d={d} dur={dur} marca={(ativo) => (ativo ? {color: '#dc2626'} : {})} />
          </div>
        </div>
        <div style={{position: 'absolute', left: w / 2, top: 6, transform: 'translateX(-50%) rotate(-3deg)', background: corIA('sonnet'), color: '#fff', fontFamily: FONTE_T, fontSize: 34, padding: '0 18px', border: `4px solid ${TINTA}`, borderRadius: 10, WebkitTextStroke: `1.5px ${TINTA}`, whiteSpace: 'nowrap'}}>
          A DONA GRITA
        </div>
      </div>
    </div>
  );
};

// ---------- SELO ----------
export const Selo: React.FC<{texto: string; cor?: string; d: number; dur: number; caixa?: Caixa}> = ({texto, cor = '#dc2626', d, dur, caixa}) => {
  const len = texto.length;
  const fs = len <= 12 ? 84 : len <= 20 ? 68 : len <= 30 ? 54 : 44;
  const p = pop(d, 12, 4);
  const vida = 1 - prog(d, dur - 6, dur);
  const brilho = ((d * 28) % 900) - 200;
  const c = caixa ?? {left: 1140, top: 36, width: 740, height: 150};
  return (
    <div style={{position: 'absolute', left: c.left, top: c.top, width: c.width, height: c.height, display: 'flex', alignItems: 'center', justifyContent: 'flex-end', pointerEvents: 'none'}}>
      <div
        style={{
          position: 'relative', transform: `scale(${p * vida}) rotate(${-5 - (1 - p) * 16 + Math.sin(d / 20) * 1.2}deg)`, transformOrigin: '50% 50%',
          background: cor, color: '#fff', fontFamily: FONTE_T, fontSize: fs, letterSpacing: 2, lineHeight: 1.05, padding: '10px 30px 6px',
          border: `7px solid ${TINTA}`, borderRadius: 16, boxShadow: `inset 0 0 0 5px rgba(255,255,255,0.75), 0 10px 0 rgba(0,0,0,0.45)`,
          WebkitTextStroke: `2.5px ${TINTA}`, paintOrder: 'stroke fill', overflow: 'hidden', textAlign: 'center', maxWidth: c.width - 20,
        }}
      >
        {texto}
        <div style={{position: 'absolute', top: -20, bottom: -20, left: brilho, width: 60, background: 'rgba(255,255,255,0.35)', transform: 'skewX(-20deg)'}} />
      </div>
    </div>
  );
};

// ---------- MEME ----------
export const Meme: React.FC<{id: string; info?: MemeInfo | null; d: number; dur: number; caixa?: Caixa}> = ({id, info, d, dur, caixa}) => {
  const c = caixa ?? {left: 1300, top: 200, width: 580, height: 440};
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
        {/* fitas adesivas */}
        <div style={{position: 'absolute', left: -26, top: -14, width: 110, height: 34, background: 'rgba(245,222,160,0.85)', transform: 'rotate(-32deg)', border: '2px solid rgba(80,60,30,0.4)'}} />
        <div style={{position: 'absolute', right: -26, top: -14, width: 110, height: 34, background: 'rgba(245,222,160,0.85)', transform: 'rotate(30deg)', border: '2px solid rgba(80,60,30,0.4)'}} />
      </div>
    </div>
  );
};

// ---------- NÚMERO-CHAVE ----------
export const Numero: React.FC<{texto: string; sub?: string | null; d: number; dur: number}> = ({texto, sub, d, dur}) => {
  const p = pop(d, 10, 4);
  const vida = vidaOverlay(d, dur, 2, 7);
  const len = texto.length;
  const fs = len <= 3 ? 300 : len <= 6 ? 230 : len <= 10 ? 170 : 120;
  const treme = d < 14 ? (1 - d / 14) * 14 : 2;
  const tx = Math.sin(d * 2.3) * treme;
  const ty = Math.cos(d * 1.9) * treme;
  const onda = prog(d, 0, 18);
  return (
    <div style={{position: 'absolute', inset: 0, opacity: vida, pointerEvents: 'none'}}>
      <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(ellipse 900px 520px at 50% 50%, rgba(10,4,0,0.62), rgba(10,4,0,0.25) 60%, transparent 80%)'}} />
      <svg width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0}}>
        <circle cx={960} cy={500} r={120 + onda * 700} fill="none" stroke="#ffd34d" strokeWidth={24 * (1 - onda)} opacity={1 - onda} />
        {Array.from({length: 12}).map((_, i) => {
          const a = (i / 12) * Math.PI * 2 + 0.2;
          const r0 = 200 + onda * 260;
          const r1 = r0 + 90 * (1 - onda);
          return <line key={i} x1={960 + Math.cos(a) * r0} y1={500 + Math.sin(a) * r0 * 0.6} x2={960 + Math.cos(a) * r1} y2={500 + Math.sin(a) * r1 * 0.6} stroke="#fff1c4" strokeWidth={10 * (1 - onda)} strokeLinecap="round" />;
        })}
      </svg>
      <div style={{position: 'absolute', left: 0, right: 0, top: 500 - fs * 0.62, display: 'flex', flexDirection: 'column', alignItems: 'center', transform: `translate(${tx}px, ${ty}px)`}}>
        <div style={{fontFamily: FONTE_T, fontSize: fs, lineHeight: 1, color: '#ffd34d', letterSpacing: 6, WebkitTextStroke: `${fs * 0.05}px ${TINTA}`, paintOrder: 'stroke fill', textShadow: `0 ${fs * 0.05}px 0 ${TINTA}, 0 0 60px rgba(255,180,60,0.6)`, transform: `scale(${2.4 - 1.4 * p})`}}>
          {texto}
        </div>
        {sub ? (
          <div style={{marginTop: 18, fontFamily: FONTE, fontWeight: 900, fontSize: 50, color: '#fff', WebkitTextStroke: `7px ${TINTA}`, paintOrder: 'stroke fill', opacity: prog(d, 6, 14), transform: `translateY(${(1 - prog(d, 6, 16)) * 40}px)`, textAlign: 'center', maxWidth: 1500}}>
            {sub}
          </div>
        ) : null}
      </div>
    </div>
  );
};

// ---------- carimbo vermelho reutilizável ----------
export const Carimbo: React.FC<{texto: string; d: number; cor?: string; fs?: number; rot?: number}> = ({texto, d, cor = '#c81e1e', fs = 64, rot = -9}) => {
  if (d < 0) return null;
  const p = pop(d, 9, 5);
  return (
    <div
      style={{
        display: 'inline-block', transform: `scale(${2.4 - 1.4 * p}) rotate(${rot}deg)`, opacity: Math.min(1, d / 3), color: cor, fontFamily: FONTE_T, fontSize: fs, letterSpacing: 3,
        padding: '2px 22px', border: `7px solid ${cor}`, borderRadius: 12, outline: `3px solid ${cor}`, outlineOffset: 5, lineHeight: 1.1,
        background: 'rgba(255,240,230,0.25)', whiteSpace: 'nowrap',
      }}
    >
      {texto}
    </div>
  );
};

const Olho: React.FC<{tam?: number; d: number}> = ({tam = 90, d}) => {
  const pisca = d % 60 < 3 ? 0.15 : 1;
  return (
    <svg width={tam} height={tam * 0.62} viewBox="0 0 100 62" style={{overflow: 'visible'}}>
      <path d="M4 31 Q50 -14 96 31 Q50 76 4 31 Z" fill="#fff" stroke={TINTA} strokeWidth={6} transform={`translate(0 ${31 * (1 - pisca)}) scale(1 ${pisca})`} />
      {pisca > 0.5 ? (
        <>
          <circle cx={50 + Math.sin(d / 14) * 10} cy={31} r={15} fill="#c81e1e" stroke={TINTA} strokeWidth={4} />
          <circle cx={50 + Math.sin(d / 14) * 10} cy={31} r={6} fill={TINTA} />
        </>
      ) : null}
    </svg>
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
      <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(ellipse at 50% 55%, rgba(60,0,0,0.25), rgba(10,0,0,0.6) 75%)', opacity: Math.min(1, d / 6) * (1 - sai)}} />
      <div style={{position: 'absolute', left: 960 - 520, top: 300, width: 1040, transform: `translateY(${(1 - p) * 500 + sai * 600}px) rotate(${-3 + (1 - p) * 8}deg)`, opacity: 1 - sai}}>
        <div style={{position: 'relative', background: '#f1e2bd', border: `6px solid ${TINTA}`, borderRadius: 10, padding: '74px 60px 46px 150px', boxShadow: '0 22px 0 rgba(0,0,0,0.45)', minHeight: 200}}>
          {/* aba de pasta */}
          <div style={{position: 'absolute', left: 30, top: -44, width: 260, height: 50, background: '#e2cf9f', border: `6px solid ${TINTA}`, borderBottom: 'none', borderRadius: '14px 14px 0 0', fontFamily: FONTE, fontWeight: 800, fontSize: 20, color: '#6b4b2a', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
            CONFIDENCIAL
          </div>
          <div style={{position: 'absolute', left: 34, top: 80}}>
            <Olho d={d} />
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

// ---------- PISTA (papel girando para a câmera) ----------
// Em cima do papel: "ACHADO POR <NOME> NA <CÔMODO>" (campo opcional `quem`) ou só o cômodo.
// `centro`/`escala`: quando alguém fala junto, o papel vai para o outro lado da tela (menor e sem escurecer tudo).
const NO_COMODO: Record<string, string> = {adega: 'NA ADEGA', deposito: 'NO DEPÓSITO', caldeira: 'NA CALDEIRA', lavanderia: 'NA LAVANDERIA', escada: 'NO PÉ DA ESCADA'};
export const noComodo = (area: string) => NO_COMODO[area] ?? `NO CÔMODO ${area.toUpperCase()}`;
export const cabecalhoPista = (area: string, falsa: boolean, quem?: string | null) => {
  const onde = NO_COMODO[area] ?? `NO CÔMODO ${area.toUpperCase()}`;
  if (quem) return `ACHADO POR ${nomeIA(quem).toUpperCase()} ${onde}`;
  return falsa ? `BILHETE QUE CAIU ${onde}` : `PISTA · ${NOME_SALA[area] ?? area.toUpperCase()}`;
};

export const Pista: React.FC<{area: string; texto: string; falsa?: boolean; quem?: string | null; d: number; dur: number; de: Pt; centro?: Pt; escala?: number; escurece?: boolean}> = ({
  area, texto, falsa, quem, d, dur, de, centro = {x: 960, y: 520}, escala = 1, escurece = true,
}) => {
  const p = clamp(d / 16, 0, 1);
  const e = 1 - Math.pow(1 - p, 3);
  const sai = prog(d, dur - 8, dur);
  const x = lerp(de.x, centro.x, e);
  const y = lerp(de.y, centro.y, e);
  const s = lerp(0.12, escala, e) * (1 - sai * 0.4);
  const rotY = (1 - e) * 80 + Math.sin(d / 20) * 4;
  const rotZ = lerp(-20, falsa ? 3 : -3, e) + Math.sin(d / 25) * 1;
  const len = texto.length;
  const fs = len <= 40 ? 60 : len <= 90 ? 48 : 40;
  const cab = cabecalhoPista(area, !!falsa, quem);
  const fsCab = clamp(Math.floor(760 / Math.max(10, cab.length * 0.5)), 26, 40);
  const fundo = falsa
    ? {background: '#fdf0f6', backgroundImage: 'repeating-linear-gradient(0deg, transparent 0 44px, #9cc0e8 44px 47px)', color: '#3b1d4a'}
    : {background: 'radial-gradient(ellipse at 50% 45%, #f0dcaa 0%, #e0c084 70%, #b98d4e 100%)', color: '#3a2210'};
  const embaixo = centro.y + 250 * escala + 40;
  return (
    <div style={{position: 'absolute', inset: 0, pointerEvents: 'none', opacity: 1 - sai}}>
      {escurece ? <div style={{position: 'absolute', inset: 0, background: 'rgba(10,5,2,0.5)', opacity: e}} /> : null}
      <div style={{position: 'absolute', left: x - 430, top: y - 250, width: 860, height: 500, perspective: 1400}}>
        <div
          style={{
            position: 'absolute', inset: 0, transform: `scale(${s}) rotateY(${rotY}deg) rotateZ(${rotZ}deg)`, transformOrigin: '50% 50%',
            ...fundo, border: `6px solid ${TINTA}`, boxShadow: '0 26px 0 rgba(0,0,0,0.45)',
            clipPath: falsa ? undefined : 'polygon(0 4%, 6% 0, 18% 3%, 33% 0, 48% 2%, 64% 0, 80% 3%, 94% 0, 100% 5%, 98% 30%, 100% 55%, 97% 80%, 100% 96%, 85% 100%, 68% 97%, 50% 100%, 30% 97%, 12% 100%, 0 96%, 2% 70%, 0 45%, 3% 22%)',
            display: 'flex', alignItems: 'center', justifyContent: 'center', padding: '76px 64px 50px', boxSizing: 'border-box',
          }}
        >
          <div style={{position: 'absolute', left: 30, right: 30, top: 22, textAlign: 'center', fontFamily: FONTE_T, fontSize: fsCab, letterSpacing: 1.5, lineHeight: 1.1, color: falsa ? '#9d174d' : '#6b3f1a', whiteSpace: 'nowrap'}}>
            {cab}
          </div>
          <div style={{fontFamily: FONTE, fontWeight: 800, fontSize: fs, lineHeight: 1.25, textAlign: 'center', transform: 'rotate(-1.5deg)'}}>{texto}</div>
          {!falsa ? <div style={{position: 'absolute', left: 30, bottom: 26, width: 90, height: 60, borderRadius: '50%', background: 'rgba(120,70,20,0.22)'}} /> : null}
        </div>
      </div>
      {falsa ? (
        <div style={{position: 'absolute', left: centro.x - 400, width: 800, top: embaixo - 30, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 14}}>
          <Carimbo texto="FALSA" d={d - 24} fs={Math.round(130 * Math.min(1, escala + 0.1))} rot={-14} />
          {d >= 30 ? <div style={{background: '#111', color: '#fff', fontFamily: FONTE, fontWeight: 800, fontSize: 26, padding: '2px 16px', borderRadius: 8, opacity: prog(d, 30, 36), whiteSpace: 'nowrap'}}>só você vê: quem escreveu foi a dona</div> : null}
        </div>
      ) : (
        d >= 20 && (
          <div style={{position: 'absolute', left: centro.x - 400, width: 800, top: Math.min(embaixo, 1080 - MARGEM - 90), display: 'flex', justifyContent: 'center'}}>
            <Carimbo texto="PISTA VERDADEIRA" d={d - 20} cor="#15803d" fs={Math.round(56 * Math.min(1, escala + 0.1))} rot={-4} />
          </div>
        )
      )}
    </div>
  );
};

// ---------- NARRAÇÃO (indicador discreto) ----------
export const Narra: React.FC<{d: number; dur: number}> = ({d, dur}) => {
  const vida = vidaOverlay(d, dur, 8, 8);
  return (
    <div style={{position: 'absolute', left: 26, bottom: 24, width: 92, height: 62, borderRadius: 14, background: 'rgba(40,22,10,0.78)', border: `4px solid ${TINTA}`, boxShadow: 'inset 0 0 0 2px #a86d3c', display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 6, opacity: vida * 0.9}}>
      {[0, 1, 2, 3, 4].map((i) => {
        const h = 10 + 30 * Math.abs(Math.sin(d / (3 + i * 0.7) + i * 1.3));
        return <div key={i} style={{width: 8, height: h, borderRadius: 4, background: '#ffcf5a', boxShadow: '0 0 8px rgba(255,190,80,0.7)'}} />;
      })}
    </div>
  );
};

// ---------- faixa de capítulo (cenas com cap) ----------
// Camada de tela (fora da câmera), logo abaixo do HUD; a fonte encolhe para o título caber inteiro numa linha.
// área da faixa de capítulo (os rótulos de nome desviam dela enquanto ela está na tela)
export const ZONA_CAPITULO: Caixa = {left: 200, top: 276 - 40, width: 1520, height: 150};
export const FaixaCapitulo: React.FC<{texto: string; d: number; dur: number; top?: number}> = ({texto, d, dur, top = 276}) => {
  if (d >= dur) return null;
  const p = pop(d, 12, 4.5);
  const sai = prog(d, dur - 10, dur);
  const fs = clamp(Math.floor(1340 / Math.max(6, texto.length * 0.54)), 40, 70);
  return (
    <div style={{position: 'absolute', left: MARGEM, right: MARGEM, top, display: 'flex', justifyContent: 'center', pointerEvents: 'none'}}>
      <div style={{transform: `translateY(${-(1 - p) * 360 - sai * 460}px) rotate(${-1.5 + Math.sin(d / 10) * 1.2}deg)`, display: 'flex', flexDirection: 'column', alignItems: 'center', maxWidth: 1920 - 2 * MARGEM}}>
        <svg width={420} height={40} viewBox="0 0 420 40" style={{display: 'block'}}>
          <line x1={60} y1={0} x2={90} y2={40} stroke={TRACO} strokeWidth={6} />
          <line x1={360} y1={0} x2={330} y2={40} stroke={TRACO} strokeWidth={6} />
        </svg>
        <div style={{background: 'linear-gradient(#a86d3c, #7a4a28)', border: `7px solid ${TINTA}`, borderRadius: 14, padding: '6px 46px 8px', boxShadow: '0 12px 0 rgba(0,0,0,0.45)', position: 'relative'}}>
          <div style={{fontFamily: FONTE, fontWeight: 800, fontSize: 24, color: '#f5e6c8', textAlign: 'center', letterSpacing: 5}}>CAPÍTULO</div>
          <div style={{fontFamily: FONTE_T, fontSize: fs, color: '#ffe8b0', WebkitTextStroke: `3px ${TINTA}`, paintOrder: 'stroke fill', letterSpacing: 2, textAlign: 'center', lineHeight: 1.05, whiteSpace: 'nowrap'}}>{texto}</div>
          {[{l: 10, t: 10}, {r: 10, t: 10}, {l: 10, b: 10}, {r: 10, b: 10}].map((q, i) => (
            <div key={i} style={{position: 'absolute', left: q.l, right: q.r, top: q.t, bottom: q.b, width: 12, height: 12, borderRadius: '50%', background: '#4b4f58', border: `2px solid ${TINTA}`}} />
          ))}
        </div>
      </div>
    </div>
  );
};

// ---------- RÓTULOS DE NOME (camada de tela: nunca cortados pela câmera) ----------
// x,y = ponto da tela logo acima da cabeça. O rótulo fica dentro da margem segura (ou da metade da tela dividida),
// some quando a pessoa sai da tela e, se dois encavalam, um sobe uma fileira. Desvia do HUD.
// y = topo da cabeça na tela; y2 = queixo (sem vaga em cima, o rótulo vai logo abaixo dele, no peito)
export type RotuloPos = {id: string; nome: string; cor: string; disfarce?: string | null; x: number; y: number; y2?: number; faixa?: {x0: number; x1: number}};
type RotuloCaixa = RotuloPos & {w: number; h: number; left: number; top: number; vis: number};

export const Rotulos: React.FC<{lista: RotuloPos[]; evitar?: Caixa[]; fs?: number}> = ({lista, evitar = [], fs = 35}) => {
  const M = 40;
  const colocadas: RotuloCaixa[] = [];
  const caixas = [...lista].sort((a, b) => a.x - b.x).map((r) => {
    const w = Math.round(r.nome.length * fs * 0.62 + 2 * 12 + 16);
    const h = Math.round(fs * 1.2 + 14 + (r.disfarce ? fs * 0.8 + 4 : 0));
    const x0 = r.faixa ? r.faixa.x0 + 24 : M;
    const x1 = r.faixa ? r.faixa.x1 - 24 : 1920 - M;
    const left = clamp(r.x - w / 2, x0, Math.max(x0, x1 - w));
    const fora = Math.max(0, x0 - r.x - 40, r.x - x1 - 40);
    // cabeça fora da tela (acima ou abaixo): sem rótulo
    const vis = clamp(1 - fora / 90, 0, 1) * clamp((r.y + 60) / 60, 0, 1) * clamp((1040 - r.y) / 60, 0, 1);
    return {...r, w, h, left, top: r.y - h - 6, vis};
  });
  for (const c of caixas) {
    if (c.vis <= 0) continue;
    let top = c.top;
    let menor = Infinity;
    const cobre = (a: Caixa, b: Caixa) => Math.max(0, Math.min(a.left + a.width, b.left + b.width) - Math.max(a.left, b.left)) * Math.max(0, Math.min(a.top + a.height, b.top + b.height) - Math.max(a.top, b.top));
    // tenta acima da cabeça (até 5 fileiras) e no peito, logo abaixo do queixo; fica onde menos encavala
    const alturas = [0, -1, -2, -3, -4].map((dl) => ({t: c.top + dl * (c.h + 6), pena: Math.abs(dl) * 10}));
    if (c.y2 !== undefined) alturas.push({t: c.y2 + 6, pena: 45}, {t: c.y2 + 12 + c.h, pena: 60});
    for (const {t: t0, pena} of alturas) {
      const desl = pena;
      const t = clamp(t0, 24, 1080 - M - c.h);
      const cx: Caixa = {left: c.left - 3, top: t - 3, width: c.w + 6, height: c.h + 6};
      const custo = colocadas.reduce((sm, o) => sm + cobre(cx, {left: o.left, top: o.top, width: o.w, height: o.h}), 0) + evitar.reduce((sm, z) => sm + 2 * cobre(cx, z), 0) + desl;
      if (custo < menor) {
        menor = custo;
        top = t;
      }
      if (custo === desl) break;
    }
    // ainda em cima do HUD: desce logo abaixo dele
    for (const z of evitar) if (z.top <= 0 && sobrepoe({left: c.left, top, width: c.w, height: c.h}, z)) top = Math.max(top, z.top + z.height + 6);
    colocadas.push({...c, top});
  }
  return (
    <>
      {colocadas.map((c) => (
        <div key={c.id} style={{position: 'absolute', left: c.left, top: c.top, width: c.w, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 3, opacity: c.vis, pointerEvents: 'none'}}>
          <div
            style={{
              background: '#f5e6c8', border: `5px solid ${c.cor}`, outline: `3px solid ${TINTA}`, borderRadius: 10, padding: '0px 12px', fontFamily: FONTE, fontWeight: 800,
              fontSize: fs, lineHeight: 1.2, color: '#2a1a0e', whiteSpace: 'nowrap', boxShadow: '0 5px 0 rgba(0,0,0,0.45)',
            }}
          >
            {c.nome}
          </div>
          {c.disfarce ? (
            <div style={{background: '#b91c1c', color: '#fff', fontFamily: FONTE, fontWeight: 800, fontSize: Math.round(fs * 0.72), padding: '1px 10px', borderRadius: 8, border: `2px solid ${TINTA}`, whiteSpace: 'nowrap'}}>
              na verdade: {c.disfarce}
            </div>
          ) : null}
        </div>
      ))}
    </>
  );
};
