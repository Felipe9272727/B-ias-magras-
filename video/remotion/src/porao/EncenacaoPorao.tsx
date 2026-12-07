// Regras do "Porão" encenadas como teatro (cada passo ~4-6 s, segura o quadro final animado se a cena for maior).
import React from 'react';
import {TRACO, ALTURA_CLOSE, CHAO_CLOSE} from './estilo';
import {VAGAS_ESCADA, PORTA_ESCADA} from './SalaEscada';
import {FundoCasa, FrenteCasa, VAGA_DONA} from './CasaDona';
import {Ator, AtorPos, Broche, Cam, camFinal, Coroa, focoPlanos, Interroga, Lupa, Mundo, naTela, Plano, RadioPortatil, Rosto} from './AtoresPorao';
import {SalaComAtores, SALA_CFG} from './CenasPorao';
import {Area, CenarioPorao, centroArea, CHAO, LARG, TETO} from './CenarioPorao';
import {Carimbo} from './OverlaysPorao';
import {FundoMadeira} from './TelasPorao';
import {HudPoraoView} from './HudPorao';
import {Estado} from './Pessoa';
import {
  clamp, corIA, ESPIA_PADRAO, FONTE, FONTE_T, HUD_L1, HUD_L2, HUD_X, HUD_Y, HudPorao, lerp, nomeIA, pop, PRESOS, prog, saida, suave, TINTA, TRAIDORA_PADRAO,
  VisualEncenacao, visualIA,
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

// =====================================================================================================================
// v5 — TUTORIAL com as personagens e os cômodos reais, passo a passo e sincronizado com a narração, + cartão do DIA.
// A montagem grava em cada encenação `narras: [{at, dur, texto}]` (início/duração em quadros e o texto de cada fala do
// narrador); `quando(v, 'palavra')` estima o quadro em que a palavra é dita (posição proporcional dentro da fala).
// Sem `narras` (teste), cada passo cai em frações da duração da cena.
// =====================================================================================================================
type Narra = {at: number; dur: number; texto: string};
type VEnc = VisualEncenacao & {
  narras?: Narra[];
  tracos?: Record<string, string>;
  ordem?: string[];
  dia?: number;
  digitos?: string;
  antes?: string;
  radios?: number;
  vagas?: number;
  titulo?: string;
  parte?: string;
  avisos?: string[];
  rostos?: boolean;
};

const narrasDe = (v: VEnc): Narra[] =>
  Array.isArray(v.narras) ? v.narras.filter((n) => n && typeof n.at === 'number' && typeof n.dur === 'number' && typeof n.texto === 'string') : [];
const inicioN = (v: VEnc, k: number, padrao: number) => {
  const n = narrasDe(v)[k];
  return n ? n.at : Math.round(padrao);
};
const fimN = (v: VEnc, k: number, padrao: number) => {
  const n = narrasDe(v)[k];
  return n ? n.at + n.dur : Math.round(padrao);
};
// quadro em que `chave` é dita (a 1ª fala do narrador que contém a chave; sem diferença de maiúsculas)
const quando = (v: VEnc, chave: string, padrao: number) => {
  for (const n of narrasDe(v)) {
    const i = n.texto.toLowerCase().indexOf(chave.toLowerCase());
    if (i >= 0) return Math.round(n.at + 3 + Math.max(1, n.dur - 8) * (i / Math.max(1, n.texto.length)));
  }
  return Math.round(padrao);
};
// 0..1 (entra em a, sai em b), com rampas de T quadros
const janela = (f: number, a: number, b: number, T = 8) => Math.min(prog(f, a, a + T), 1 - prog(f, b - T, b));

const digitosDe = (s?: string): (string | null)[] => (s ?? '____').padEnd(4, '_').slice(0, 4).split('').map((x) => (/[0-9]/.test(x) ? x : null));

const TRACOS: Record<string, string> = {
  luna: 'A ORGANIZADA', qwen: 'A DESCONFIADA', glm: 'O DETETIVE', deepseek: 'O AZARADO', mimo: 'A PRESTATIVA', minimax: 'O QUIETINHO',
};
const ORDEM_ELENCO = ['luna', 'qwen', 'glm', 'deepseek', 'mimo', 'minimax'];
const POSE: Record<string, Estado> = {luna: 'sorriso', qwen: 'desconfiada', glm: 'pensando', deepseek: 'susto', mimo: 'sorriso', minimax: 'normal'};

// ---------- peças ----------
const PlacaPresa: React.FC<{id: string; traco: string; d: number; x: number; y: number; riscado?: number; escala?: number}> = ({id, traco, d, x, y, riscado = 0, escala = 1}) => {
  if (d < 0) return null;
  const p = pop(d, 12, 4.5);
  const bal = Math.sin((d + x) / 22) * 2;
  return (
    <div style={{position: 'absolute', left: x - 130, top: y, width: 260, display: 'flex', justifyContent: 'center', transform: `translateY(${(1 - Math.min(1, p)) * -50}px) scale(${p * escala}) rotate(${bal}deg)`, transformOrigin: '50% 100%'}}>
      <div style={{position: 'relative', background: '#f5e6c8', border: `6px solid ${corIA(id)}`, outline: `3px solid ${TINTA}`, borderRadius: 12, padding: '0 14px 5px', boxShadow: '0 6px 0 rgba(0,0,0,0.45)', textAlign: 'center'}}>
        <div style={{fontFamily: FONTE_T, fontSize: 48, lineHeight: 1.05, color: corIA(id), WebkitTextStroke: `2px ${TINTA}`, paintOrder: 'stroke fill', letterSpacing: 1}}>{nomeIA(id)}</div>
        <div style={{position: 'relative', fontFamily: FONTE, fontWeight: 800, fontSize: 19, color: '#2a1a0e', whiteSpace: 'nowrap', marginTop: -2}}>
          {traco}
          {riscado > 0 ? <div style={{position: 'absolute', left: -4, top: '52%', height: 6, width: `${104 * riscado}%`, background: '#c81e1e', borderRadius: 3}} /> : null}
        </div>
      </div>
    </div>
  );
};

const SoVoce: React.FC<{d: number}> = ({d}) =>
  d < 0 ? null : (
    <div style={{display: 'inline-block', background: '#111', color: '#fff', fontFamily: FONTE, fontWeight: 800, fontSize: 26, padding: '3px 16px', borderRadius: 10, border: '3px solid #c81e1e', opacity: prog(d, 0, 6), whiteSpace: 'nowrap'}}>
      SÓ VOCÊ VÊ
    </div>
  );

// seta curva desenhada (cresce com p)
const Seta: React.FC<{x1: number; y1: number; x2: number; y2: number; p: number; cor?: string; curva?: number}> = ({x1, y1, x2, y2, p, cor = '#ffd34d', curva = 0.2}) => {
  if (p <= 0) return null;
  const mx = (x1 + x2) / 2 - (y2 - y1) * curva;
  const my = (y1 + y2) / 2 + (x2 - x1) * curva;
  const q = (t: number) => ({x: (1 - t) * (1 - t) * x1 + 2 * (1 - t) * t * mx + t * t * x2, y: (1 - t) * (1 - t) * y1 + 2 * (1 - t) * t * my + t * t * y2});
  const e = q(p);
  const e0 = q(Math.max(0, p - 0.06));
  const ang = (Math.atan2(e.y - e0.y, e.x - e0.x) * 180) / Math.PI;
  const d = `M${x1} ${y1} Q${mx} ${my} ${x2} ${y2}`;
  return (
    <svg width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0, overflow: 'visible', pointerEvents: 'none'}}>
      <path d={d} fill="none" stroke={TINTA} strokeWidth={17} strokeLinecap="round" pathLength={100} strokeDasharray={`${p * 100} 200`} />
      <path d={d} fill="none" stroke={cor} strokeWidth={8} strokeLinecap="round" pathLength={100} strokeDasharray={`${p * 100} 200`} />
      <g transform={`translate(${e.x} ${e.y}) rotate(${ang})`}>
        <path d="M10 0 L-22 -19 L-22 19 Z" fill={cor} stroke={TINTA} strokeWidth={5} strokeLinejoin="round" />
      </g>
    </svg>
  );
};

const Caixa: React.FC<{d: number; children: React.ReactNode; cor?: string; rot?: number; fs?: number}> = ({d, children, cor = '#ffe8b0', rot = -2, fs = 52}) =>
  d < 0 ? null : (
    <div style={{display: 'inline-block', transform: `scale(${pop(d, 11, 4.5)}) rotate(${rot}deg)`, background: 'linear-gradient(#a86d3c, #7a4a28)', border: `6px solid ${TINTA}`, borderRadius: 14, padding: '4px 24px', boxShadow: '0 8px 0 rgba(0,0,0,0.5)'}}>
      <div style={{fontFamily: FONTE_T, fontSize: fs, color: cor, WebkitTextStroke: `2.5px ${TINTA}`, paintOrder: 'stroke fill', letterSpacing: 2, whiteSpace: 'nowrap', lineHeight: 1.1}}>{children}</div>
    </div>
  );

// ---------- ícones animados (d = quadros desde que apareceu) ----------
const IconeTranca: React.FC<{d: number; tam?: number}> = ({d, tam = 170}) => {
  const t1 = saida(prog(d, 2, 9));
  const t2 = saida(prog(d, 7, 14));
  const c = pop(d - 14, 10);
  return (
    <svg width={tam} height={tam} viewBox="0 0 200 200" style={{overflow: 'visible'}}>
      <rect x={52} y={26} width={96} height={156} rx={8} fill="#5a3620" stroke={TINTA} strokeWidth={8} />
      <path d="M100 30 V178" stroke="#3e2414" strokeWidth={5} />
      <g transform={`translate(0 ${(1 - t1) * -140}) rotate(-24 100 84)`} opacity={t1 > 0 ? 1 : 0}>
        <rect x={18} y={70} width={164} height={28} rx={5} fill="#a86d3c" stroke={TINTA} strokeWidth={6} />
        <circle cx={34} cy={84} r={5} fill="#9ca3af" stroke={TINTA} strokeWidth={2} />
        <circle cx={166} cy={84} r={5} fill="#9ca3af" stroke={TINTA} strokeWidth={2} />
      </g>
      <g transform={`translate(0 ${(1 - t2) * -140}) rotate(22 100 124)`} opacity={t2 > 0 ? 1 : 0}>
        <rect x={18} y={110} width={164} height={28} rx={5} fill="#8a5a30" stroke={TINTA} strokeWidth={6} />
        <circle cx={34} cy={124} r={5} fill="#9ca3af" stroke={TINTA} strokeWidth={2} />
        <circle cx={166} cy={124} r={5} fill="#9ca3af" stroke={TINTA} strokeWidth={2} />
      </g>
      {c > 0 ? (
        <g transform={`translate(100 160) scale(${c})`}>
          <path d="M-16 -8 v-14 a16 16 0 0 1 32 0 v14" fill="none" stroke={TINTA} strokeWidth={14} />
          <path d="M-16 -8 v-14 a16 16 0 0 1 32 0 v14" fill="none" stroke="#9aa0aa" strokeWidth={7} />
          <rect x={-28} y={-10} width={56} height={42} rx={8} fill="#c99a3b" stroke={TINTA} strokeWidth={6} />
          <circle cx={0} cy={8} r={5} fill={TINTA} />
        </g>
      ) : null}
    </svg>
  );
};

