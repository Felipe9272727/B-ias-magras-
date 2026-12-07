// Overlays do "Porão": balão de fala (HQ), pensamento (nuvem), rádio (listrado com chiado), grito da dona,
// selo, meme, número-chave, segredo "SÓ VOCÊ VÊ", pista em close, indicador de narração e faixa de capítulo.
// Todos recebem `d` (quadro local desde o início do overlay) e respeitam o próprio `dur` (entram e saem dentro dele).
import React from 'react';
import {Gif} from '@remotion/gif';
import {staticFile} from 'remotion';
import {TRACO, ruido} from './estilo';
import {
  Caixa, clamp, corIA, estimaLinhas, FONTE, FONTE_T, lerp, MemeInfo, nomeIA, NOME_SALA, pop, prog, Pt, sobrepoe, TINTA, vidaOverlay,
} from './tiposPorao';

// ---------- posicionamento de balões ----------
export const caixaBalao = (anc: Pt | null, w: number, h: number, evitar: Caixa[], acima = 66): Caixa => {
  if (!anc) return {left: 960 - w / 2, top: 1080 - 80 - h, width: w, height: h};
  const top0 = clamp(anc.y - acima - h, 22, 1080 - h - 30);
  const l0 = clamp(anc.x - w * 0.4, 30, 1890 - w);
  // tenta ao lado dos obstáculos ou logo abaixo deles (sem descer sobre a cabeça de quem fala)
  const tenta = (obs: Caixa[]): Caixa | null => {
    const lefts = [l0];
    const tops = [top0];
    for (const b of obs) {
      lefts.push(clamp(b.left + b.width + 18, 30, 1890 - w), clamp(b.left - 18 - w, 30, 1890 - w));
      const t = b.top + b.height + 8;
      if (t > top0 && t + h <= anc.y - 12) tops.push(t);
    }
    const cands: Caixa[] = [];
    for (const t of tops) for (const l of lefts) cands.push({left: l, top: t, width: w, height: h});
    cands.sort((p, q) => Math.abs(p.left - l0) + 2 * Math.abs(p.top - top0) - (Math.abs(q.left - l0) + 2 * Math.abs(q.top - top0)));
    return cands.find((c) => !obs.some((b) => sobrepoe(c, b))) ?? null;
  };
  return tenta(evitar) ?? tenta(evitar.slice(0, 1)) ?? {left: l0, top: top0, width: w, height: h};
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

const Maquina: React.FC<{texto: string; d: number; dur: number}> = ({texto, d, dur}) => {
  const n = Math.round(texto.length * clamp((d - 2) / Math.max(6, dur * 0.42), 0, 1)); // frase inteira na tela antes da metade da fala
  return (
    <>
      <span>{texto.slice(0, n)}</span>
      {/* o resto fica reservado (sem contorno nem sombra: nada de "texto fantasma" cinza) */}
      <span style={{color: 'transparent', WebkitTextStroke: '0px transparent', textShadow: 'none'}}>{texto.slice(n)}</span>
    </>
  );
};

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
  <div style={{position: 'absolute', left: 24, top: -34, display: 'flex', alignItems: 'center', gap: 10, transform: 'rotate(-2.5deg)'}}>
    <div style={{background: cor, color: '#fff', fontFamily: FONTE_T, fontSize: 36, letterSpacing: 1.5, padding: '0 16px', border: `4px solid ${TINTA}`, borderRadius: 10, WebkitTextStroke: `1.5px ${TINTA}`, lineHeight: 1.2, boxShadow: '0 4px 0 rgba(0,0,0,0.45)'}}>
      {nome}
    </div>
    {sub ? <div style={{background: '#f5e6c8', color: TINTA, fontFamily: FONTE, fontWeight: 800, fontSize: 18, padding: '1px 10px', border: `3px solid ${TINTA}`, borderRadius: 8}}>{sub}</div> : null}
  </div>
);

