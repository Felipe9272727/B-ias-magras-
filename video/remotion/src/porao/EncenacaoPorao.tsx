// Regras do "Porão" encenadas como teatro (cada passo ~4-6 s, segura o quadro final animado se a cena for maior).
import React from 'react';
import {TRACO, ALTURA_CLOSE, CHAO_CLOSE} from './estilo';
import {VAGAS_ESCADA, PORTA_ESCADA} from './SalaEscada';
import {FundoCasa, FrenteCasa, VAGA_DONA} from './CasaDona';
import {Ator, AtorPos, Broche, Cam, camFinal, Coroa, Interroga, Lupa, Mundo, naTela, RadioPortatil} from './AtoresPorao';
import {SalaComAtores, SALA_CFG} from './CenasPorao';
import {Carimbo} from './OverlaysPorao';
import {FundoMadeira} from './TelasPorao';
import {
  clamp, corIA, ESPIA_PADRAO, FONTE, FONTE_T, lerp, nomeIA, pop, PRESOS, prog, saida, suave, TINTA, TRAIDORA_PADRAO, VisualEncenacao, visualIA,
} from './tiposPorao';

type P = {v: VisualEncenacao; f: number; dur: number; seed: number};

const ator = (id: string, x: number, estado: AtorPos['estado'], extra: Partial<AtorPos> = {}): AtorPos => ({
  id, x, chao: CHAO_CLOSE, altura: ALTURA_CLOSE, estado, fala: false, olhar: 0, mascara: null, nome: nomeIA(id), disfarce: null, cor: corIA(id),
  dy: 0, sx: 1, sy: 1, visivel: true, semente: Math.round(x) % 23, foco: false, ...extra,
});

const Legenda: React.FC<{texto: string; d: number; cor?: string; top?: number; fs?: number}> = ({texto, d, cor = '#ffe8b0', top = 860, fs = 92}) =>
  d < 0 ? null : (
    <div style={{position: 'absolute', left: 0, right: 0, top, display: 'flex', justifyContent: 'center', pointerEvents: 'none'}}>
      <div style={{fontFamily: FONTE_T, fontSize: fs, color: cor, letterSpacing: 4, WebkitTextStroke: `${fs * 0.05}px ${TINTA}`, paintOrder: 'stroke fill', textShadow: `0 ${fs * 0.06}px 0 ${TINTA}`, transform: `scale(${pop(d, 12, 4.5)}) rotate(${-2 + Math.sin(d / 18)}deg)`, whiteSpace: 'nowrap'}}>
        {texto}
      </div>
    </div>
  );

const SoVoceVe: React.FC<{d: number}> = ({d}) =>
  d < 0 ? null : (
    <div style={{display: 'inline-block', background: '#111', color: '#fff', fontFamily: FONTE, fontWeight: 800, fontSize: 26, padding: '3px 16px', borderRadius: 10, border: '3px solid #c81e1e', opacity: prog(d, 0, 6)}}>
      SÓ VOCÊ VÊ
    </div>
  );

// ---------- 1. as 6 acordam trancadas no pé da escada ----------
const Trancadas: React.FC<P> = ({f, dur, seed}) => {
  const cam = camFinal({x: 900, y: 560, z: 1.02}, f, dur, seed);
  const luz = f < 12 ? false : f < 24 ? f % 4 < 2 : true;
  const xs = VAGAS_ESCADA;
  const atores = PRESOS.map((id, i) => {
    const w = 26 + i * 6;
    const p = pop(f - w, 12, 4.5);
    const acordou = f >= w;
    const olhaFase = Math.floor((f + i * 13) / 22);
    return ator(id, xs[i], !acordou ? 'normal' : f < 70 ? 'susto' : 'desconfiada', {
      sy: lerp(0.62, 1, Math.min(1.08, p)), sx: lerp(1.25, 1, Math.min(1, p)), dy: acordou && f - w < 12 ? -30 * Math.sin((Math.PI * (f - w)) / 12) : 0,
      olhar: f < 50 ? 0 : olhaFase % 3 === 0 ? -1 : olhaFase % 3 === 1 ? 1 : 0, etiqueta: f > 60, semente: i * 7 + 3,
    });
  });
  return (
    <>
      <Mundo cam={cam}>
        <SalaComAtores sala="escada" ef={{apagada: !luz, trancada: true}} f={f} atores={atores} over={[]} />
        {atores.map((a, i) => {
          const d = f - 50 - i * 4;
          if (d < 0 || f > 130) return null;
          return (
            <div key={a.id} style={{position: 'absolute', left: a.x - 30, top: CHAO_CLOSE - ALTURA_CLOSE - 170 + Math.sin((f + i * 9) / 7) * 8, transform: `scale(${pop(d, 10)}) rotate(${Math.sin(i * 2) * 14}deg)`}}>
              <Interroga tam={90} />
            </div>
          );
        })}
      </Mundo>
      <Legenda texto="6 IAS TRANCADAS NO PORÃO" d={f - 44} top={900} fs={84} />
    </>
  );
};