const IconeLuz: React.FC<{d: number; tam?: number}> = ({d, tam = 170}) => {
  const acesa = d < 8 || (d < 18 && Math.floor(d / 2) % 2 === 0);
  const bal = Math.sin(d / 9) * 6;
  return (
    <svg width={tam} height={tam} viewBox="0 0 200 200" style={{overflow: 'visible'}}>
      {!acesa ? <rect x={8} y={8} width={184} height={184} rx={26} fill="#05070d" opacity={0.75} /> : <circle cx={100} cy={86} r={84} fill="#ffd34d" opacity={0.32} />}
      <g transform={`rotate(${bal} 100 0)`}>
        <line x1={100} y1={0} x2={100} y2={40} stroke={TINTA} strokeWidth={7} />
        <path d="M70 76 a30 30 0 1 1 60 0 q0 20 -14 34 v14 h-32 v-14 q-14 -14 -14 -34 Z" fill={acesa ? '#fff1c4' : '#4b4f58'} stroke={TINTA} strokeWidth={7} strokeLinejoin="round" />
        <rect x={82} y={124} width={36} height={18} rx={3} fill="#9aa0aa" stroke={TINTA} strokeWidth={5} />
        {acesa ? <path d="M86 70 q14 -14 28 0" stroke="#ff9a3a" strokeWidth={5} fill="none" /> : null}
      </g>
      {!acesa ? (
        <g>
          <circle cx={70} cy={176} r={5} fill="#ff4a3a" />
          <circle cx={86} cy={176} r={5} fill="#ff4a3a" />
          <circle cx={128} cy={168} r={4} fill="#ff4a3a" opacity={Math.floor(d / 6) % 3 ? 1 : 0} />
          <circle cx={141} cy={168} r={4} fill="#ff4a3a" opacity={Math.floor(d / 6) % 3 ? 1 : 0} />
        </g>
      ) : null}
    </svg>
  );
};

const IconeArmadilha: React.FC<{d: number; tam?: number}> = ({d, tam = 170}) => {
  const fecha = saida(prog(d, 10, 14));
  const ang = lerp(78, 2, fecha);
  const treme = d >= 14 && d < 24 ? Math.sin(d * 3) * 4 * (1 - (d - 14) / 10) : 0;
  const mand = (lado: number) => (
    <g transform={`rotate(${-lado * ang} 100 150)`}>
      <path d={`M100 150 Q${100 - lado * 64} 150 ${100 - lado * 64} 96 Q${100 - lado * 64} 42 100 40`} fill="none" stroke={TINTA} strokeWidth={16} strokeLinecap="round" />
      <path d={`M100 150 Q${100 - lado * 64} 150 ${100 - lado * 64} 96 Q${100 - lado * 64} 42 100 40`} fill="none" stroke="#9aa0aa" strokeWidth={8} strokeLinecap="round" />
      {[0, 1, 2, 3, 4].map((k) => {
        const a = (-Math.PI / 2) * (k / 4) - Math.PI / 2;
        const cx = 100 + lado * Math.cos(a + Math.PI) * 50;
        const cy = 96 + Math.sin(a) * 50;
        return <path key={k} d={`M${cx} ${cy - 7} L${cx + lado * 14} ${cy} L${cx} ${cy + 7} Z`} fill="#e5e7eb" stroke={TINTA} strokeWidth={3} />;
      })}
    </g>
  );
  return (
    <svg width={tam} height={tam} viewBox="0 0 200 200" style={{overflow: 'visible', transform: `translateX(${treme}px)`}}>
      <ellipse cx={100} cy={160} rx={86} ry={16} fill="rgba(0,0,0,0.35)" />
      <rect x={70} y={140} width={60} height={22} rx={6} fill="#6b7280" stroke={TINTA} strokeWidth={6} />
      {mand(1)}
      {mand(-1)}
      <circle cx={100} cy={150} r={10} fill="#a4532a" stroke={TINTA} strokeWidth={4} />
      {d >= 14 && d < 22 ? <path d="M60 30 l-14 -14 M100 20 v-18 M140 30 l14 -14" stroke="#ffd34d" strokeWidth={7} strokeLinecap="round" /> : null}
    </svg>
  );
};

const IconeBilhete: React.FC<{d: number; tam?: number}> = ({d, tam = 170}) => {
  const q = saida(prog(d, 0, 16));
  const y = lerp(-60, 70, q);
  const rot = Math.sin(d / 3) * 18 * (1 - q) + -6;
  return (
    <svg width={tam} height={tam} viewBox="0 0 200 200" style={{overflow: 'visible'}}>
      <rect x={60} y={0} width={80} height={16} rx={4} fill="#120c08" stroke="#9aa0aa" strokeWidth={4} />
      <g transform={`translate(100 ${y}) rotate(${rot})`}>
        <rect x={-50} y={0} width={100} height={78} rx={4} fill="#fdf0f6" stroke={TINTA} strokeWidth={5} />
        {[0, 1, 2].map((k) => <line key={k} x1={-38} y1={20 + k * 18} x2={38 - k * 12} y2={20 + k * 18} stroke="#9cc0e8" strokeWidth={5} />)}
        {d >= 18 ? (
          <g transform={`rotate(-16) scale(${pop(d - 18, 9)})`}>
            <rect x={-48} y={22} width={96} height={34} rx={5} fill="none" stroke="#c81e1e" strokeWidth={5} />
            <text x={0} y={50} textAnchor="middle" fontFamily="Bangers" fontSize={30} fill="#c81e1e" letterSpacing={2}>FALSO</text>
          </g>
        ) : null}
      </g>
    </svg>
  );
};

const IconePegadas: React.FC<{f: number; tam?: number}> = ({f, tam = 150}) => (
  <svg width={tam} height={tam * 0.8} viewBox="0 0 150 120">
    {[0, 1, 2, 3].map((k) => (
      <g key={k} transform={`translate(${22 + k * 34} ${k % 2 ? 38 : 74}) rotate(80)`} opacity={Math.floor(f / 7) % 5 > k ? 1 : 0.2}>
        <ellipse cx={0} cy={0} rx={12} ry={20} fill={TINTA} />
        <circle cx={-6} cy={-26} r={4} fill={TINTA} />
        <circle cx={4} cy={-27} r={4} fill={TINTA} />
      </g>
    ))}
  </svg>
);
const IconeBalao: React.FC<{f: number; tam?: number}> = ({f, tam = 150}) => (
  <svg width={tam} height={tam * 0.86} viewBox="0 0 150 130">
    <path d="M20 20 H130 Q140 20 140 30 V80 Q140 90 130 90 H70 L40 118 L48 90 H20 Q10 90 10 80 V30 Q10 20 20 20 Z" fill="#fffaf0" stroke={TINTA} strokeWidth={8} strokeLinejoin="round" />
    {[0, 1, 2].map((k) => <circle key={k} cx={50 + k * 25} cy={55} r={8} fill={TINTA} opacity={Math.floor(f / 8) % 3 >= k ? 1 : 0.25} />)}
  </svg>
);
const IconeSol: React.FC<{f: number}> = ({f}) => (
  <svg width={70} height={70} viewBox="-35 -35 70 70">
    <g transform={`rotate(${f * 2})`}>
      {Array.from({length: 8}).map((_, k) => <line key={k} x1={0} y1={-22} x2={0} y2={-32} stroke="#f59e0b" strokeWidth={6} strokeLinecap="round" transform={`rotate(${k * 45})`} />)}
    </g>
    <circle r={17} fill="#ffd34d" stroke={TINTA} strokeWidth={4} />
  </svg>
);
const IconeLua: React.FC = () => (
  <svg width={70} height={70} viewBox="-35 -35 70 70">
    <path d="M8 -26 A26 26 0 1 0 8 26 A20 20 0 1 1 8 -26 Z" fill="#dfe8ff" stroke={TINTA} strokeWidth={4} />
  </svg>
);
const IconeRadioMini: React.FC<{f: number}> = ({f}) => (
  <div style={{width: 46, height: 70}}>
    <RadioPortatil frame={f} tam={44} />
  </div>
);
const IconePorta: React.FC = () => (
  <svg width={50} height={70} viewBox="0 0 50 70">
    <rect x={5} y={4} width={40} height={62} rx={4} fill="#5a3620" stroke={TINTA} strokeWidth={5} />
    <rect x={12} y={11} width={26} height={48} fill="#ffd37a" opacity={0.85} />
    <circle cx={33} cy={38} r={4} fill={TINTA} />
  </svg>
);

// cadeado grande da porta: 4 rodas (ADEGA, DEPÓSITO, CALDEIRA, LAVANDERIA)
const RODA_NOMES = ['ADEGA', 'DEPÓSITO', 'CALDEIRA', 'LAVANDERIA'];
const Cadeadao: React.FC<{dig: (string | null)[]; novos?: boolean[]; d: number; giraTodos?: boolean; realce?: number}> = ({dig, novos = [], d, giraTodos = false, realce = -1}) => (
  <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
    <svg width={500} height={160} viewBox="0 0 500 160" style={{marginBottom: -44, display: 'block'}}>
      <path d="M110 160 V92 Q110 18 250 18 Q390 18 390 92 V160" fill="none" stroke={TINTA} strokeWidth={54} />
      <path d="M110 160 V92 Q110 18 250 18 Q390 18 390 92 V160" fill="none" stroke="#9aa0aa" strokeWidth={30} />
      <path d="M120 118 V92 Q120 36 196 28" fill="none" stroke="#dde2e8" strokeWidth={7} strokeLinecap="round" opacity={0.7} />
    </svg>
    <div style={{display: 'flex', gap: 14, padding: '26px 30px 20px', background: 'linear-gradient(#d4a64a, #8a6420)', border: `10px solid ${TINTA}`, borderRadius: 30, boxShadow: '0 18px 0 rgba(0,0,0,0.5), inset 0 6px 0 rgba(255,236,170,0.5)'}}>
      {dig.map((x, i) => {
        const novo = !!novos[i];
        const gira0 = giraTodos || novo;
        const para = 10 + i * 6 + (novo ? 12 : 0);
        const gira = gira0 && d < para;
        const rolo = (Math.max(0, d) * 1.4 + i * 4) % 10;
        const brilho = novo && d >= para ? Math.max(0, 1 - (d - para) / 34) : 0;
        const conhecido = !!x;
        const s = gira0 && d >= para ? 0.6 + 0.4 * pop(d - para, 8) : 1;
        const pisca = realce === i ? 0.5 + 0.5 * Math.sin(d / 3) : 0;
        return (
          <div key={i} style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 6}}>
            <div
              style={{
                position: 'relative', width: 112, height: 148, overflow: 'hidden', borderRadius: 14, border: `7px solid ${pisca > 0 ? '#ffd34d' : TINTA}`,
                background: conhecido || gira ? 'linear-gradient(#8a6a40, #f1dfb2 30%, #fff4d6 50%, #f1dfb2 70%, #8a6a40)' : 'linear-gradient(#3a2a1e, #6b5a44 50%, #3a2a1e)',
                boxShadow: brilho > 0 ? `0 0 ${30 * brilho}px ${12 * brilho}px rgba(255,214,90,${brilho})` : pisca > 0 ? `0 0 ${24 * pisca}px ${8 * pisca}px rgba(255,214,90,${pisca})` : 'none',
              }}
            >
              <div style={{position: 'absolute', left: 0, right: 0, top: gira ? 6 - (rolo % 1) * 140 : 6, textAlign: 'center', fontFamily: FONTE_T, fontSize: 116, lineHeight: 1.1, color: conhecido || gira ? '#24140a' : 'rgba(255,232,176,0.6)', transform: `scale(${s})`}}>
                {gira ? Math.floor(rolo) : conhecido ? x : '?'}
              </div>
            </div>
            <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', lineHeight: 1}}>
              <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 28, color: '#fff1c4', WebkitTextStroke: `4px ${TINTA}`, paintOrder: 'stroke fill'}}>{i + 1}º</div>
              <div style={{fontFamily: FONTE, fontWeight: 800, fontSize: 19, color: conhecido ? '#14532d' : '#2a1608', background: conhecido ? '#bbf7d0' : '#f5e6c8', padding: '2px 6px', borderRadius: 6, border: `2px solid ${TINTA}`, whiteSpace: 'nowrap'}}>{RODA_NOMES[i]}</div>
            </div>
          </div>
        );
      })}
    </div>
  </div>
);