// ---------- FALA (HQ) ----------
export const BalaoFala: React.FC<{ia: string; texto: string; d: number; dur: number; caixa: Caixa; anc: Pt | null; nome?: string; sub?: string}> = ({ia, texto, d, dur, caixa, anc, nome, sub}) => {
  const {fs, pad} = medidasFala(texto);
  const cor = corIA(ia);
  const p = pop(d, 13);
  const vida = vidaOverlay(d, dur, 3, 6);
  const {left, top, width: w, height: h} = caixa;
  const flutua = Math.sin(d / 14) * 3;
  const tailBaixo = !!anc && anc.y > top + h;
  const tailCima = !!anc && anc.y < top;
  const baseX = anc ? clamp(anc.x, left + 70, left + w - 70) : left + w / 2;
  const base = {x: baseX, y: tailBaixo ? top + h - 10 : top + 10};
  const tip = anc ? {x: lerp(baseX, anc.x, 0.88), y: tailBaixo ? Math.min(anc.y - 6, top + h + 150) : Math.max(anc.y + 6, top - 150)} : base;
  const sc = 0.25 + 0.75 * p;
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
            <Maquina texto={texto} d={d} dur={dur} />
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

export const BalaoPensa: React.FC<{ia: string; texto: string; d: number; dur: number; caixa: Caixa; anc: Pt | null; nome?: string}> = ({ia, texto, d, dur, caixa, anc, nome}) => {
  const {fs} = medidasFala(texto);
  const cor = corIA(ia);
  const p = pop(d, 15, 4.5);
  const vida = vidaOverlay(d, dur, 4, 6); // legível até o fim: só esmaece nos últimos 6 quadros
  const {left, top, width: w, height: h} = caixa;
  const R = 34;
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
            <Maquina texto={texto} d={d} dur={dur} />
          </div>
        </div>
        <div style={{position: 'absolute', left: 30, top: -24, display: 'flex', gap: 8, alignItems: 'center', transform: 'rotate(-2deg)'}}>
          <div style={{background: cor, color: '#fff', fontFamily: FONTE_T, fontSize: 32, padding: '0 14px', border: `4px solid ${TINTA}`, borderRadius: 18, WebkitTextStroke: `1.5px ${TINTA}`, lineHeight: 1.2}}>{nome ?? nomeIA(ia)}</div>
          <div style={{background: '#33204f', color: '#efe7ff', fontFamily: FONTE, fontWeight: 800, fontSize: 18, padding: '2px 12px', borderRadius: 14, border: `3px solid ${TINTA}`}}>pensando</div>
        </div>
      </div>
    </div>
  );
};

// ---------- RÁDIO (borda listrada, chiado, ondas) ----------
// texto do rádio grande e com contraste forte (creme com contorno escuro sobre fundo quase preto)
export const tamanhoRadio = (texto: string) => {
  const len = texto.length;
  const fs = len <= 60 ? 54 : len <= 120 ? 48 : len <= 180 ? 42 : 38;
  const w = len <= 45 ? 820 : 1000;
  const linhas = estimaLinhas(texto, w - 96, fs, 0.6);
  return {fs, w, h: Math.round(linhas * fs * 1.28 + 100)};
};