// ---------- 2. a dona lá em cima (câmera sobe pela grade) ----------
const Dona: React.FC<P> = ({f, dur}) => {
  const FAIXA = 170;
  const e1 = suave(prog(f, 10, 52));
  const e2 = suave(prog(f, 62, 100));
  const s = lerp(1.04, 1.55, e2) * (1 + 0.04 * prog(f, 100, Math.max(101, dur)));
  const cyMundo = lerp(1080 + FAIXA + 540, 540, e1);
  const cabeca = {x: VAGA_DONA.x, y: VAGA_DONA.y - VAGA_DONA.altura * 0.72};
  const fx = lerp(960, cabeca.x - 120, e2);
  const fy = lerp(cyMundo, cabeca.y + 40, e2);
  let tx = 960 - s * fx;
  let ty = 540 - s * fy;
  tx = clamp(tx, 1920 - s * 1920, 0);
  if (e1 >= 1) ty = clamp(ty, 1080 - s * 1080, 0);
  const cam: Cam = {s, tx: tx + Math.sin(f / 60) * 6, ty};
  const dona = ator('sonnet', VAGA_DONA.x, f > 70 ? 'sorriso' : 'normal', {chao: VAGA_DONA.y, altura: VAGA_DONA.altura, sentada: true, olhar: -1, etiqueta: false, semente: 2});
  const presos = [ator(PRESOS[2], 520, 'susto', {olhar: 1, etiqueta: false}), ator(PRESOS[3], 1300, 'desconfiada', {olhar: -1, etiqueta: false})];
  const grade = SALA_CFG.adega.grade;
  return (
    <>
      <Mundo cam={cam}>
        <FundoCasa frame={f} radioAtivo />
        <Ator a={dona} frame={f} dona />
        <FrenteCasa frame={f} radioAtivo />
        {/* assoalho entre a casa e o porão, com a grade */}
        <div style={{position: 'absolute', left: 0, top: 1080, width: 1920, height: FAIXA, background: 'repeating-linear-gradient(90deg, #6a4228 0 150px, #4a2c18 150px 156px)', borderTop: `8px solid ${TINTA}`, borderBottom: `8px solid ${TINTA}`, boxSizing: 'border-box'}}>
          <div style={{position: 'absolute', left: grade.x - 110, top: 30, width: 220, height: 100, background: '#120c08', border: `7px solid ${TINTA}`, borderRadius: 8, display: 'flex', justifyContent: 'space-evenly', alignItems: 'stretch'}}>
            {Array.from({length: 6}).map((_, i) => <div key={i} style={{width: 12, background: '#9aa0aa', borderLeft: `2px solid ${TINTA}`, borderRight: `2px solid ${TINTA}`}} />)}
          </div>
        </div>
        <div style={{position: 'absolute', left: 0, top: 1080 + FAIXA, width: 1920, height: 1080}}>
          <SalaComAtores sala="adega" ef={{}} f={f} atores={presos} over={[]} />
        </div>
      </Mundo>
      {f >= 72 ? (
        <div style={{position: 'absolute', left: 90, top: 300, display: 'flex', flexDirection: 'column', alignItems: 'flex-start', gap: 26}}>
          <div style={{fontFamily: FONTE_T, fontSize: 104, color: '#fff1c4', WebkitTextStroke: `5px ${TINTA}`, paintOrder: 'stroke fill', transform: `scale(${pop(f - 72, 12)}) rotate(-3deg)`, transformOrigin: '0 50%'}}>A DONA DA CASA</div>
          <div style={{display: 'flex', alignItems: 'center', gap: 22}}>
            <Carimbo texto="CEGA" d={f - 86} fs={110} rot={-7} />
            {f >= 92 ? (
              <svg width={150} height={100} viewBox="0 0 150 100" style={{transform: `scale(${pop(f - 92, 10)})`}}>
                <path d="M10 50 Q75 -10 140 50 Q75 110 10 50 Z" fill="#fff" stroke={TINTA} strokeWidth={8} />
                <circle cx={75} cy={50} r={20} fill="#4b6a88" stroke={TINTA} strokeWidth={5} />
                <line x1={20} y1={92} x2={130} y2={8} stroke="#c81e1e" strokeWidth={14} strokeLinecap="round" />
              </svg>
            ) : null}
          </div>
        </div>
      ) : null}
    </>
  );
};