const Chip: React.FC<{icone: React.ReactNode; texto: string; valor?: string | number; cor: string; d: number}> = ({icone, texto, valor, cor, d}) =>
  d < 0 ? null : (
    <div style={{display: 'flex', alignItems: 'center', gap: 12, padding: '8px 22px 8px 14px', background: 'rgba(30,16,8,0.9)', border: `5px solid ${cor}`, outline: `3px solid ${TINTA}`, borderRadius: 16, transform: `scale(${pop(d, 10, 4.5)})`, boxShadow: '0 8px 0 rgba(0,0,0,0.45)'}}>
      {icone}
      <div style={{fontFamily: FONTE, fontWeight: 800, fontSize: 30, color: '#fff7e6', whiteSpace: 'nowrap'}}>{texto}</div>
      {valor !== undefined ? <div style={{fontFamily: FONTE_T, fontSize: 60, lineHeight: 1, color: cor, WebkitTextStroke: `2.5px ${TINTA}`, paintOrder: 'stroke fill'}}>{valor}</div> : null}
    </div>
  );

// escurece tudo menos um círculo de luz (holofote) em (x, y) na tela
const Holofote: React.FC<{x: number; y: number; forca: number; rx?: number; ry?: number}> = ({x, y, forca, rx = 300, ry = 560}) =>
  forca <= 0 ? null : (
    <div style={{position: 'absolute', inset: 0, pointerEvents: 'none', background: `radial-gradient(ellipse ${rx}px ${ry}px at ${x}px ${y}px, rgba(255,240,190,0.10) 0, rgba(255,240,190,0.04) 40%, rgba(5,2,1,${0.72 * forca}) 85%)`}} />
  );

// ======================= (a) AS SEIS PRESAS (apresentação com nome e traço) =======================
const Elenco: React.FC<P> = ({v, f, dur, seed}) => {
  const ve = v as VEnc;
  const ordem = (Array.isArray(ve.ordem) ? ve.ordem : ORDEM_ELENCO).filter((id) => PRESOS.includes(id)).slice(0, 6);
  const tracos = {...TRACOS, ...(ve.tracos ?? {})};
  const xs = VAGAS_ESCADA;
  const ts: number[] = [];
  ordem.forEach((id, i) => {
    const t = quando(ve, nomeIA(id), 14 + (i * (dur - 60)) / 6);
    ts.push(Math.max(t, i ? ts[i - 1] + 8 : 0));
  });
  const tFim = (ts[ts.length - 1] ?? 0) + 36;
  let atual = -1;
  ts.forEach((t, i) => {
    if (f >= t - 3) atual = i;
  });
  const planos: Plano[] = ts.map((t, i) => ({t: t - 6, T: 16, alvo: () => ({x: xs[i], y: 600, z: 1.14})}));
  planos.push({t: tFim, T: 26, alvo: () => ({x: 960, y: 540, z: 1})});
  const foco = focoPlanos(planos, f, {x: 960, y: 560, z: 1});
  const cam = camFinal(foco, f, dur, seed, {zMin: 1.02, deriva: 0.05});
  const atores = ordem.map((id, i) => {
    const d = f - ts[i];
    const vis = d >= 0;
    const pulo = vis && d < 14 ? -42 * Math.sin((Math.PI * d) / 14) : 0;
    const p = pop(d, 12, 4.5);
    return {
      a: ator(id, xs[i], vis ? (d < 8 ? 'susto' : POSE[id] ?? 'sorriso') : 'normal', {
        etiqueta: false, dy: pulo, sx: vis ? lerp(1.15, 1, Math.min(1, p)) : 1, sy: vis ? lerp(0.86, 1, Math.min(1, p)) : 1, olhar: vis ? 0 : i < 3 ? 1 : -1, semente: i * 7 + 3,
        foco: i === atual && f < tFim, gesto: vis && d < 30,
      }),
      vis,
    };
  });
  const hol = atual >= 0 ? naTela(cam, {x: xs[atual], y: CHAO_CLOSE - ALTURA_CLOSE * 0.5}) : {x: 960, y: 540};
  const forca = atual < 0 ? 0.55 : 1 - prog(f, tFim, tFim + 20);
  return (
    <>
      <Mundo cam={cam}>
        <SalaComAtores
          sala="escada" ef={{}} f={f} atores={[]} over={[]}
          extra={
            <>
              {atores.map(({a, vis}) => <Ator key={a.id} a={a} frame={f} silhueta={!vis} />)}
              {ordem.map((id, i) => <PlacaPresa key={id} id={id} traco={tracos[id] ?? ''} d={f - ts[i] - 3} x={xs[i]} y={i % 2 ? 200 : 290} />)}
            </>
          }
        />
      </Mundo>
      <Holofote x={hol.x} y={hol.y} forca={forca} />
      <div style={{position: 'absolute', left: 0, right: 0, bottom: 34, display: 'flex', justifyContent: 'center', opacity: 1 - prog(f, (ts[0] ?? 20) + 24, (ts[0] ?? 20) + 32)}}>
        <Caixa d={f - 2} fs={64}>AS 6 PRESAS</Caixa>
      </div>
      {f >= tFim ? (
        <div style={{position: 'absolute', left: 0, right: 0, bottom: 34, display: 'flex', justifyContent: 'center'}}>
          <Caixa d={f - tFim} fs={58}>6 IAs PRESAS NO PORÃO</Caixa>
        </div>
      ) : null}
    </>
  );
};