export const BalaoRadio: React.FC<{texto: string; d: number; dur: number; caixa: Caixa; anc: Pt | null; de?: string}> = ({texto, d, dur, caixa, anc, de = 'minimax'}) => {
  const {fs} = tamanhoRadio(texto);
  const vida = vidaOverlay(d, dur, 4, 6);
  const p = pop(d, 12);
  const {left, top, width: w, height: h} = caixa;
  const glitch = d % 23 < 2 ? (ruido(Math.floor(d / 23)) - 0.5) * 16 : 0;
  const listra = (d * 2) % 40;
  const raio = anc
    ? (() => {
        const bx = clamp(anc.x, left + 60, left + w - 60);
        const by = anc.y > top + h ? top + h : top;
        const n = 6;
        const pts = Array.from({length: n + 1}, (_, i) => {
          const t = i / n;
          const x = lerp(bx, anc.x, t) + (i % 2 ? 1 : -1) * (i > 0 && i < n ? 18 : 0);
          const y = lerp(by, anc.y, t);
          return `${x},${y}`;
        }).join(' ');
        return pts;
      })()
    : null;
  return (
    <div style={{position: 'absolute', inset: 0, opacity: vida}}>
      {raio ? (
        <svg width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0}}>
          <polyline points={raio} fill="none" stroke={TINTA} strokeWidth={12} strokeLinejoin="round" strokeDasharray="22 10" strokeDashoffset={-d * 3} />
          <polyline points={raio} fill="none" stroke="#ffcf5a" strokeWidth={5} strokeLinejoin="round" strokeDasharray="22 10" strokeDashoffset={-d * 3} />
        </svg>
      ) : null}
      <div style={{position: 'absolute', left: left + glitch, top, width: w, height: h, transform: `scale(${0.3 + 0.7 * p}) rotate(${(1 - p) * -4}deg)`, transformOrigin: '50% 50%'}}>
        <div
          style={{
            position: 'absolute', inset: 0, borderRadius: 18, border: '12px solid transparent', boxSizing: 'border-box',
            background: `linear-gradient(#0d130b, #0d130b) padding-box, repeating-linear-gradient(45deg, #111 0 14px, #f59e0b 14px 28px) border-box`,
            backgroundPosition: `0 0, ${listra}px 0`, boxShadow: `0 0 0 4px ${TINTA}, 0 12px 0 rgba(0,0,0,0.4)`, overflow: 'hidden',
          }}
        >
          {/* linhas de varredura e faixas de chiado */}
          <div style={{position: 'absolute', inset: 0, background: 'repeating-linear-gradient(0deg, rgba(255,255,255,0.03) 0 2px, transparent 2px 6px)'}} />
          {[0, 1].map((i) => {
            const y = ((ruido(Math.floor(d / 3) * 3 + i) * (h + 40)) | 0) - 20;
            return <div key={i} style={{position: 'absolute', left: 0, right: 0, top: y, height: 3 + 6 * ruido(i + d), background: 'rgba(200,255,190,0.08)'}} />;
          })}
          <div style={{position: 'absolute', left: 36, right: 30, top: 48, bottom: 20, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
            <div style={{fontFamily: FONTE, fontWeight: 800, fontSize: fs, lineHeight: 1.28, color: '#fff4cf', textAlign: 'center', WebkitTextStroke: `${Math.max(3, fs * 0.08)}px #000`, paintOrder: 'stroke fill', textShadow: '0 3px 0 #000'}}>
              <Maquina texto={texto} d={d} dur={dur} />
            </div>
          </div>
        </div>
        {/* cabeçalho com antena e ondas */}
        <div style={{position: 'absolute', left: 22, top: -30, display: 'flex', alignItems: 'center', gap: 10, transform: 'rotate(-2deg)'}}>
          <svg width={70} height={56} viewBox="0 0 70 56" style={{overflow: 'visible'}}>
            {[0, 1, 2].map((i) => {
              const t = ((d + i * 8) % 24) / 24;
              return <path key={i} d={`M${46 + t * 18} ${8 - t * 8} q${8 + t * 10} ${18 + t * 6} 0 ${36 + t * 16}`} stroke="#ffcf5a" strokeWidth={5} fill="none" opacity={1 - t} strokeLinecap="round" />;
            })}
            <rect x={6} y={18} width={34} height={36} rx={6} fill="#3f4a3a" stroke={TINTA} strokeWidth={4} />
            <path d="M30 18 L36 0" stroke={TINTA} strokeWidth={5} strokeLinecap="round" />
            <circle cx={23} cy={30} r={5} fill={d % 10 < 5 ? '#ef4444' : '#7f1d1d'} stroke={TINTA} strokeWidth={2} />
          </svg>
          <div style={{background: '#f59e0b', color: TINTA, fontFamily: FONTE_T, fontSize: 36, padding: '0 14px', border: `4px solid ${TINTA}`, borderRadius: 10, lineHeight: 1.2}}>RÁDIO</div>
          <div style={{background: '#f5e6c8', color: TINTA, fontFamily: FONTE, fontWeight: 800, fontSize: 19, padding: '1px 10px', border: `3px solid ${TINTA}`, borderRadius: 8}}>
            {nomeIA(de)} → a dona
          </div>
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
            <Maquina texto={texto.toUpperCase()} d={d * 1.4} dur={dur} />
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
export const Pista: React.FC<{area: string; texto: string; falsa?: boolean; d: number; dur: number; de: Pt}> = ({area, texto, falsa, d, dur, de}) => {
  const p = clamp(d / 18, 0, 1);
  const e = 1 - Math.pow(1 - p, 3);
  const sai = prog(d, dur - 8, dur);
  const x = lerp(de.x, 960, e);
  const y = lerp(de.y, 520, e);
  const s = lerp(0.12, 1, e) * (1 - sai * 0.4);
  const rotY = (1 - e) * 80 + Math.sin(d / 20) * 4;
  const rotZ = lerp(-20, falsa ? 3 : -3, e) + Math.sin(d / 25) * 1;
  const len = texto.length;
  const fs = len <= 40 ? 60 : len <= 90 ? 48 : 40;
  const fundo = falsa
    ? {background: '#fdf0f6', backgroundImage: 'repeating-linear-gradient(0deg, transparent 0 44px, #9cc0e8 44px 47px)', color: '#3b1d4a'}
    : {background: 'radial-gradient(ellipse at 50% 45%, #f0dcaa 0%, #e0c084 70%, #b98d4e 100%)', color: '#3a2210'};
  return (
    <div style={{position: 'absolute', inset: 0, pointerEvents: 'none', opacity: 1 - sai}}>
      <div style={{position: 'absolute', inset: 0, background: 'rgba(10,5,2,0.5)', opacity: e}} />
      <div style={{position: 'absolute', left: x - 430, top: y - 250, width: 860, height: 500, perspective: 1400}}>
        <div
          style={{
            position: 'absolute', inset: 0, transform: `scale(${s}) rotateY(${rotY}deg) rotateZ(${rotZ}deg)`, transformOrigin: '50% 50%',
            ...fundo, border: `6px solid ${TINTA}`, boxShadow: '0 26px 0 rgba(0,0,0,0.45)',
            clipPath: falsa ? undefined : 'polygon(0 4%, 6% 0, 18% 3%, 33% 0, 48% 2%, 64% 0, 80% 3%, 94% 0, 100% 5%, 98% 30%, 100% 55%, 97% 80%, 100% 96%, 85% 100%, 68% 97%, 50% 100%, 30% 97%, 12% 100%, 0 96%, 2% 70%, 0 45%, 3% 22%)',
            display: 'flex', alignItems: 'center', justifyContent: 'center', padding: '60px 70px', boxSizing: 'border-box',
          }}
        >
          <div style={{position: 'absolute', left: 30, top: 22, fontFamily: FONTE_T, fontSize: 34, letterSpacing: 2, color: falsa ? '#9d174d' : '#6b3f1a'}}>
            {falsa ? 'BILHETE QUE CAIU DA GRADE' : `PISTA · ${NOME_SALA[area] ?? area.toUpperCase()}`}
          </div>
          <div style={{fontFamily: FONTE, fontWeight: 800, fontSize: fs, lineHeight: 1.25, textAlign: 'center', transform: 'rotate(-1.5deg)'}}>{texto}</div>
          {!falsa ? <div style={{position: 'absolute', left: 30, bottom: 26, width: 90, height: 60, borderRadius: '50%', background: 'rgba(120,70,20,0.22)'}} /> : null}
        </div>
      </div>
      {falsa ? (
        <div style={{position: 'absolute', left: 960, top: 690, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 14}}>
          <Carimbo texto="FALSA" d={d - 24} fs={130} rot={-14} />
          {d >= 30 ? <div style={{background: '#111', color: '#fff', fontFamily: FONTE, fontWeight: 800, fontSize: 24, padding: '2px 16px', borderRadius: 8, opacity: prog(d, 30, 36)}}>só você vê: quem escreveu foi a dona</div> : null}
        </div>
      ) : (
        d >= 20 && (
          <div style={{position: 'absolute', left: 0, right: 0, top: 820, display: 'flex', justifyContent: 'center'}}>
            <Carimbo texto="PISTA VERDADEIRA" d={d - 20} cor="#15803d" fs={56} rot={-4} />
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
export const FaixaCapitulo: React.FC<{texto: string; d: number; dur: number}> = ({texto, d, dur}) => {
  if (d >= dur) return null;
  const p = pop(d, 14, 4.5);
  const sai = prog(d, dur - 10, dur);
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: 220, display: 'flex', justifyContent: 'center', pointerEvents: 'none'}}>
      <div style={{transform: `translateY(${-(1 - p) * 300 - sai * 400}px) rotate(${-2 + Math.sin(d / 10) * 1.5}deg)`, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
        <svg width={420} height={50} viewBox="0 0 420 50" style={{display: 'block'}}>
          <line x1={60} y1={0} x2={90} y2={50} stroke={TRACO} strokeWidth={6} />
          <line x1={360} y1={0} x2={330} y2={50} stroke={TRACO} strokeWidth={6} />
        </svg>
        <div style={{background: 'linear-gradient(#a86d3c, #7a4a28)', border: `7px solid ${TINTA}`, borderRadius: 14, padding: '6px 46px', boxShadow: '0 12px 0 rgba(0,0,0,0.45)', position: 'relative'}}>
          <div style={{fontFamily: FONTE, fontWeight: 800, fontSize: 22, color: '#f5e6c8', textAlign: 'center', letterSpacing: 4}}>CAPÍTULO</div>
          <div style={{fontFamily: FONTE_T, fontSize: 66, color: '#ffe8b0', WebkitTextStroke: `3px ${TINTA}`, paintOrder: 'stroke fill', letterSpacing: 2, textAlign: 'center', lineHeight: 1}}>{texto}</div>
          {[{l: 10, t: 10}, {r: 10, t: 10}, {l: 10, b: 10}, {r: 10, b: 10}].map((q, i) => (
            <div key={i} style={{position: 'absolute', left: q.l, right: q.r, top: q.t, bottom: q.b, width: 12, height: 12, borderRadius: '50%', background: '#4b4f58', border: `2px solid ${TINTA}`}} />
          ))}
        </div>
      </div>
    </div>
  );
};