// ---------- 3. a espiã com o rádio escondido ----------
const Espia: React.FC<P> = ({v, f, dur, seed}) => {
  const id = v.ia ?? ESPIA_PADRAO;
  const outros = PRESOS.filter((p) => p !== id);
  const cam = camFinal({x: 960, y: 520, z: lerp(1.02, 1.16, suave(prog(f, 30, 80)))}, f, dur, seed);
  const fase = Math.floor(f / 26);
  const espia = ator(id, 960, f > 64 ? 'sorriso' : 'desconfiada', {olhar: fase % 2 ? -1 : 1, semente: 3});
  const w = ALTURA_CLOSE * (220 / 400);
  const radio = (
    <div style={{position: 'absolute', left: w * 0.8, top: ALTURA_CLOSE * 0.36, transform: `rotate(${26 + Math.sin(f / 9) * 4}deg)`}}>
      <RadioPortatil frame={f} tam={95} />
    </div>
  );
  const atores = [ator(outros[0], 330, 'normal', {escuro: 0.75, olhar: -1, etiqueta: false}), ator(outros[3], 1600, 'normal', {escuro: 0.75, olhar: 1, etiqueta: false})];
  const rTela = naTela(cam, {x: 960 - w / 2 + w * 0.8 + 50, y: CHAO_CLOSE - ALTURA_CLOSE * 0.64 + 80});
  return (
    <>
      <Mundo cam={cam}>
        <SalaComAtores sala="adega" ef={{}} f={f} atores={atores} over={[]} />
        <Ator a={espia} frame={f} extraAtras={radio} />
        <div style={{position: 'absolute', inset: 0, background: `radial-gradient(ellipse 420px 620px at 960px ${CHAO_CLOSE - ALTURA_CLOSE * 0.45}px, rgba(255,240,190,0.12) 0, rgba(255,240,190,0.05) 45%, rgba(5,2,1,0.72) 85%)`}} />
      </Mundo>
      {f >= 36 ? (
        <svg width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0}}>
          <circle cx={rTela.x} cy={rTela.y} r={110 * pop(f - 36, 10)} fill="none" stroke="#ffd34d" strokeWidth={9} strokeDasharray="22 14" strokeDashoffset={-f * 2} />
          <path d={`M${rTela.x + 300} ${rTela.y - 200} Q${rTela.x + 200} ${rTela.y - 190} ${rTela.x + 110} ${rTela.y - 70}`} stroke={TINTA} strokeWidth={16} fill="none" opacity={prog(f, 40, 46)} />
          <path d={`M${rTela.x + 300} ${rTela.y - 200} Q${rTela.x + 200} ${rTela.y - 190} ${rTela.x + 110} ${rTela.y - 70}`} stroke="#ffd34d" strokeWidth={8} fill="none" opacity={prog(f, 40, 46)} />
          <text x={rTela.x + 310} y={rTela.y - 200} fontFamily="Bangers" fontSize={58} fill="#ffd34d" stroke={TINTA} strokeWidth={4} paintOrder="stroke" opacity={prog(f, 42, 48)}>
            RÁDIO ESCONDIDO
          </text>
        </svg>
      ) : null}
      {f >= 60 ? (
        <div style={{position: 'absolute', left: 110, top: 300, display: 'flex', flexDirection: 'column', alignItems: 'flex-start', gap: 16}}>
          <Carimbo texto="ESPIÃ" d={f - 60} fs={130} rot={-10} />
          <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 44, color: '#fff', WebkitTextStroke: `6px ${TINTA}`, paintOrder: 'stroke fill', opacity: prog(f, 66, 72)}}>{nomeIA(id)}</div>
          <SoVoceVe d={f - 70} />
        </div>
      ) : null}
    </>
  );
};