// ======================= (b)+(d) 5 CÔMODOS, 4 NÚMEROS, O CADEADO E SÓ 4 VAGAS =======================
const AREAS_DIG: Area[] = ['adega', 'deposito', 'caldeira', 'lavanderia'];
const TODAS_AREAS: Area[] = ['adega', 'deposito', 'caldeira', 'lavanderia', 'escada'];
const PORTA_MAPA = {x: 4 * LARG + 306, y: TETO + 86};
const Comodos: React.FC<P> = ({v, f, dur, seed}) => {
  const ve = v as VEnc;
  const t5 = quando(ve, 'cinco', 10);
  const t4 = Math.max(t5 + 30, quando(ve, 'em quatro', dur * 0.22));
  const tJ = Math.max(t4 + 34, inicioN(ve, 1, dur * 0.42));
  const tV = Math.max(tJ + 50, inicioN(ve, 2, dur * 0.7));
  const tSeis = Math.max(tV + 20, quando(ve, 'passam', tV + 40));
  const tCad = tJ + 30;
  const planos: Plano[] = [
    {t: 0, T: 1, alvo: () => ({x: 960, y: 560, z: 1})},
    {t: tJ - 2, T: 30, alvo: () => ({x: 1660, y: 520, z: 1.7})},
    {t: tV - 6, T: 26, alvo: () => ({x: 1640, y: 640, z: 1.3})},
  ];
  const foco = focoPlanos(planos, f, {x: 960, y: 560, z: 1});
  const cam = camFinal(foco, f, dur, seed, {zMin: 1.0, deriva: 0.04});
  const xsE = [-140, -84, -28, 28, 84, 140].map((dx) => centroArea('escada') + dx);
  const presos = ORDEM_ELENCO.map((id, i) =>
    ator(id, xsE[i], f > tV + 6 ? (i % 2 ? 'desconfiada' : 'susto') : f > tCad ? 'pensando' : 'normal', {chao: CHAO, altura: 270, etiqueta: false, olhar: f > tJ ? 1 : i < 3 ? -1 : 1, semente: i * 5 + 2}),
  );
  const tags = AREAS_DIG.map((a, k) => {
    const d = f - t4 - k * 7;
    const voa = prog(f, tJ + 6 + k * 5, tJ + 28 + k * 5);
    const e = suave(voa);
    const x0 = centroArea(a);
    const y0 = 640;
    const x = lerp(x0, PORTA_MAPA.x, e);
    const y = lerp(y0, PORTA_MAPA.y, e) - Math.sin(Math.PI * e) * 260;
    const op = 1 - prog(f, tJ + 26 + k * 5, tJ + 32 + k * 5);
    return {a, k, d, x, y, s: lerp(1, 0.35, e), op};
  });
  const dV = f - tV;
  const slot = (j: number) => ORDEM_ELENCO[Math.floor((f + j * 5) / 4 + j * 2) % 6];
  return (
    <>
      <Mundo cam={cam}>
        <CenarioPorao frame={f} destaque={null} />
        {TODAS_AREAS.map((a, k) => {
          const d = f - t5 - k * 6;
          const flash = d >= 0 && d < 22 ? 1 - d / 22 : 0;
          const fica = AREAS_DIG.includes(a) && f >= t4 && f < tJ + 30 ? 0.5 + 0.2 * Math.sin(f / 6 + k) : 0;
          const op = Math.max(flash, fica);
          return op > 0 ? (
            <div key={a} style={{position: 'absolute', left: k * LARG + 8, top: TETO + 8, width: LARG - 16, height: CHAO - TETO + 30, border: `8px solid #ffd34d`, borderRadius: 14, boxShadow: `0 0 30px 10px rgba(255,211,77,${0.5 * op}) inset`, opacity: op}} />
          ) : null;
        })}
        {presos.map((a) => <Ator key={a.id} a={a} frame={f} />)}
        {tags.map(({a, k, d, x, y, s, op}) =>
          d >= 0 && op > 0 ? (
            <div key={a} style={{position: 'absolute', left: x - 70, top: y - 90, width: 140, height: 180, transform: `scale(${pop(d, 10) * s}) rotate(${Math.sin((f + k * 9) / 12) * 5}deg)`, opacity: op}}>
              <div style={{width: 140, height: 180, background: 'radial-gradient(ellipse at 50% 45%, #f0dcaa 0%, #e0c084 70%, #b98d4e 100%)', border: `6px solid ${TINTA}`, borderRadius: 10, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', boxShadow: '0 10px 0 rgba(0,0,0,0.45)'}}>
                <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 40, color: '#6b3f1a', lineHeight: 1}}>{k + 1}º</div>
                <div style={{fontFamily: FONTE_T, fontSize: 96, color: '#24140a', lineHeight: 1}}>?</div>
              </div>
            </div>
          ) : null,
        )}
      </Mundo>
      {/* legendas da fase 1 */}
      {f < tJ ? (
        <div style={{position: 'absolute', left: 0, right: 0, bottom: 30, display: 'flex', justifyContent: 'center', opacity: 1 - prog(f, tJ - 6, tJ)}}>
          {f < t4 ? <Caixa d={f - t5} fs={70}>5 CÔMODOS</Caixa> : <Caixa d={f - t4} fs={70}>4 NÚMEROS ESCONDIDOS</Caixa>}
        </div>
      ) : null}
      {/* fase 2: o cadeado de 4 números */}
      {f >= tCad && f < tV + 8 ? (
        <div style={{position: 'absolute', left: 0, right: 0, top: 170, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 26, opacity: 1 - prog(f, tV, tV + 8), transform: `scale(${pop(f - tCad, 12, 4.5) * (1 - 0.3 * prog(f, tV, tV + 8))})`}}>
          <Cadeadao dig={[null, null, null, null]} d={f - tCad} giraTodos />
          <Caixa d={f - tCad - 14} fs={60} cor="#fff1c4">OS 4 JUNTOS ABREM A PORTA</Caixa>
        </div>
      ) : null}
      {f >= tCad && f < tCad + 30 ? <Seta x1={1180} y1={300} x2={naTela(cam, PORTA_MAPA).x - 40} y2={naTela(cam, PORTA_MAPA).y + 10} p={prog(f, tCad + 4, tCad + 16)} /> : null}
      {/* fase 3: só 4 passam */}
      {dV >= 0 ? (
        <>
          <div style={{position: 'absolute', inset: 0, background: 'rgba(8,4,2,0.55)', opacity: prog(dV, 0, 10)}} />
          <div style={{position: 'absolute', left: 80, width: 1180, top: 110, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 22}}>
            <Caixa d={dV} fs={92} cor="#ffd34d">SÓ 4 PASSAM</Caixa>
            <div style={{display: 'flex', gap: 26, marginTop: 6}}>
              {[0, 1, 2, 3].map((j) => (
                <div key={j} style={{width: 168, height: 230, borderRadius: '84px 84px 10px 10px', border: `9px solid ${TINTA}`, background: 'radial-gradient(ellipse at 50% 60%, #fffbe6, #ffd37a 60%, #c98a2a)', display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `scale(${pop(dV - 6 - j * 4, 10)})`, boxShadow: '0 0 30px 8px rgba(255,210,90,0.45)'}}>
                  <div style={{transform: `translateY(${((f * 3 + j * 11) % 12) - 6}px)`}}>
                    <Rosto id={slot(j)} tam={120} frame={f} />
                  </div>
                </div>
              ))}
            </div>
            <div style={{display: 'flex', gap: 20, marginTop: 14}}>
              {ORDEM_ELENCO.map((id, i) => (
                <div key={id} style={{transform: `translateY(${Math.sin(f / 4 + i * 1.7) * 8}px) scale(${pop(dV - 14 - i * 2, 9)})`}}>
                  <Rosto id={id} tam={104} frame={f} estado={i % 2 ? 'desconfiada' : 'susto'} />
                </div>
              ))}
            </div>
            {f >= tSeis ? <Caixa d={f - tSeis} fs={56} cor="#fff1c4">6 PRESAS · 4 VAGAS · QUEM PASSA?</Caixa> : null}
          </div>
        </>
      ) : null}
    </>
  );
};

// ======================= (c) COMO É UM DIA: reunião + 3 rodadas, 1 ação por rodada, achar é sorte =======================
const CARTOES_DIA = [
  {t: 'MANHÃ', s: 'REUNIÃO'},
  {t: 'RODADA 1', s: '1 AÇÃO'},
  {t: 'RODADA 2', s: '1 AÇÃO'},
  {t: 'RODADA 3', s: '1 AÇÃO'},
  {t: 'NOITE', s: 'A DONA AGE'},
];
const Rotina: React.FC<P> = ({v, f, dur, seed}) => {
  const ve = v as VEnc;
  const tReu = quando(ve, 'reunião', 6);
  const tRod = quando(ve, 'três rodadas', dur * 0.2);
  const tB = Math.max(tRod + 20, inicioN(ve, 1, dur * 0.33));
  const tAnda = quando(ve, 'anda', tB + 30);
  const tProc = Math.max(tAnda + 8, quando(ve, 'procura', tAnda + 12));
  const tConv = Math.max(tProc + 8, quando(ve, 'conversa', tProc + 12));
  const tC = Math.max(tConv + 14, inicioN(ve, 2, dur * 0.68));
  const tCart = [tReu, tRod, tRod + 6, tRod + 12, tRod + 22];
  const fA = 1 - prog(f, tB - 4, tB + 4);
  const fC = prog(f, tC - 4, tC + 4);
  const fB = 1 - fA - fC;
  const camA = camFinal({x: 960, y: 640, z: 1.08}, f, dur, seed, {deriva: 0.05});
  const camC = camFinal({x: 760, y: 640, z: 1.25}, f, dur, seed + 1, {deriva: 0.05});
  const xs = VAGAS_ESCADA;
  const fala = Math.floor(f / 20) % 6;
  const presos = ORDEM_ELENCO.map((id, i) =>
    ator(id, xs[i], i === fala && f < tB ? 'falando' : 'normal', {etiqueta: true, fala: i === fala && f < tB, olhar: i === fala ? 0 : xs[fala] > xs[i] ? 1 : -1, semente: i * 7 + 1, gesto: i === fala}),
  );
  const dC = f - tC;
  const tentativas = [{t: 6, ok: false}, {t: 24, ok: false}, {t: 42, ok: true}];
  const achou = dC >= 42;
  const varre = dC >= 0 ? Math.sin(dC / 5) : 0;
  const luna = ator('luna', 700, achou ? 'sorriso' : dC >= 8 ? 'desconfiada' : 'pensando', {olhar: 1, semente: 4});
  const ativo = f < tB ? 0 : f < tC ? 1 + (Math.floor((f - tB) / 14) % 3) : 1 + (Math.floor(Math.max(0, dC) / 18) % 3);
  return (
    <>
      {fA > 0 ? (
        <div style={{position: 'absolute', inset: 0, opacity: fA}}>
          <Mundo cam={camA}>
            <SalaComAtores sala="escada" ef={{}} f={f} atores={presos} over={[]} />
            <div style={{position: 'absolute', left: xs[fala] - 60, top: CHAO_CLOSE - ALTURA_CLOSE - 150 + Math.sin(f / 5) * 5, transform: `scale(${pop(f % 20, 6)})`}}>
              <IconeBalao f={f} tam={120} />
            </div>
          </Mundo>
        </div>
      ) : null}
      {fB > 0 ? (
        <div style={{position: 'absolute', inset: 0, opacity: fB}}>
          <Mundo cam={camA}>
            <SalaComAtores sala="escada" ef={{}} f={f} atores={presos} over={[]} />
          </Mundo>
          <div style={{position: 'absolute', inset: 0, background: 'rgba(10,5,2,0.62)'}} />
          <div style={{position: 'absolute', left: 0, right: 0, top: 360, display: 'flex', justifyContent: 'center', gap: 70}}>
            {[
              {nome: 'ANDA', t: tAnda, ic: <IconePegadas f={f} />},
              {nome: 'PROCURA', t: tProc, ic: <div style={{transform: `translate(${Math.sin(f / 8) * 10}px, ${Math.cos(f / 8) * 6}px)`}}><Lupa tam={120} /></div>},
              {nome: 'CONVERSA', t: tConv, ic: <IconeBalao f={f} />},
            ].map((fi, i) => {
              const d = f - fi.t;
              return (
                <div key={i} style={{width: 330, height: 330, borderRadius: '50%', opacity: d < 0 ? 0 : 1, transform: `scale(${pop(d, 11, 4.5)}) translateY(${Math.sin((f + i * 20) / 16) * 8}px)`, background: 'radial-gradient(circle at 40% 35%, #c9894f, #7a4a28 70%)', border: `12px solid ${TINTA}`, boxShadow: '0 18px 0 rgba(0,0,0,0.5)', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 4}}>
                  {fi.ic}
                  <div style={{fontFamily: FONTE_T, fontSize: 58, color: '#fff1c4', WebkitTextStroke: `3px ${TINTA}`, paintOrder: 'stroke fill', letterSpacing: 2}}>{fi.nome}</div>
                </div>
              );
            })}
          </div>
          <div style={{position: 'absolute', left: 0, right: 0, top: 760, display: 'flex', justifyContent: 'center'}}>
            <Caixa d={f - tConv - 8} fs={56} cor="#ffd34d">UMA COISA SÓ POR RODADA</Caixa>
          </div>
        </div>
      ) : null}
      {fC > 0 ? (
        <div style={{position: 'absolute', inset: 0, opacity: fC}}>
          <Mundo cam={camC}>
            <SalaComAtores
              sala="deposito" ef={{}} f={f} atores={[luna]} over={[]}
              extra={
                <>
                  <div style={{position: 'absolute', left: 860 + varre * 120, top: 540 + Math.cos(dC / 7) * 40}}>
                    <Lupa tam={200} rot={varre * 12} />
                  </div>
                  {achou ? (
                    <div style={{position: 'absolute', left: 930, top: 400, transform: `scale(${pop(dC - 42, 10)}) rotate(-6deg)`, width: 150, height: 180, background: 'radial-gradient(ellipse at 50% 45%, #f0dcaa 0%, #e0c084 70%, #b98d4e 100%)', border: `6px solid ${TINTA}`, borderRadius: 10, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: FONTE_T, fontSize: 110, color: '#24140a'}}>?</div>
                  ) : null}
                </>
              }
            />
          </Mundo>
          <div style={{position: 'absolute', left: 0, right: 0, top: 800, display: 'flex', justifyContent: 'center', gap: 34}}>
            {tentativas.map((t, i) => (
              <div key={i} style={{opacity: dC >= t.t ? 1 : 0}}>
                <Carimbo texto={t.ok ? 'ACHOU!' : 'NADA'} d={dC - t.t} cor={t.ok ? '#15803d' : '#c81e1e'} fs={70} rot={i === 1 ? 5 : -6} />
              </div>
            ))}
          </div>
          <div style={{position: 'absolute', right: 70, top: 300}}>
            <Caixa d={dC - 2} fs={84} cor="#ffd34d" rot={4}>É SORTE</Caixa>
          </div>
        </div>
      ) : null}
      {/* régua do dia (sempre no topo) */}
      <div style={{position: 'absolute', left: 0, right: 0, top: 30, display: 'flex', justifyContent: 'center', gap: 22}}>
        {CARTOES_DIA.map((c, i) => {
          const d = f - tCart[i];
          const on = ativo === i || (i >= 1 && i <= 3 && f >= tB && f < tC && ativo === i);
          return (
            <div key={i} style={{width: 300, height: 150, opacity: d < 0 ? 0 : 1, transform: `scale(${pop(d, 10) * (on ? 1.08 : 1)})`, background: i === 4 ? 'linear-gradient(#273359, #17213f)' : 'linear-gradient(#a86d3c, #7a4a28)', border: `6px solid ${on ? '#ffd34d' : TINTA}`, borderRadius: 16, boxShadow: on ? '0 0 26px 8px rgba(255,211,77,0.55)' : '0 8px 0 rgba(0,0,0,0.5)', display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 10}}>
              {i === 0 ? <IconeSol f={f} /> : i === 4 ? <IconeLua /> : null}
              <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', lineHeight: 1.05}}>
                <div style={{fontFamily: FONTE_T, fontSize: 50, color: '#fff1c4', WebkitTextStroke: `2px ${TINTA}`, paintOrder: 'stroke fill', letterSpacing: 1}}>{c.t}</div>
                <div style={{fontFamily: FONTE, fontWeight: 800, fontSize: 22, color: '#2a1608', background: '#f5e6c8', borderRadius: 8, padding: '1px 10px', border: `2px solid ${TINTA}`}}>{c.s}</div>
              </div>
            </div>
          );
        })}
      </div>
    </>
  );
};