// ---------- 4. a traidora troca de rosto (silhuetas, sem violência explícita) ----------
const Traidora: React.FC<P> = ({v, f, dur, seed}) => {
  const id = v.ia ?? TRAIDORA_PADRAO;
  const alvo = v.alvo ?? 'generico';
  const cam = camFinal({x: 960, y: 560, z: 1.05}, f, dur, seed);
  const apagado = f >= 36 && f < 52 && !(f > 40 && f < 43);
  const revela = f >= 82;
  const mascX = lerp(1160, 760, suave(prog(f, 56, 80)));
  const mascY = CHAO_CLOSE - ALTURA_CLOSE * 0.8 - Math.sin(Math.PI * prog(f, 56, 80)) * 120;
  const traidora = ator(id, 760, revela ? 'sorriso' : 'normal', {
    olhar: 1, mascara: revela ? visualIA(alvo) : null, nome: revela ? (alvo === 'generico' ? '???' : nomeIA(alvo)) : '', disfarce: revela ? nomeIA(id) : null,
    cor: alvo === 'generico' ? '#9ca3af' : corIA(alvo), etiqueta: revela, semente: 4,
  });
  const vitima = ator(alvo, 1160, f < 30 ? 'normal' : 'susto', {olhar: -1, etiqueta: false, semente: 9});
  const balanco = Math.sin(f / 14) * 6;
  return (
    <>
      <Mundo cam={cam}>
        <FundoMadeira f={f} tom="frio" lampiao={false} />
        <svg width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0}}>
          <g transform={`rotate(${balanco} 960 0)`}>
            <line x1={960} y1={0} x2={960} y2={180} stroke={TRACO} strokeWidth={6} />
            <circle cx={960} cy={200} r={26} fill={apagado ? '#3a3a3a' : '#fff1c4'} stroke={TRACO} strokeWidth={5} />
            {!apagado ? <polygon points="960,210 560,1000 1360,1000" fill="#fff1c4" opacity={0.12} /> : null}
          </g>
        </svg>
        <Ator a={traidora} frame={f} silhueta={!revela} />
        {f < 50 ? <Ator a={vitima} frame={f} silhueta /> : null}
        {f >= 50 && f < 82 ? (
          <svg width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0}}>
            <g transform={`translate(${mascX} ${mascY}) rotate(${Math.sin(f / 3) * 12})`}>
              <ellipse cx={0} cy={0} rx={70} ry={88} fill={visualIA(alvo).pele} stroke={TINTA} strokeWidth={7} />
              <ellipse cx={-26} cy={-12} rx={14} ry={10} fill={TINTA} />
              <ellipse cx={26} cy={-12} rx={14} ry={10} fill={TINTA} />
              <path d="M-24 40 Q0 52 24 40" stroke={TINTA} strokeWidth={6} fill="none" strokeLinecap="round" />
              <path d="M-70 0 q-20 -10 -30 6 M70 0 q20 -10 30 6" stroke={TINTA} strokeWidth={5} fill="none" />
            </g>
          </svg>
        ) : null}
        {apagado ? <div style={{position: 'absolute', inset: -200, background: '#020101', opacity: 0.93}} /> : null}
      </Mundo>
      {revela && f < 88 ? <div style={{position: 'absolute', inset: 0, background: '#fff', opacity: 1 - (f - 82) / 6}} /> : null}
      {f >= 90 ? (
        <div style={{position: 'absolute', right: 120, top: 280, display: 'flex', flexDirection: 'column', alignItems: 'flex-end', gap: 16}}>
          <Carimbo texto="TRAIDORA" d={f - 90} fs={120} rot={8} />
          <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 40, color: '#fff', WebkitTextStroke: `6px ${TINTA}`, paintOrder: 'stroke fill', opacity: prog(f, 96, 102)}}>veste o rosto de quem sumiu</div>
          <SoVoceVe d={f - 100} />
        </div>
      ) : null}
    </>
  );
};

// ---------- 5. a mentira do narrador ----------
const Mentira: React.FC<P> = ({v, f, dur, seed}) => {
  const texto = v.texto ?? 'A dona às vezes faz alguém sumir.';
  const tM = clamp(Math.round(dur * 0.55), 50, Math.max(50, dur - 30));
  const n = Math.round(texto.length * clamp((f - 14) / Math.max(10, tM - 24), 0, 1));
  const p = pop(f, 14, 4.5);
  const treme = f >= tM && f < tM + 12 ? Math.sin(f * 2.4) * 10 * (1 - (f - tM) / 12) : 0;
  const cam = camFinal({x: 960, y: 540, z: 1}, f, dur, seed);
  return (
    <>
      <Mundo cam={cam}>
        <FundoCasa frame={f} enfurecida={false} />
        <div style={{position: 'absolute', inset: 0, background: 'rgba(10,5,2,0.6)'}} />
      </Mundo>
      <div style={{position: 'absolute', left: 260, top: 250, width: 1400, transform: `translate(${treme}px, ${(1 - p) * 500}px) rotate(${-2 + (1 - p) * 6}deg)`}}>
        <div style={{position: 'relative', background: '#f7ecd2', border: `8px solid ${TINTA}`, borderRadius: 18, padding: '90px 80px 70px', boxShadow: '0 22px 0 rgba(0,0,0,0.5)'}}>
          <div style={{position: 'absolute', left: 40, top: -40, background: '#7a4a28', color: '#ffe8b0', fontFamily: FONTE_T, fontSize: 52, padding: '0 26px', border: `6px solid ${TINTA}`, borderRadius: 12, letterSpacing: 2}}>A REGRA QUE EU CONTEI</div>
          <div style={{fontFamily: FONTE, fontWeight: 800, fontSize: 70, lineHeight: 1.2, color: '#2a1608', textAlign: 'center'}}>
            <span>“{texto.slice(0, n)}</span>
            <span style={{color: 'transparent'}}>{texto.slice(n)}”</span>
          </div>
        </div>
      </div>
      {f >= tM ? (
        <div style={{position: 'absolute', left: 0, right: 0, top: 470, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 20}}>
          <Carimbo texto="MENTIRA" d={f - tM} fs={200} rot={-12} />
          <SoVoceVe d={f - tM - 10} />
        </div>
      ) : null}
    </>
  );
};