// ======================= (e1) A DONA LÁ EM CIMA: o que ela faz toda noite =======================
const PODERES = [
  {chave: 'tranca', nome: 'TRANCA UM CÔMODO', Ic: IconeTranca},
  {chave: 'apaga', nome: 'APAGA A LUZ', Ic: IconeLuz},
  {chave: 'armadilha', nome: 'ARMA ARMADILHA', Ic: IconeArmadilha},
  {chave: 'bilhete', nome: 'BILHETE FALSO', Ic: IconeBilhete},
];
const Poderes: React.FC<P> = ({v, f, dur, seed}) => {
  const ve = v as VEnc;
  const tDona = quando(ve, 'dona', 8);
  const tN1 = inicioN(ve, 1, dur * 0.35);
  const ts = PODERES.map((p, k) => quando(ve, p.chave, tN1 + 20 + k * 22));
  const z = lerp(1.32, 1.0, suave(prog(f, tN1 - 10, tN1 + 20)));
  const fx = lerp(VAGA_DONA.x - 40, 960, suave(prog(f, tN1 - 10, tN1 + 20)));
  const cam = camFinal({x: fx, y: lerp(560, 540, prog(f, tN1, tN1 + 20)), z}, f, dur, seed, {deriva: 0.05});
  const [tT, tA, tR, tBi] = ts;
  const dona = ator('sonnet', VAGA_DONA.x, f >= tT ? 'sorriso' : 'normal', {chao: VAGA_DONA.y, altura: VAGA_DONA.altura, sentada: true, olhar: -1, etiqueta: false, semente: 2, gesto: f >= tN1 && f < tBi + 20});
  return (
    <>
      <Mundo cam={cam}>
        <FundoCasa
          frame={f} radioAtivo={false} trancadas={f >= tT ? ['deposito'] : []} alavanca={prog(f, tT, tT + 14)} apagadas={f >= tA ? ['caldeira'] : []}
          armadas={f >= tR ? ['adega'] : []} arma={prog(f, tR, tR + 14)} jogandoBilhete={f >= tBi}
        />
        <Ator a={dona} frame={f} dona />
        <FrenteCasa frame={f} />
      </Mundo>
      <div style={{position: 'absolute', left: 70, top: 50, display: 'flex', flexDirection: 'column', alignItems: 'flex-start', gap: 10}}>
        {f >= tDona ? (
          <div style={{fontFamily: FONTE_T, fontSize: 96, color: '#fff1c4', WebkitTextStroke: `5px ${TINTA}`, paintOrder: 'stroke fill', transform: `scale(${pop(f - tDona, 12)}) rotate(-3deg)`, transformOrigin: '0 50%', lineHeight: 1}}>A DONA DA CASA</div>
        ) : null}
        {f >= tDona + 8 ? (
          <div style={{display: 'flex', gap: 14, alignItems: 'center'}}>
            <div style={{background: corIA('sonnet'), color: '#fff', fontFamily: FONTE_T, fontSize: 44, padding: '0 18px', border: `5px solid ${TINTA}`, borderRadius: 12, transform: `scale(${pop(f - tDona - 8, 10)})`, WebkitTextStroke: `1.5px ${TINTA}`}}>SONNET</div>
            {f >= tN1 ? <div style={{background: '#17213f', color: '#dfe8ff', fontFamily: FONTE, fontWeight: 800, fontSize: 26, padding: '4px 14px', border: `4px solid ${TINTA}`, borderRadius: 10, transform: `scale(${pop(f - tN1, 10)})`}}>1 VEZ POR NOITE</div> : null}
          </div>
        ) : null}
      </div>
      <div style={{position: 'absolute', left: 60, top: 300, width: 900, display: 'grid', gridTemplateColumns: '430px 430px', gap: 24}}>
        {PODERES.map((p, k) => {
          const d = f - ts[k];
          return (
            <div key={k} style={{height: 330, opacity: d < 0 ? 0 : 1, transform: `scale(${pop(d, 11, 4.5)}) rotate(${k % 2 ? 1.5 : -1.5}deg)`, background: 'rgba(30,16,8,0.88)', border: `6px solid ${TINTA}`, outline: '4px solid #a86d3c', borderRadius: 20, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 6, boxShadow: '0 12px 0 rgba(0,0,0,0.5)'}}>
              <p.Ic d={Math.max(0, d)} tam={200} />
              <div style={{fontFamily: FONTE_T, fontSize: 48, color: '#ffe8b0', WebkitTextStroke: `2.5px ${TINTA}`, paintOrder: 'stroke fill', letterSpacing: 1}}>{p.nome}</div>
            </div>
          );
        })}
      </div>
    </>
  );
};

// ======================= (e2) A DONA É CEGA: o ESPIÃO conta tudo pelo rádio =======================
const XDONA = 1200;
const Espiao: React.FC<P> = ({v, f, dur, seed}) => {
  const ve = v as VEnc;
  const id = ve.ia ?? ESPIA_PADRAO;
  const tCega = quando(ve, 'cega', 6);
  const tSem = quando(ve, 'sem notícia', tCega + 20);
  const tBil = quando(ve, 'bilhete', tSem + 20);
  const tR = Math.max(tBil + 16, inicioN(ve, 1, dur * 0.42));
  const tQ = Math.max(tR + 36, quando(ve, 'quietinho', dur * 0.75));
  const tChega = tR + 40;
  const planos: Plano[] = [
    {t: 0, T: 1, alvo: () => ({x: XDONA + 60, y: 170, z: 2.4})},
    {t: tR - 4, T: 30, alvo: () => ({x: 1400, y: 520, z: 1.12})},
    {t: tQ - 6, T: 24, alvo: () => ({x: 1700, y: 760, z: 2.2})},
  ];
  const foco = focoPlanos(planos, f, {x: XDONA + 60, y: 170, z: 2.4});
  const cam = camFinal(foco, f, dur, seed, {zMin: 1.0, deriva: 0.04});
  const xs: Record<string, number> = {luna: 1572, qwen: 1622, glm: 1874, deepseek: 1824, mimo: 1672, minimax: 1748};
  const presos = ORDEM_ELENCO.map((p, i) =>
    ator(p, xs[p] ?? 1700, p === id ? (f >= tR ? 'cochichando' : 'normal') : 'normal', {chao: CHAO, altura: 270, etiqueta: false, olhar: p === id ? 1 : i % 2 ? -1 : 1, semente: i * 5 + 1, escuro: p === id || f < tQ ? 0 : 0.5}),
  ).sort((a, b) => (a.id === id ? 1 : 0) - (b.id === id ? 1 : 0));
  const esp = presos.find((a) => a.id === id);
  const dona = ator('sonnet', XDONA, f >= tChega ? 'sorriso' : f >= tCega ? 'desconfiada' : 'normal', {chao: 252, altura: 200, sentada: true, olhar: -1, etiqueta: false, semente: 2, gesto: f >= tChega});
  const radioM = {x: (esp?.x ?? 1748) + 40, y: CHAO - 190};
  const radioW = {x: XDONA + 150, y: 150};
  const ondas = f >= tR && f < tQ + 20;
  const pDona = naTela(cam, {x: XDONA, y: 120});
  const travado = f < tChega;
  return (
    <>
      <Mundo cam={cam}>
        <CenarioPorao frame={f} destaque={null} />
        <Ator a={dona} frame={f} dona />
        {presos.map((a) => (
          <Ator key={a.id} a={a} frame={f} extraFrente={a.id === id && f >= tR ? <div style={{position: 'absolute', left: 100, top: 70, transform: 'rotate(18deg)'}}><RadioPortatil frame={f} tam={46} /></div> : undefined} />
        ))}
        {ondas ? (
          <svg width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}}>
            <path d={`M${radioM.x} ${radioM.y} Q${radioM.x - 60} ${(radioM.y + radioW.y) / 2} ${radioW.x} ${radioW.y}`} fill="none" stroke="#ffd34d" strokeWidth={6} strokeDasharray="14 18" strokeDashoffset={-f * 4} opacity={0.85} />
            {[0, 1, 2, 3].map((k) => {
              const t = ((f - tR + k * 10) % 40) / 40;
              const x = lerp(radioM.x, radioW.x, t) - Math.sin(Math.PI * t) * 30;
              const y = lerp(radioM.y, radioW.y, t);
              return <path key={k} d={`M${x - 26} ${y + 10} Q${x} ${y - 22} ${x + 26} ${y + 10}`} fill="none" stroke="#ffb04a" strokeWidth={7} strokeLinecap="round" opacity={0.9 * Math.sin(Math.PI * t)} />;
            })}
          </svg>
        ) : null}
      </Mundo>
      {/* fase 1: cega, sem notícia só joga bilhete */}
      {f < tR + 30 ? (
        <div style={{position: 'absolute', inset: 0, opacity: 1 - prog(f, tR + 18, tR + 30)}}>
          {f >= tCega ? (
            <div style={{position: 'absolute', left: clamp(pDona.x - 620, 40, 900), top: 120}}>
              <Carimbo texto="CEGA" d={f - tCega} fs={150} rot={-10} />
            </div>
          ) : null}
          {f >= tSem ? (
            <div style={{position: 'absolute', left: 0, right: 0, bottom: 50, display: 'flex', justifyContent: 'center', gap: 22}}>
              {PODERES.map((p, k) => {
                const livre = k === 3 ? f >= tBil : !travado;
                const d = f - tSem - k * 4;
                return (
                  <div key={k} style={{position: 'relative', width: 300, height: 250, opacity: d < 0 ? 0 : 1, transform: `scale(${pop(d, 10) * (k === 3 && f >= tBil ? 1 + 0.08 * Math.sin((f - tBil) / 4) : 1)})`, background: 'rgba(30,16,8,0.9)', border: `6px solid ${livre ? '#7bff9a' : TINTA}`, borderRadius: 18, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', filter: livre ? undefined : 'grayscale(1) brightness(0.55)'}}>
                    <p.Ic d={k === 3 && f >= tBil ? f - tBil : 0} tam={150} />
                    <div style={{fontFamily: FONTE_T, fontSize: 32, color: '#ffe8b0', WebkitTextStroke: `2px ${TINTA}`, paintOrder: 'stroke fill'}}>{p.nome}</div>
                    {!livre ? (
                      <svg width={120} height={120} viewBox="0 0 120 120" style={{position: 'absolute', left: 90, top: 40}}>
                        <path d="M38 52 v-14 a22 22 0 0 1 44 0 v14" fill="none" stroke={TINTA} strokeWidth={16} />
                        <path d="M38 52 v-14 a22 22 0 0 1 44 0 v14" fill="none" stroke="#d1d5db" strokeWidth={8} />
                        <rect x={24} y={50} width={72} height={56} rx={10} fill="#c99a3b" stroke={TINTA} strokeWidth={7} />
                        <circle cx={60} cy={76} r={7} fill={TINTA} />
                      </svg>
                    ) : null}
                  </div>
                );
              })}
            </div>
          ) : null}
          {f >= tBil ? (
            <div style={{position: 'absolute', left: 0, right: 0, bottom: 320, display: 'flex', justifyContent: 'center'}}>
              <Caixa d={f - tBil} fs={54} cor="#fff1c4">SEM NOTÍCIA: SÓ BILHETE</Caixa>
            </div>
          ) : null}
        </div>
      ) : null}
      {/* fase 2: o rádio destrava tudo */}
      {f >= tChega && f < tQ + 10 ? (
        <div style={{position: 'absolute', left: 60, top: 300, display: 'flex', flexDirection: 'column', gap: 16, opacity: 1 - prog(f, tQ, tQ + 10)}}>
          <Caixa d={f - tChega} fs={60} cor="#ffb04a">RÁDIO ESCONDIDO</Caixa>
          <Caixa d={f - tChega - 8} fs={44} cor="#7bff9a">COM NOTÍCIA, ELA PODE TUDO</Caixa>
        </div>
      ) : null}
      {/* fase 3: o quietinho é o espião */}
      {f >= tQ ? (
        <>
          <Holofote x={naTela(cam, {x: esp?.x ?? 1748, y: CHAO - 140}).x} y={naTela(cam, {x: esp?.x ?? 1748, y: CHAO - 140}).y} forca={prog(f, tQ, tQ + 10)} rx={260} ry={420} />
          <div style={{position: 'absolute', left: 70, top: 250, display: 'flex', flexDirection: 'column', alignItems: 'flex-start', gap: 18}}>
            <PlacaPresa id={id} traco={TRACOS[id] ?? ''} d={f - tQ} x={170} y={-60} riscado={prog(f, tQ + 10, tQ + 18)} escala={1.8} />
            <div style={{marginTop: 150}}>
              <Carimbo texto="ESPIÃO" d={f - tQ - 16} fs={130} rot={-9} />
            </div>
            <SoVoce d={f - tQ - 26} />
          </div>
        </>
      ) : null}
    </>
  );
};