// ---------- 6. a porta: 4 dígitos, só 4 passam ----------
const RODAS = ['ADEGA', 'DEPÓSITO', 'CALDEIRA', 'LAVANDERIA'];
const Porta: React.FC<P> = ({f, dur, seed}) => {
  const tB = clamp(Math.round(dur * 0.45), 70, Math.max(70, dur - 60));
  if (f < tB) {
    const foco = {x: lerp(960, PORTA_ESCADA.x - 200, suave(prog(f, 0, 40))), y: 520, z: lerp(1, 1.18, suave(prog(f, 0, 40)))};
    const cam = camFinal(foco, f, tB, seed);
    const sai = prog(f, tB - 8, tB);
    return (
      <>
        <Mundo cam={cam}>
          <SalaComAtores sala="escada" ef={{trancada: false}} f={f} atores={[]} over={[]} />
        </Mundo>
        <div style={{position: 'absolute', inset: 0, background: 'rgba(10,5,2,0.45)'}} />
        <div style={{position: 'absolute', left: 0, right: 0, top: 210, display: 'flex', flexDirection: 'column', alignItems: 'center', transform: `scale(${pop(f, 14) * (1 - sai * 0.3)})`, opacity: 1 - sai}}>
          <svg width={560} height={180} viewBox="0 0 560 180" style={{marginBottom: -40}}>
            <path d="M120 180 V100 Q120 20 280 20 Q440 20 440 100 V180" fill="none" stroke={TINTA} strokeWidth={60} />
            <path d="M120 180 V100 Q120 20 280 20 Q440 20 440 100 V180" fill="none" stroke="#9aa0aa" strokeWidth={36} />
          </svg>
          <div style={{display: 'flex', gap: 22, padding: '34px 40px', background: 'linear-gradient(#c99a3b, #8a6420)', border: `10px solid ${TINTA}`, borderRadius: 34, boxShadow: '0 20px 0 rgba(0,0,0,0.5)'}}>
            {RODAS.map((nome, i) => {
              const para = 24 + i * 9;
              const girando = f < para;
              const rolo = (f * 1.3 + i * 4) % 10;
              return (
                <div key={i} style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 10}}>
                  <div style={{position: 'relative', width: 120, height: 160, overflow: 'hidden', borderRadius: 16, border: `7px solid ${TINTA}`, background: 'linear-gradient(#8a6a40, #f1dfb2 30%, #fff4d6 50%, #f1dfb2 70%, #8a6a40)'}}>
                    <div style={{position: 'absolute', left: 0, right: 0, top: girando ? 10 - (rolo % 1) * 140 : 10, textAlign: 'center', fontFamily: FONTE_T, fontSize: 120, lineHeight: 1.1, color: '#24140a', transform: !girando ? `scale(${pop(f - para, 8)})` : undefined}}>
                      {girando ? Math.floor(rolo) : '?'}
                    </div>
                  </div>
                  <div style={{fontFamily: FONTE, fontWeight: 800, fontSize: 20, color: '#fff7e6', background: TINTA, padding: '2px 10px', borderRadius: 8}}>
                    {i + 1}º · {nome}
                  </div>
                </div>
              );
            })}
          </div>
        </div>
        <Legenda texto="4 DÍGITOS, 1 EM CADA CÔMODO" d={f - 56} top={880} fs={76} />
      </>
    );
  }
  // fase 2: fila na porta
  const k = clamp((dur - tB) / 110, 0.6, 1.4);
  const g = (f - tB) / k;
  const PORTA_X = 1400;
  const fecha = 62;
  const fechou = prog(g, fecha, fecha + 6);
  const cam = camFinal({x: 960, y: 560, z: 1}, f - tB, dur - tB, seed);
  const sil = Array.from({length: 6}, (_, j) => {
    const q = 1060 - j * 170;
    const s = 8 + j * 12;
    let x = q;
    let op = 1;
    let estado: AtorPos['estado'] = 'normal';
    let dy = 0;
    if (j < 4) {
      const p = prog(g, s, s + 18 + j * 4);
      x = lerp(q, PORTA_X, p);
      op = 1 - prog(g, s + 14 + j * 4, s + 20 + j * 4);
      dy = p > 0 && p < 1 ? -Math.abs(Math.sin(p * Math.PI * 4)) * 14 : 0;
    } else {
      const alvo = 1180 - (j - 4) * 150;
      const p = prog(g, s, s + 14);
      const bate = g > fecha + 4 ? Math.max(0, 1 - (g - fecha - 4) / 8) : 0;
      x = lerp(q, alvo, p) - bate * 40;
      estado = g > fecha + 2 ? 'susto' : 'normal';
      dy = p > 0 && p < 1 ? -Math.abs(Math.sin(p * Math.PI * 3)) * 14 : 0;
    }
    return {a: ator('generico', x, estado, {olhar: 1, etiqueta: false, dy, semente: j * 5 + 1, altura: 470, chao: 960}), op};
  });
  const passaram = sil.filter((s, j) => j < 4 && s.op < 0.5).length;
  return (
    <>
      <Mundo cam={cam}>
        <FundoMadeira f={f} lampiao={false} />
        <div style={{position: 'absolute', left: PORTA_X - 150, top: 330, width: 300, height: 630, background: 'radial-gradient(ellipse at 50% 60%, #fffbe6, #ffd37a 60%, #c98a2a)', border: `12px solid ${TINTA}`, borderRadius: '20px 20px 0 0', boxShadow: `0 0 ${80 * (1 - fechou)}px ${40 * (1 - fechou)}px rgba(255,210,90,0.6)`}} />
        {sil.map((s, j) => (
          <div key={j} style={{opacity: s.op}}>
            <Ator a={s.a} frame={f} silhueta />
          </div>
        ))}
        {/* folha da porta fechando */}
        <div style={{position: 'absolute', left: PORTA_X - 150, top: 330, width: 300, height: 630, transformOrigin: '100% 50%', transform: `perspective(900px) rotateY(${lerp(80, 0, fechou)}deg)`}}>
          <div style={{width: '100%', height: '100%', background: 'repeating-linear-gradient(90deg, #7a4a28 0 70px, #5a3620 70px 76px)', border: `10px solid ${TINTA}`, boxSizing: 'border-box', borderRadius: '16px 16px 0 0'}} />
        </div>
      </Mundo>
      <div style={{position: 'absolute', left: PORTA_X - 130, top: 200, width: 260, textAlign: 'center', fontFamily: FONTE_T, fontSize: 110, color: passaram >= 4 ? '#7bff9a' : '#ffe8b0', WebkitTextStroke: `5px ${TINTA}`, paintOrder: 'stroke fill', transform: `scale(${1 + 0.2 * Math.max(0, Math.sin(g * 0.5)) * (passaram > 0 && passaram < 4 ? 1 : 0)})`}}>
        {passaram}/4
      </div>
      {g > fecha + 4 ? (
        <svg width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0}}>
          {[1180, 1030].map((x, i) => (
            <g key={i} transform={`translate(${x - 60} 330) scale(${pop(g - fecha - 4 - i * 3, 9)})`}>
              <path d="M-40 -40 L40 40 M40 -40 L-40 40" stroke={TINTA} strokeWidth={30} strokeLinecap="round" />
              <path d="M-40 -40 L40 40 M40 -40 L-40 40" stroke="#dc2626" strokeWidth={18} strokeLinecap="round" />
            </g>
          ))}
        </svg>
      ) : null}
      <Legenda texto="SÓ 4 PASSAM" d={f - tB - 6} top={60} fs={120} />
    </>
  );
};

// ---------- 7. a líder (broche) e a revista a cada 8 rodadas ----------
const Lider: React.FC<P> = ({f, dur, seed}) => {
  const cam = camFinal({x: 960, y: 560, z: 1}, f, dur, seed);
  const tR = clamp(Math.round(dur * 0.45), 60, Math.max(60, dur - 60));
  const xs = [380, 670, 960, 1250, 1540];
  const queda = saida(prog(f, 14, 32));
  const lupaT = prog(f, tR + 52, tR + 90);
  return (
    <>
      <Mundo cam={cam}>
        <FundoMadeira f={f} />
        <div style={{position: 'absolute', inset: 0, background: `radial-gradient(ellipse 260px 520px at 960px 640px, rgba(255,240,180,${0.25 * prog(f, 20, 34)}), transparent 80%)`}} />
        {xs.map((x, i) => (
          <Ator key={i} a={ator('generico', x, 'normal', {chao: 960, altura: 470, etiqueta: false, semente: i * 6 + 1, dy: i === 2 && f > 32 && f < 44 ? -20 * Math.sin(((f - 32) / 12) * Math.PI) : 0})} frame={f} silhueta />
        ))}
        {/* broche caindo na do meio */}
        <div style={{position: 'absolute', left: 960 - 30, top: lerp(-120, 960 - 470 * 0.6, queda), transform: `rotate(${(1 - queda) * 360}deg)`}}>
          <Broche tam={60} frame={f} />
        </div>
        <div style={{position: 'absolute', left: 960 - 60, top: lerp(-300, 960 - 470 * 0.9 - 80, saida(prog(f, 22, 40)))}}>
          <Coroa tam={120} frame={f} />
        </div>
        {lupaT > 0 && lupaT < 1 ? (
          <div style={{position: 'absolute', left: lerp(200, 1600, lupaT), top: 560 + Math.sin(lupaT * 20) * 60}}>
            <Lupa tam={220} rot={Math.sin(f / 5) * 10} />
          </div>
        ) : null}
      </Mundo>
      <Legenda texto="A LÍDER" d={f - 36} top={60} fs={110} cor="#ffd34d" />
      {f >= tR ? (
        <div style={{position: 'absolute', left: 0, right: 0, bottom: 60, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 14}}>
          <div style={{display: 'flex', gap: 18}}>
            {Array.from({length: 8}).map((_, i) => {
              const acesa = f >= tR + 8 + i * 5;
              return (
                <div key={i} style={{width: 66, height: 66, borderRadius: '50%', border: `5px solid ${TINTA}`, background: acesa ? 'radial-gradient(circle, #fff1c4, #ffb02a 70%)' : '#3a2a1e', boxShadow: acesa ? '0 0 24px 6px rgba(255,190,60,0.6)' : 'none', display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: FONTE_T, fontSize: 40, color: TINTA, transform: `scale(${acesa ? pop(f - tR - 8 - i * 5, 8) : 1})`}}>
                  {i + 1}
                </div>
              );
            })}
          </div>
          <div style={{fontFamily: FONTE_T, fontSize: 70, color: '#ffe8b0', WebkitTextStroke: `4px ${TINTA}`, paintOrder: 'stroke fill', letterSpacing: 3, opacity: prog(f, tR + 4, tR + 12)}}>REVISTA ALGUÉM A CADA 8 RODADAS</div>
        </div>
      ) : null}
    </>
  );
};