// ======================= (g) A LÍDER E A REVISTA =======================
const Lideranca: React.FC<P> = ({v, f, dur, seed}) => {
  const ve = v as VEnc;
  const alvo = ve.ia ?? ESPIA_PADRAO;
  const tL = quando(ve, 'líder', 8);
  const tRev = Math.max(tL + 30, quando(ve, 'revist', dur * 0.45));
  const tRad = Math.max(tRev + 24, quando(ve, 'rádio', dur * 0.65));
  const ordem = ['qwen', 'deepseek', 'luna', 'glm', 'mimo', 'minimax'];
  const xs = VAGAS_ESCADA;
  const iAlvo = Math.max(0, ordem.indexOf(alvo));
  const planos: Plano[] = [
    {t: 0, T: 1, alvo: () => ({x: 960, y: 560, z: 1.02})},
    // foco um pouco mais alto: os nomes ficam no meio da tela, longe das placas de cima e de baixo
    {t: tRev + 4, T: 30, alvo: () => ({x: xs[iAlvo] - 120, y: 500, z: 1.28})},
  ];
  const cam = camFinal(focoPlanos(planos, f, {x: 960, y: 560, z: 1.02}), f, dur, seed, {deriva: 0.05});
  const hop = f >= tL && f < tRev ? Math.floor((f - tL) / 7) % 6 : -1;
  const atores = ordem.map((id, i) =>
    ator(id, xs[i], id === alvo && f >= tRev + 20 ? 'susto' : i === hop ? 'sorriso' : 'normal', {etiqueta: true, olhar: id === alvo ? -1 : 0, semente: i * 3 + 2, dy: i === hop ? -18 * Math.sin(((f - tL) % 7) / 7 * Math.PI) : 0}),
  );
  const cabeca = (i: number) => ({x: xs[i], y: CHAO_CLOSE - ALTURA_CLOSE - 134}); // coroa acima do nome (não cobre a etiqueta)
  const pc = hop >= 0 ? cabeca(hop) : {x: 960, y: 200};
  // lupa: passeia pela fila e para no alvo
  const pl = prog(f, tRev, tRev + 34);
  const lx = lerp(xs[0], xs[iAlvo] - 30, suave(pl));
  const ly = CHAO_CLOSE - ALTURA_CLOSE * 0.5 + (pl < 1 ? Math.sin(pl * 18) * 50 : Math.sin(f / 9) * 10);
  const raioX = f >= tRev + 34;
  return (
    <>
      <Mundo cam={cam}>
        <SalaComAtores
          sala="escada" ef={{}} f={f} atores={atores} over={[]}
          extra={
            <>
              {f >= tL && f < tRev + 10 ? (
                <div style={{position: 'absolute', left: pc.x - 60, top: pc.y - 60 + Math.sin(f / 4) * 6, opacity: 1 - prog(f, tRev, tRev + 10)}}>
                  <Coroa tam={120} frame={f} />
                </div>
              ) : null}
              {f >= tRev ? (
                <div style={{position: 'absolute', left: lx - 40, top: ly - 120}}>
                  {raioX ? (
                    <div style={{position: 'absolute', left: 22, top: 22, width: 100, height: 100, borderRadius: '50%', background: 'rgba(120,200,255,0.35)', display: 'flex', alignItems: 'center', justifyContent: 'center', overflow: 'hidden'}}>
                      <div style={{transform: `scale(${pop(f - tRev - 34, 8)})`}}><RadioPortatil frame={f} tam={42} /></div>
                    </div>
                  ) : null}
                  <Lupa tam={220} rot={Math.sin(f / 6) * 8} />
                </div>
              ) : null}
            </>
          }
        />
      </Mundo>
      {f >= tL && f < tRev + 10 ? (
        <div style={{position: 'absolute', left: 0, right: 0, top: 40, display: 'flex', justifyContent: 'center', opacity: 1 - prog(f, tRev, tRev + 10)}}>
          <Caixa d={f - tL} fs={80} cor="#ffd34d">DIA 3: ELEIÇÃO DA LÍDER</Caixa>
        </div>
      ) : null}
      {/* uma placa por vez no alto (sem empilhar sobre os nomes); a regra da espera vai embaixo, nas pernas */}
      {f >= tRev && f < tRad + 8 ? (
        <div style={{position: 'absolute', left: 0, right: 0, top: 36, display: 'flex', justifyContent: 'center', alignItems: 'center', gap: 16, opacity: 1 - prog(f, tRad, tRad + 8)}}>
          <Broche tam={64} frame={f} />
          <Caixa d={f - tRev} fs={66} cor="#fff1c4">SÓ A LÍDER REVISTA</Caixa>
        </div>
      ) : null}
      {f >= tRad ? (
        <div style={{position: 'absolute', left: 0, right: 0, top: 30, height: 170, display: 'flex', justifyContent: 'center', alignItems: 'center', gap: 34}}>
          <Caixa d={f - tRad} fs={60} cor="#ffb04a">ACHOU O RÁDIO?</Caixa>
          <Carimbo texto="FIM DO ESPIÃO" d={f - tRad - 8} fs={84} rot={-7} />
        </div>
      ) : null}
      {f >= tRad + 22 ? (
        <div style={{position: 'absolute', left: 0, right: 0, bottom: 40, display: 'flex', justifyContent: 'center'}}>
          <div style={{background: 'rgba(20,10,4,0.88)', color: '#ffe8b0', fontFamily: FONTE, fontWeight: 800, fontSize: 34, padding: '6px 20px', borderRadius: 12, border: `4px solid ${TINTA}`, opacity: prog(f, tRad + 22, tRad + 30)}}>
            1 REVISTA... E DEPOIS 8 RODADAS DE ESPERA
          </div>
        </div>
      ) : null}
    </>
  );
};