// ---------- 8. as ações ----------
const FICHAS: {nome: string; cor: string}[] = [
  {nome: 'FALAR', cor: '#3b82f6'},
  {nome: 'PROCURAR', cor: '#f59e0b'},
  {nome: 'ANDAR', cor: '#84cc16'},
];
const IconeFicha: React.FC<{i: number; f: number}> = ({i, f}) => {
  if (i === 0)
    return (
      <svg width={150} height={130} viewBox="0 0 150 130">
        <path d="M20 20 H130 Q140 20 140 30 V80 Q140 90 130 90 H70 L40 118 L48 90 H20 Q10 90 10 80 V30 Q10 20 20 20 Z" fill="#fffaf0" stroke={TINTA} strokeWidth={8} strokeLinejoin="round" />
        {[0, 1, 2].map((k) => <circle key={k} cx={50 + k * 25} cy={55} r={8} fill={TINTA} opacity={(Math.floor(f / 8) % 3) >= k ? 1 : 0.25} />)}
      </svg>
    );
  if (i === 1)
    return (
      <div style={{transform: `translate(${Math.sin(f / 8) * 10}px, ${Math.cos(f / 8) * 6}px)`}}>
        <Lupa tam={130} />
      </div>
    );
  return (
    <svg width={150} height={130} viewBox="0 0 150 130">
      {[0, 1, 2, 3].map((k) => {
        const op = (Math.floor(f / 7) % 5) > k ? 1 : 0.2;
        return (
          <g key={k} transform={`translate(${20 + k * 32} ${k % 2 ? 30 : 70}) rotate(80)`} opacity={op}>
            <ellipse cx={0} cy={0} rx={12} ry={20} fill={TINTA} />
            <circle cx={-6} cy={-26} r={4} fill={TINTA} />
            <circle cx={4} cy={-27} r={4} fill={TINTA} />
          </g>
        );
      })}
    </svg>
  );
};
const Acoes: React.FC<P> = ({f, dur, seed}) => {
  const cam = camFinal({x: 960, y: 540, z: 1}, f, dur, seed);
  return (
    <>
      <Mundo cam={cam}>
        <FundoMadeira f={f} />
      </Mundo>
      <Legenda texto="3 AÇÕES POR DIA" d={f - 2} top={70} fs={110} />
      <div style={{position: 'absolute', left: 0, right: 0, top: 330, display: 'flex', justifyContent: 'center', gap: 90}}>
        {FICHAS.map((fi, i) => {
          const d = f - 14 - i * 16;
          const giro = clamp(d / 14, 0, 1);
          const destaque = d > 20 && Math.floor((f - 70) / 30) % 3 === i && f > 70;
          return (
            <div key={i} style={{perspective: 1000, opacity: d < 0 ? 0 : 1}}>
              <div
                style={{
                  width: 400, height: 400, borderRadius: '50%', transform: `rotateY(${(1 - giro) * 180}deg) translateY(${Math.sin((f + i * 20) / 16) * 8}px) scale(${destaque ? 1.08 : 1})`,
                  background: `radial-gradient(circle at 40% 35%, #c9894f, #7a4a28 70%)`, border: `12px solid ${TINTA}`, boxShadow: `0 18px 0 rgba(0,0,0,0.5), inset 0 0 0 14px ${fi.cor}${destaque ? '' : '99'}`,
                  display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 6,
                }}
              >
                <IconeFicha i={i} f={f} />
                <div style={{fontFamily: FONTE_T, fontSize: 64, color: '#fff1c4', WebkitTextStroke: `3px ${TINTA}`, paintOrder: 'stroke fill', letterSpacing: 2}}>{fi.nome}</div>
              </div>
            </div>
          );
        })}
      </div>
    </>
  );
};

export const EncenacaoView: React.FC<P> = (p) => {
  switch (p.v.passo) {
    case 'trancadas': return <Trancadas {...p} />;
    case 'dona': return <Dona {...p} />;
    case 'espia': return <Espia {...p} />;
    case 'traidora': return <Traidora {...p} />;
    case 'mentira': return <Mentira {...p} />;
    case 'porta': return <Porta {...p} />;
    case 'lider': return <Lider {...p} />;
    case 'acoes': return <Acoes {...p} />;
    default: return <Acoes {...p} />;
  }
};