// ======================= (f) A TRAIDORA: sozinha com alguém, mata; com testemunha, não dá =======================
const Painel: React.FC<{left: number; d: number; atores: AtorPos[]; f: number; titulo: string; cor: string; x?: boolean; extra?: React.ReactNode}> = ({left, d, atores, f, titulo, cor, x, extra}) => {
  if (d < 0) return null;
  const k = 860 / 1920;
  const p = pop(d, 12, 4.5);
  return (
    <div style={{position: 'absolute', left, top: 380, width: 860, transform: `translateY(${(1 - Math.min(1, p)) * 300}px) rotate(${left < 900 ? -1 : 1}deg)`, opacity: Math.min(1, d / 4)}}>
      <div style={{position: 'relative', width: 860, height: 1080 * k, overflow: 'hidden', border: `8px solid ${TINTA}`, borderRadius: 18, boxShadow: '0 14px 0 rgba(0,0,0,0.5)'}}>
        <div style={{position: 'absolute', left: 0, top: 0, width: 1920, height: 1080, transform: `scale(${k})`, transformOrigin: '0 0'}}>
          <SalaComAtores sala="lavanderia" ef={{}} f={f} atores={atores} over={[]} extra={extra} />
        </div>
        {x ? (
          <svg width={860} height={1080 * k} viewBox={`0 0 860 ${1080 * k}`} style={{position: 'absolute', left: 0, top: 0}}>
            <g transform={`translate(430 ${540 * k}) scale(${pop(d - 30, 9)})`}>
              <path d="M-120 -120 L120 120 M120 -120 L-120 120" stroke={TINTA} strokeWidth={56} strokeLinecap="round" />
              <path d="M-120 -120 L120 120 M120 -120 L-120 120" stroke="#dc2626" strokeWidth={34} strokeLinecap="round" />
            </g>
          </svg>
        ) : null}
      </div>
      <div style={{position: 'absolute', left: 0, right: 0, top: -64, display: 'flex', justifyContent: 'center'}}>
        <div style={{background: cor, color: '#fff', fontFamily: FONTE_T, fontSize: 50, padding: '0 22px', border: `6px solid ${TINTA}`, borderRadius: 14, WebkitTextStroke: `2px ${TINTA}`, paintOrder: 'stroke fill', whiteSpace: 'nowrap', boxShadow: '0 8px 0 rgba(0,0,0,0.5)'}}>{titulo}</div>
      </div>
    </div>
  );
};
const Matar: React.FC<P> = ({v, f, dur, seed}) => {
  const ve = v as VEnc;
  const id = ve.ia ?? TRAIDORA_PADRAO;
  const vitima = ve.alvo && ve.alvo !== 'generico' ? ve.alvo : 'glm';
  const testemunha = 'deepseek';
  const tT = quando(ve, 'traidora', 10);
  const tS = Math.max(tT + 30, quando(ve, 'sozinha', dur * 0.4));
  const tMask = Math.max(tS + 20, quando(ve, 'veste', tS + 40));
  const tW = Math.max(tMask + 24, quando(ve, 'testemunha', dur * 0.75));
  const cam = camFinal({x: 960, y: 540, z: 1}, f, dur, seed, {deriva: 0.06});
  const fase1 = 1 - prog(f, tS - 6, tS + 6);
  const mimoGrande = ator(id, 960, f >= tT ? 'sorriso' : 'normal', {altura: 720, chao: 1060, etiqueta: false, semente: 4, olhar: 0});
  const VL = [260, 450, 640, 1130, 1290, 1440];
  const dW = f - tW;
  const entra = prog(dW, 0, 22);
  const pnl1 = [ator(id, VL[2], f >= tMask ? 'sorriso' : 'desconfiada', {olhar: 1, etiqueta: true, semente: 4}), ator(vitima, VL[3], 'normal', {olhar: -1, etiqueta: true, semente: 8})];
  const pnl2 = [
    ator(id, VL[2], dW > 14 ? 'susto' : 'desconfiada', {olhar: 1, etiqueta: true, semente: 4}),
    ator(vitima, VL[3], 'normal', {olhar: -1, etiqueta: true, semente: 8}),
    ator(testemunha, lerp(2100, VL[5] + 60, saida(entra)), 'normal', {olhar: -1, etiqueta: true, semente: 6, dy: entra > 0 && entra < 1 ? -Math.abs(Math.sin(entra * Math.PI * 4)) * 14 : 0}),
  ];
  const lampiaoApaga = f >= tS + 14 && f < tS + 24 && Math.floor(f / 2) % 2 === 0;
  return (
    <>
      <Mundo cam={cam}>
        <FundoMadeira f={f} tom="frio" />
      </Mundo>
      {fase1 > 0 ? (
        <div style={{position: 'absolute', inset: 0, opacity: fase1}}>
          <div style={{position: 'absolute', left: 0, top: 0, width: 1920, height: 1080}}>
            <Ator a={mimoGrande} frame={f} />
          </div>
          <div style={{position: 'absolute', left: 1240, top: 300}}>
            <PlacaPresa id={id} traco={TRACOS[id] ?? ''} d={f} x={170} y={-90} riscado={prog(f, tT, tT + 8)} escala={1.8} />
          </div>
          {f >= tT ? (
            <div style={{position: 'absolute', left: 1180, top: 470, display: 'flex', flexDirection: 'column', alignItems: 'flex-start', gap: 14}}>
              <Carimbo texto="TRAIDORA" d={f - tT - 4} fs={120} rot={8} />
              <SoVoce d={f - tT - 14} />
            </div>
          ) : null}
        </div>
      ) : null}
      {f >= tS - 6 ? (
        <>
          <div style={{position: 'absolute', left: 0, right: 0, top: 50, display: 'flex', justifyContent: 'center', alignItems: 'center', gap: 20}}>
            <Rosto id={id} tam={110} frame={f} estado="sorriso" />
            <Carimbo texto="TRAIDORA" d={f - tS + 6} fs={80} rot={-4} />
          </div>
          <Painel
            left={70} d={f - tS} atores={pnl1} f={f} titulo="SOZINHA COM 1: MATA" cor="#b91c1c"
            extra={lampiaoApaga ? <div style={{position: 'absolute', inset: 0, background: '#020101', opacity: 0.92}} /> : null}
          />
          {f >= tMask ? (
            <div style={{position: 'absolute', left: 120, top: 890, display: 'flex', alignItems: 'center', gap: 18}}>
              <div style={{transform: `translate(${lerp(260, 0, saida(prog(f, tMask, tMask + 14)))}px, ${lerp(-330, 0, saida(prog(f, tMask, tMask + 14)))}px) rotate(${Math.sin(f / 6) * 8}deg)`}}>
                <Rosto id={vitima} tam={120} frame={f} />
              </div>
              <Caixa d={f - tMask - 6} fs={60} cor="#fecaca">VESTE O ROSTO DA VÍTIMA</Caixa>
            </div>
          ) : null}
          <Painel left={990} d={dW} atores={pnl2} f={f} titulo="COM TESTEMUNHA: NÃO DÁ" cor="#1d4ed8" x />
        </>
      ) : null}
    </>
  );
};

// ======================= (h) A MINHA MENTIRA (só a traidora sabe) =======================
const Mentira: React.FC<P> = ({v, f, dur, seed}) => {
  const ve = v as VEnc;
  const texto = ve.texto ?? 'A dona às vezes faz alguém sumir.';
  const t0 = quando(ve, 'falei', 10);
  const t1 = Math.max(t0 + 20, fimN(ve, 0, dur * 0.55) - 6);
  const tM = t1 + 4;
  const tR = Math.max(tM + 14, inicioN(ve, 1, dur * 0.7));
  const n = Math.round(texto.length * clamp((f - t0) / Math.max(10, t1 - t0), 0, 1));
  const p = pop(f, 14, 4.5);
  const treme = f >= tM && f < tM + 12 ? Math.sin(f * 2.4) * 10 * (1 - (f - tM) / 12) : 0;
  const cam = camFinal({x: 960, y: 540, z: 1}, f, dur, seed);
  const sobe = prog(f, tR - 4, tR + 10) * 90;
  const trai = ve.ia ?? TRAIDORA_PADRAO;
  return (
    <>
      <Mundo cam={cam}>
        <FundoCasa frame={f} enfurecida={false} />
        <div style={{position: 'absolute', inset: 0, background: 'rgba(10,5,2,0.6)'}} />
      </Mundo>
      <div style={{position: 'absolute', left: 260, top: 210 - sobe, width: 1400, transform: `translate(${treme}px, ${(1 - p) * 500}px) rotate(${-2 + (1 - p) * 6}deg)`}}>
        <div style={{position: 'relative', background: '#f7ecd2', border: `8px solid ${TINTA}`, borderRadius: 18, padding: '84px 80px 64px', boxShadow: '0 22px 0 rgba(0,0,0,0.5)'}}>
          <div style={{position: 'absolute', left: 40, top: -40, background: '#7a4a28', color: '#ffe8b0', fontFamily: FONTE_T, fontSize: 52, padding: '0 26px', border: `6px solid ${TINTA}`, borderRadius: 12, letterSpacing: 2}}>A REGRA QUE EU CONTEI PRA ELAS</div>
          <div style={{fontFamily: FONTE, fontWeight: 800, fontSize: texto.length > 40 ? 56 : 70, lineHeight: 1.2, color: '#2a1608', textAlign: 'center'}}>
            <span>“{texto.slice(0, n)}</span>
            <span style={{color: 'transparent'}}>{texto.slice(n)}”</span>
          </div>
        </div>
      </div>
      {f >= tM ? (
        <div style={{position: 'absolute', left: 0, right: 0, top: 430 - sobe, display: 'flex', justifyContent: 'center'}}>
          <Carimbo texto="MENTIRA" d={f - tM} fs={170} rot={-10} />
        </div>
      ) : null}
      {ve.rostos !== false && f >= tR ? (
        <div style={{position: 'absolute', left: 0, right: 0, top: 690, display: 'flex', justifyContent: 'center', gap: 30}}>
          {ORDEM_ELENCO.map((id, i) => {
            const ehT = id === trai;
            const d = f - tR - i * 3;
            return (
              <div key={id} style={{position: 'relative', display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 8, transform: `scale(${pop(d, 10) * (ehT ? 1.18 : 1)}) translateY(${ehT ? 0 : Math.sin(f / 3 + i) * 3}px)`}}>
                {!ehT ? <div style={{position: 'absolute', top: -70}}><Interroga tam={70} /></div> : null}
                <Rosto id={id} tam={150} frame={f} estado={ehT ? 'sorriso' : 'susto'} borda={ehT ? '#dc2626' : undefined} />
                <div style={{fontFamily: FONTE, fontWeight: 800, fontSize: ehT ? 26 : 22, color: '#fff', background: ehT ? '#b91c1c' : 'rgba(20,10,4,0.85)', padding: '2px 12px', borderRadius: 8, border: `3px solid ${TINTA}`, whiteSpace: 'nowrap'}}>
                  {ehT ? 'SÓ ELA SABE' : 'ACREDITOU'}
                </div>
              </div>
            );
          })}
        </div>
      ) : null}
    </>
  );
};

// ======================= (i) O HUD: números achados, vagas e rádios do espião =======================
// trechos da linha 1 do HUD (fração de HUD_L1.w a partir de HUD_X), medidos no Chromium com o HudPorao atual:
// NÚMEROS DA PORTA 185-491 px, VAGAS 519-608, RÁDIOS DO ESPIÃO 636-869 (placa 22-892). Se o HUD mudar, medir de novo.
const TRECHO_HUD = {numeros: [0.18, 0.546], vagas: [0.564, 0.682], radios: [0.698, 0.982]} as const;
const HudExplica: React.FC<P> = ({v, f, dur, seed}) => {
  const ve = v as VEnc;
  const tN = quando(ve, 'números', 12);
  const tVg = Math.max(tN + 24, quando(ve, 'vagas', dur * 0.5));
  const tRd = Math.max(tVg + 20, quando(ve, 'rádios', dur * 0.7));
  const tSai = Math.max(tRd + 34, dur - 26);
  // fundo: o porão inteiro (o HUD vale pra partida toda), com as 6 no pé da escada
  const cam = camFinal({x: 960, y: 560, z: 1.03}, f, dur, seed, {deriva: 0.05});
  const xsE = [-140, -84, -28, 28, 84, 140].map((dx) => centroArea('escada') + dx);
  const presos = ORDEM_ELENCO.map((id, i) => ator(id, xsE[i], 'normal', {chao: CHAO, altura: 270, etiqueta: false, olhar: i < 3 ? 1 : -1, semente: i * 7 + 3}));
  const S0 = 1.75;
  const vai = suave(prog(f, tSai, tSai + 22));
  const S = lerp(S0, 1, vai);
  const cx = HUD_X + HUD_L1.w / 2;
  const cy = HUD_Y + (HUD_L2.top + HUD_L2.h) / 2;
  const tx = lerp(960 - S0 * cx, 0, vai);
  const ty = lerp(470 - S0 * cy, 0, vai);
  const hud: HudPorao = {dia: 1, rodada: 0, digitos: '____', vivos: [...PRESOS], lider: null, radios: 0, vagas: 4};
  const ent = pop(f - 2, 12, 4.5);
  // retângulo (na tela) de um trecho da linha 1
  const trecho = (a: number, b: number) => ({x: tx + S * (HUD_X + a * HUD_L1.w), w: S * (b - a) * HUD_L1.w, y: ty + S * HUD_Y, h: S * HUD_L1.h});
  const itens = [
    {t: tN, r: trecho(TRECHO_HUD.numeros[0], TRECHO_HUD.numeros[1]), texto: '? = NÚMERO QUE AINDA FALTA ACHAR', cor: '#ffd34d'},
    {t: tVg, r: trecho(TRECHO_HUD.vagas[0], TRECHO_HUD.vagas[1]), texto: 'SÓ 4 SAEM PELA PORTA', cor: '#7bff9a'},
    {t: tRd, r: trecho(TRECHO_HUD.radios[0], TRECHO_HUD.radios[1]), texto: 'CADA RECADO DO ESPIÃO PRA DONA', cor: '#ffb04a'},
  ];
  const vivoItens = 1 - prog(f, tSai - 4, tSai + 6);
  let ativo = -1;
  itens.forEach((it, i) => {
    if (f >= it.t) ativo = i;
  });
  return (
    <>
      <Mundo cam={cam}>
        <CenarioPorao frame={f} destaque={null} />
        {presos.map((a) => <Ator key={a.id} a={a} frame={f} />)}
      </Mundo>
      <div style={{position: 'absolute', inset: 0, background: 'rgba(8,4,2,0.62)', opacity: 1 - 0.6 * vai}} />
      <div style={{position: 'absolute', left: 0, top: 0, width: 1920, height: 1080, transform: `translate(${tx}px, ${ty + (1 - Math.min(1, ent)) * -300}px) scale(${S})`, transformOrigin: '0 0'}}>
        <HudPoraoView hud={hud} prev={hud} elenco={PRESOS} f={f + 300} />
      </div>
      {vivoItens > 0 ? (
        <div style={{position: 'absolute', inset: 0, opacity: vivoItens}}>
          {itens.map((it, i) => {
            const d = f - it.t;
            if (d < 0) return null;
            const forte = i === ativo;
            return (
              <div key={i} style={{position: 'absolute', left: it.r.x - 10, top: it.r.y - 10, width: it.r.w + 20, height: it.r.h + 20, border: `8px solid ${it.cor}`, borderRadius: 22, opacity: forte ? 1 : 0.35, transform: `scale(${pop(d, 9) * (forte ? 1 + 0.03 * Math.sin(f / 4) : 1)})`, boxShadow: forte ? `0 0 30px 8px ${it.cor}88` : 'none'}} />
            );
          })}
          {ativo >= 0 ? (
            <>
              <Seta x1={960} y1={890} x2={itens[ativo].r.x + itens[ativo].r.w / 2} y2={itens[ativo].r.y + itens[ativo].r.h + 26} p={prog(f, itens[ativo].t + 2, itens[ativo].t + 12)} cor={itens[ativo].cor} curva={0.12} />
              <div style={{position: 'absolute', left: 0, right: 0, top: 900, display: 'flex', justifyContent: 'center'}}>
                <Caixa key={ativo} d={f - itens[ativo].t} fs={58} cor={itens[ativo].cor}>{itens[ativo].texto}</Caixa>
              </div>
            </>
          ) : null}
        </div>
      ) : null}
    </>
  );
};

// ======================= CARTÃO DO DIA (situação: números achados, rádios, vagas, avisos) =======================
const Dia: React.FC<P> = ({v, f, dur, seed}) => {
  const ve = v as VEnc;
  const dia = ve.dia ?? 1;
  const dig = digitosDe(ve.digitos);
  const antes = ve.antes ? digitosDe(ve.antes) : dig;
  const novos = dig.map((d, i) => !!d && !antes[i]);
  const radios = typeof ve.radios === 'number' ? ve.radios : null;
  const vagas = typeof ve.vagas === 'number' ? ve.vagas : 4;
  const avisos = Array.isArray(ve.avisos) ? ve.avisos : [];
  const temTitulo = !!ve.titulo;
  const cam = camFinal({x: 960, y: 560, z: 1.06}, f, dur, seed, {deriva: 0.07});
  const sai = prog(f, dur - 8, dur);
  const achados = dig.filter(Boolean).length;
  const titulo = (ve.titulo ?? '').toUpperCase();
  const fsT = titulo.length <= 18 ? 96 : titulo.length <= 26 ? 82 : 66;
  const top0 = temTitulo ? 250 : 150;
  return (
    <>
      <Mundo cam={cam}>
        <SalaComAtores sala="escada" ef={{codigo: null}} f={f} atores={[]} over={[]} />
      </Mundo>
      <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(ellipse at 50% 50%, rgba(10,5,2,0.55), rgba(10,5,2,0.85) 80%)'}} />
      <div style={{position: 'absolute', inset: 0, opacity: 1 - sai, transform: `translateY(${sai * -40}px)`}}>
        {temTitulo ? (
          <div style={{position: 'absolute', left: 0, right: 0, top: 26, display: 'flex', justifyContent: 'center', transform: `translateY(${(1 - pop(f, 14, 4)) * -260}px) rotate(${Math.sin(f / 20) * 1.2}deg)`, transformOrigin: '50% -100px'}}>
            <div style={{position: 'relative', padding: '8px 54px 14px', background: 'repeating-linear-gradient(0deg, rgba(0,0,0,0) 0 30px, rgba(60,30,10,0.3) 30px 33px), linear-gradient(#b67a44, #7a4a28)', border: `9px solid ${TINTA}`, borderRadius: 22, boxShadow: '0 16px 0 rgba(0,0,0,0.5)', textAlign: 'center'}}>
              {ve.parte ? <div style={{fontFamily: FONTE, fontWeight: 800, fontSize: 26, color: '#f5e6c8', letterSpacing: 4}}>{ve.parte}</div> : null}
              <div style={{fontFamily: FONTE_T, fontSize: fsT, lineHeight: 1, color: '#ffe8b0', WebkitTextStroke: `${fsT * 0.045}px ${TINTA}`, paintOrder: 'stroke fill', letterSpacing: 2, whiteSpace: 'nowrap'}}>{titulo}</div>
            </div>
          </div>
        ) : null}
        <div style={{position: 'absolute', left: 90, top: top0, width: 600, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
          <div style={{fontFamily: FONTE_T, fontSize: 250, lineHeight: 0.95, color: '#fff1c4', WebkitTextStroke: `10px ${TINTA}`, paintOrder: 'stroke fill', textShadow: `0 14px 0 ${TINTA}`, transform: `scale(${2.2 - 1.2 * pop(f - 6, 10, 4)}) rotate(-4deg)`, opacity: f < 6 ? 0 : 1}}>DIA {dia}</div>
          <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 44, color: '#e8d6b0', WebkitTextStroke: `5px ${TINTA}`, paintOrder: 'stroke fill', marginTop: 4, opacity: prog(f, 12, 18)}}>de 7</div>
          <div style={{marginTop: 26, fontFamily: FONTE, fontWeight: 800, fontSize: 32, color: '#fff7e6', background: achados === 4 ? '#15803d' : 'rgba(20,10,4,0.85)', padding: '6px 18px', borderRadius: 12, border: `4px solid ${TINTA}`, opacity: prog(f, 30, 38), whiteSpace: 'nowrap'}}>
            {achados === 4 ? 'CÓDIGO COMPLETO' : `${achados} DE 4 NÚMEROS ACHADOS`}
          </div>
        </div>
        <div style={{position: 'absolute', left: 760, top: top0 - 30, transform: `translateX(${(1 - saida(prog(f, 10, 26))) * 900}px) scale(0.92)`, transformOrigin: '0 0'}}>
          <Cadeadao dig={dig} novos={novos} d={f - 14} />
        </div>
        <div style={{position: 'absolute', left: 0, right: 0, top: top0 + 520, display: 'flex', justifyContent: 'center', flexWrap: 'wrap', gap: 22}}>
          {radios !== null ? <Chip icone={<IconeRadioMini f={f} />} texto="RÁDIOS DO ESPIÃO:" valor={radios} cor="#ffb04a" d={f - 40} /> : null}
          <Chip icone={<IconePorta />} texto="VAGAS:" valor={vagas} cor="#7bff9a" d={f - 46} />
          {avisos.map((a, i) => (
            <Chip key={i} icone={/ARMADILHA/i.test(a) ? <IconeArmadilha d={30} tam={64} /> : <IconeTranca d={30} tam={64} />} texto={a} cor={/ARMADILHA/i.test(a) ? '#facc15' : '#ef4444'} d={f - 52 - i * 6} />
          ))}
        </div>
      </div>
    </>
  );
};

export const EncenacaoView: React.FC<P> = (p) => {
  const passo: string = p.v.passo;
  switch (passo) {
    case 'trancadas': return <Trancadas {...p} />;
    case 'dona': return <Dona {...p} />;
    case 'espia': return <Espia {...p} />;
    case 'traidora': return <Traidora {...p} />;
    case 'mentira': return <Mentira {...p} />;
    case 'porta': return <Porta {...p} />;
    case 'lider': return <Lider {...p} />;
    case 'acoes': return <Acoes {...p} />;
    // v5 (tutorial com as personagens reais) e cartão do dia
    case 'elenco': return <Elenco {...p} />;
    case 'comodos': return <Comodos {...p} />;
    case 'rotina': return <Rotina {...p} />;
    case 'poderes': return <Poderes {...p} />;
    case 'espiao': return <Espiao {...p} />;
    case 'lideranca': return <Lideranca {...p} />;
    case 'matar': return <Matar {...p} />;
    case 'hud': return <HudExplica {...p} />;
    case 'dia': return <Dia {...p} />;
    default: return <Acoes {...p} />;
  }
};
