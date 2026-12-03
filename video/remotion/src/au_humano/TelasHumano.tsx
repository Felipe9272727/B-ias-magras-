// Telas cheias do AMONG US HUMANO VS 9 IAS: mesa de reuniao (grid 5x2 para 10 jogadores, nomes grandes e legiveis),
// votacao, ejecao, cartoes de funcao, elenco, placar e encerramento. Destaque limpo em SVG para o Roxo (VOCE)
// quando vivo e marcador de expulso/morto quando fora. ZERO emojis.
import React from 'react';
import {AbsoluteFill, interpolate, spring, useVideoConfig} from 'remotion';
import {Crewmate4} from '../amongus/Crewmate4';
import {Cabeca, Chip, corDe, CrachaVoce, FONTE, PAINEL} from './HudHumano';
import {corHumano, corTime, papelNome, type Log} from './JogoHumano';

// Na lingua portuguesa, entre as 10 cores do modo humano, apenas Rosa e feminina ("a Rosa").
const FEM = new Set(['Rosa']);

const cl = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const CONTORNO = (px: number): React.CSSProperties => ({WebkitTextStroke: `${px}px #000`, paintOrder: 'stroke fill'});
const rnd = (i: number) => {
  const x = Math.sin(i * 127.1 + 311.7) * 43758.5453;
  return x - Math.floor(x);
};
const SALA: Record<string, string> = {
  Refeitorio: 'Refeitório',
  Navegacao: 'Navegação',
  Comunicacoes: 'Comunicações',
  Deposito: 'Depósito',
  Eletrica: 'Elétrica',
  MotorInferior: 'Motor Inferior',
  Seguranca: 'Segurança',
  MotorSuperior: 'Motor Superior',
};

export const Estrelas: React.FC<{f: number; vel?: number}> = ({f, vel = 3}) => (
  <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 40%, #16224a, #050814 75%)'}}>
    {Array.from({length: 140}).map((_, i) => {
      const z = 0.3 + rnd(i) * 0.7;
      return (
        <div
          key={i}
          style={{
            position: 'absolute',
            left: (((rnd(i + 200) * 2100 - f * vel * z) % 2100) + 2100) % 2100 - 90,
            top: rnd(i + 400) * 1080,
            width: 2 + z * 4,
            height: 2 + z * 4,
            borderRadius: 4,
            background: '#fff',
            opacity: 0.3 + z * 0.6,
          }}
        />
      );
    })}
  </AbsoluteFill>
);

const naReuniao = (log: Log, idx: number) => {
  const r = log.reunioes[Math.max(0, Math.min(log.reunioes.length - 1, idx))];
  const hCor = corHumano(log);
  const tAntes = Math.max(0, Math.min(log.tiques.length - 1, r.tique - 2));
  const tDepois = Math.max(0, Math.min(log.tiques.length - 1, r.tique - 1));
  const antes = log.tiques[tAntes].estados;
  const depois = log.tiques[tDepois].estados;
  return log.jogadores.map((j) => {
    const a = antes.find((e) => e.cor === j.cor) ?? depois.find((e) => e.cor === j.cor);
    const d = depois.find((e) => e.cor === j.cor) ?? a;
    const e = r.tique <= 1 && d ? {...d, vivo: true} : a ?? d;
    const vivo = j.cor in r.votos || Boolean(e?.vivo && d?.vivo && !e?.ejetado);
    const ejetado = !vivo && Boolean(e?.ejetado || a?.ejetado || d?.ejetado);
    return {
      cor: j.cor,
      modelo: j.modelo,
      papel: e?.papel ?? j.papel,
      time: e?.time ?? j.time,
      ehHumano: Boolean(j.ehHumano || j.cor === hCor),
      vivo,
      ejetado,
    };
  });
};

// ---------- close de quem fala na reuniao (alterna com a Mesa para a tela nao ficar parada) ----------
export const CloseFala: React.FC<{log: Log; idx: number; f: number; cor: string; inicio: number; dur: number; pensa?: boolean; lado: number; segredo?: boolean}> = ({log, idx, f, cor, inicio, dur, pensa, lado, segredo}) => {
  const {fps} = useVideoConfig();
  const g = Math.max(0, f - inicio);
  const js = naReuniao(log, idx);
  const j = js.find((x) => x.cor === cor);
  if (!j) return null;
  const e = spring({frame: g, fps, config: {damping: 15, stiffness: 150}});
  const k = interpolate(g, [0, Math.max(1, dur)], [0, 1], cl);
  const esq = lado % 2 === 0;
  const tom = corDe(cor);
  const pulo = pensa ? Math.sin(g / 22) * 5 : Math.abs(Math.sin(g / 5)) * -9;
  return (
    <AbsoluteFill style={{overflow: 'hidden'}}>
      <Estrelas f={f} vel={pensa ? 0.8 : 2.4} />
      <AbsoluteFill style={{background: `radial-gradient(ellipse at ${esq ? 30 : 70}% 42%, ${pensa ? '#7c3aed' : tom}88, transparent 62%)`}} />
      <AbsoluteFill style={{transform: `scale(${1 + 0.07 * k})`, transformOrigin: `${esq ? 30 : 70}% 40%`}}>
        <div style={{position: 'absolute', top: 150, height: 540, width: 620, left: esq ? 220 : 1080, display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `translate(${(1 - e) * (esq ? -500 : 500)}px, ${pulo}px)`}}>
          <Crewmate4 cor={cor} size={430} t={f} virado={!esq} />
        </div>
        <div style={{position: 'absolute', top: 250, width: 820, left: esq ? 900 : 200, display: 'flex', flexDirection: 'column', alignItems: esq ? 'flex-start' : 'flex-end', gap: 16, opacity: Math.min(1, e), transform: `translateX(${(1 - e) * (esq ? 300 : -300)}px)`}}>
          <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 128, lineHeight: 1, color: j.time === 'impostor' && !segredo ? '#ff5a4a' : '#fff', ...CONTORNO(12)}}>{cor}</span>
          <span style={{fontFamily: FONTE, fontWeight: 800, fontSize: 44, lineHeight: 1.1, color: '#dbeafe', ...CONTORNO(6)}}>{j.ehHumano ? 'Felipe · Humano' : j.modelo}</span>
          {segredo ? null : <Chip papel={j.papel} time={j.time} fs={34} />}
        </div>
      </AbsoluteFill>
      <div style={{position: 'absolute', left: 0, right: 0, top: 24, display: 'flex', justifyContent: 'center', gap: 12}}>
        {js.filter((x) => x.vivo).map((x) => (
          <div key={x.cor} style={{opacity: x.cor === cor ? 1 : 0.6, transform: `scale(${x.cor === cor ? 1.15 : 1})`}}>
            <Cabeca cor={x.cor} s={70} borda={x.cor === cor ? '#ffd84d' : '#000'} />
          </div>
        ))}
      </div>
    </AbsoluteFill>
  );
};

// ---------- mesa de reuniao (5x2 para 10 jogadores, nomes grandes e legiveis) ----------
export const Mesa: React.FC<{
  log: Log;
  idx: number;
  f: number;
  dur: number;
  fase: 'discussao' | 'votos';
  falando?: string[];
  segredo?: boolean;
  temBalao?: boolean;
  ocupadoEmbaixo?: boolean;
  memeLado?: 'left' | 'right' | null;
}> = ({log, idx, f, dur, fase, falando = [], segredo, temBalao, ocupadoEmbaixo, memeLado = null}) => {
  const {fps} = useVideoConfig();
  const r = log.reunioes[Math.max(0, Math.min(log.reunioes.length - 1, idx))];
  const js = naReuniao(log, idx);
  const eleitores = Object.keys(r.votos);
  const ini = 14;
  const fimV = Math.max(ini + 30, Math.min(dur * 0.62, ini + eleitores.length * 9));
  const nV = fase === 'votos' ? Math.floor(interpolate(f, [ini, fimV], [0, eleitores.length], cl)) : 0;
  const carimbo = fase === 'votos' ? f - (fimV + 10) : -1;
  const pulos = eleitores.slice(0, nV).filter((e) => r.votos[e] === 'pular');
  const motivos = segredo ? [] : r.motivos ?? [];
  const titulo = r.tipo === 'corpo' ? `CORPO ENCONTRADO: ${String(r.corpo ?? '').toUpperCase()}` : 'REUNIÃO DE EMERGÊNCIA';
  const resultado = r.expulso ? `${r.expulso.toUpperCase()} ${FEM.has(r.expulso) ? 'EXPULSA' : 'EXPULSO'}` : 'NINGUÉM EXPULSO';
  const ehVotos = fase === 'votos';
  const cols = js.length <= 10 ? 5 : 4;
  const cardH = cols === 5 ? (ehVotos ? 246 : 264) : (ehVotos ? 194 : 216);
  const gridBottom = 96 + Math.ceil(js.length / cols) * cardH + (Math.ceil(js.length / cols) - 1) * (ehVotos ? 12 : 14);
  const ocupado = Boolean(ocupadoEmbaixo || temBalao);

  // Camera de estudio na discussao: aproxima suavemente de quem fala
  const falIdx = fase === 'discussao' && falando.length > 0 ? js.findIndex((j) => falando.includes(j.cor)) : -1;
  const focoCol = falIdx >= 0 ? falIdx % cols : (cols - 1) / 2;
  const focoRow = falIdx >= 0 ? Math.floor(falIdx / cols) : 0.5;
  const ox = falIdx >= 0 ? 14 + focoCol * (72 / Math.max(1, cols - 1)) : 50;
  const oy = falIdx >= 0 ? 22 + focoRow * 32 : 24;
  const zoomBase = 1 + 0.025 * (dur > 1 ? f / dur : 0);
  const zoomMesa = ehVotos ? zoomBase : falIdx >= 0 ? 1.045 : zoomBase;

  return (
    <AbsoluteFill>
      <Estrelas f={f} vel={1.2} />

      {/* Cabecalho */}
      <div style={{position: 'absolute', left: 40, right: 40, top: 18, height: 64, display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 20, zIndex: 10}}>
        <div style={{display: 'flex', alignItems: 'baseline', gap: 18, minWidth: 0, overflow: 'hidden'}}>
          <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 44, color: r.tipo === 'corpo' ? '#ff5a4a' : '#ffd84d', whiteSpace: 'nowrap', ...CONTORNO(6)}}>{titulo}</span>
          <span style={{fontFamily: FONTE, fontWeight: 800, fontSize: 23, color: '#cfe0ff', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis'}}>
            partida {log.partida} · tique {r.tique} · {r.chamador} chamou · {SALA[r.sala] ?? r.sala}
          </span>
        </div>
        {carimbo >= 0 && ocupado ? (
          <div style={{flex: 'none', fontFamily: FONTE, fontWeight: 900, fontSize: 28, color: '#fff', background: r.expulso ? '#d81818' : '#3a4a6a', border: '4px solid #fff', borderRadius: 12, padding: '3px 18px', boxShadow: '0 6px 0 #0008', whiteSpace: 'nowrap', ...CONTORNO(2)}}>
            {resultado}
          </div>
        ) : null}
      </div>

      <AbsoluteFill style={{transform: `scale(${zoomMesa})`, transformOrigin: `${ox}% ${oy}%`}}>
        <div style={{position: 'absolute', left: 40, top: 96, width: 1840, display: 'grid', gridTemplateColumns: `repeat(${cols}, 1fr)`, gap: ehVotos ? 12 : 14}}>
          {js.map((j, i) => {
            const fala = falando.includes(j.cor);
            const votos = eleitores.slice(0, nV).filter((e) => r.votos[e] === j.cor);
            const alvo = carimbo >= 0 && r.expulso === j.cor;
            const ent = spring({frame: f - i * 1.2, fps, config: {damping: 15}});
            const opBase = !j.vivo
              ? 0.52
              : fase === 'discussao' && falando.length > 0 && !fala
                ? 0.66
                : carimbo >= 0 && r.expulso && !alvo
                  ? 0.72
                  : 1;
            const cardBg = !j.vivo
              ? '#242b3b'
              : alvo
                ? '#ffd4d4'
                : j.ehHumano
                  ? '#f3e8ff'
                  : '#edf2fa';
            const cardBorder = fala
              ? '#ffd84d'
              : alvo
                ? '#e01818'
                : j.ehHumano && j.vivo
                  ? '#9333ea'
                  : j.ehHumano && !j.vivo
                    ? '#991b1b'
                    : '#0b1020';
            const cardShadow = fala
              ? '0 0 38px #ffd84ddd, 0 8px 0 #0008'
              : alvo
                ? '0 0 40px #ff2222cc, 0 8px 0 #0008'
                : j.ehHumano && j.vivo
                  ? '0 0 26px rgba(168,85,247,0.45), 0 7px 0 #0008'
                  : '0 6px 0 #0007';

            return (
              <div
                key={j.cor}
                style={{
                  position: 'relative',
                  height: cardH,
                  borderRadius: 18,
                  padding: cols === 5 ? '12px 14px' : '8px 12px',
                  boxSizing: 'border-box',
                  background: cardBg,
                  border: `5px solid ${cardBorder}`,
                  opacity: opBase * ent,
                  display: 'flex',
                  flexDirection: 'column',
                  justifyContent: 'space-between',
                  transform: `scale(${fala ? 1.05 : alvo ? 1.03 : 1}) translateY(${(1 - ent) * 26 + (j.vivo ? Math.sin((f + i * 17) / 21) * 2 : 0)}px)`,
                  zIndex: fala ? 5 : alvo ? 4 : j.ehHumano ? 2 : 1,
                  boxShadow: cardShadow,
                }}
              >
                {fala && fase === 'discussao' ? (
                  <div style={{position: 'absolute', right: 10, top: -15, fontFamily: FONTE, fontWeight: 900, fontSize: 15, letterSpacing: 1.5, color: '#0b1020', background: '#ffd84d', border: '3px solid #000', borderRadius: 8, padding: '0 9px'}}>
                    EM FALA
                  </div>
                ) : null}

                <div style={{display: 'flex', gap: 12, alignItems: 'center'}}>
                  <Cabeca cor={j.cor} s={cols === 5 ? (ehVotos ? 94 : 104) : (ehVotos ? 88 : 98)} morto={!j.vivo} borda={j.ehHumano && j.vivo ? '#7c3aed' : '#000'} />
                  <div style={{minWidth: 0, flex: 1}}>
                    <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: cols === 5 ? 36 : 32, lineHeight: 1.04, color: !j.vivo ? '#cbd5e1' : j.time === 'impostor' && !segredo ? '#cc0c0c' : j.ehHumano ? '#3b0764' : '#0b1020'}}>
                      {j.cor}
                    </div>
                    {j.ehHumano ? (
                      <div style={{marginTop: 5}}>
                        <CrachaVoce vivo={j.vivo} ejetado={j.ejetado} fs={15} compacto />
                      </div>
                    ) : !j.vivo ? (
                      <div style={{marginTop: 4, display: 'inline-block', fontFamily: FONTE, fontWeight: 900, fontSize: 14, letterSpacing: 1, color: '#fecaca', background: '#451a1a', border: '2px solid #ef4444', borderRadius: 6, padding: '0 7px'}}>
                        {j.ejetado ? 'EXPULSO' : 'MORTO'}
                      </div>
                    ) : null}
                  </div>
                  {votos.length ? (
                    <div style={{marginLeft: 'auto', fontFamily: FONTE, fontWeight: 900, fontSize: 54, lineHeight: 1, color: '#e01818', ...CONTORNO(4)}}>
                      {votos.length}
                    </div>
                  ) : null}
                </div>

                {/* Nome da IA grande em largura total + papel */}
                <div style={{display: 'flex', flexDirection: 'column', gap: 5}}>
                  <div style={{fontFamily: FONTE, fontWeight: 800, fontSize: cols === 5 ? 23 : 19, lineHeight: 1.1, color: !j.vivo ? '#cbd5e1' : j.ehHumano ? '#581c87' : '#1e293b', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis'}}>
                    {j.ehHumano ? 'Felipe · Humano' : j.modelo}
                  </div>
                  <div style={{display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 8}}>
                    {segredo ? <span /> : <Chip papel={j.papel} time={j.time} fs={16} />}
                    <div style={{display: 'flex', gap: 4, flexWrap: 'nowrap', overflow: 'hidden'}}>
                      {votos.map((e) => (
                        <span key={e} style={{width: 18, height: 18, borderRadius: 9, background: corDe(e), border: '2.5px solid #000', flex: 'none'}} />
                      ))}
                    </div>
                  </div>
                </div>
              </div>
            );
          })}
        </div>

        {/* Faixa de contagem de votos logo abaixo do grid 5x2 */}
        {ehVotos ? (
          <div style={{position: 'absolute', left: 40, right: 40, top: gridBottom + 18, display: 'flex', alignItems: 'center', gap: 18}}>
            <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 32, color: '#fff', ...CONTORNO(5)}}>
              QUEM VOTOU EM QUEM · {nV}/{eleitores.length} votos
            </span>
            {pulos.length ? (
              <span style={{fontFamily: FONTE, fontWeight: 800, fontSize: 24, color: '#cfe0ff', background: 'rgba(15,23,42,0.8)', border: '2px solid rgba(255,255,255,0.2)', borderRadius: 10, padding: '2px 14px'}}>
                pularam: {pulos.length}
              </span>
            ) : null}
          </div>
        ) : null}

        {ehVotos && motivos.length && !ocupado && carimbo < 3 ? (
          <div style={{position: 'absolute', left: memeLado === 'left' ? 464 : 40, right: memeLado === 'right' ? 464 : 40, top: gridBottom + 74, display: 'flex', gap: 18, opacity: carimbo >= 0 ? interpolate(carimbo, [0, 3], [1, 0], cl) : 1}}>
            {motivos.map((m, i) => {
              const a = interpolate(f, [ini + 6 + i * 10, ini + 16 + i * 10], [0, 1], cl);
              return (
                <div key={m.cor} style={{flex: 1, display: 'flex', gap: 14, alignItems: 'flex-start', background: '#0b1020ee', border: `4px solid ${corDe(m.cor)}`, borderRadius: 16, padding: '12px 16px', opacity: a, transform: `translateY(${(1 - a) * 24}px)`}}>
                  <Cabeca cor={m.cor} s={56} />
                  <div style={{minWidth: 0}}>
                    <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 21, color: '#ffd84d'}}>
                      POR QUE {m.cor.toUpperCase()} VOTOU {FEM.has(m.alvo) ? 'NA' : 'NO'} {m.alvo.toUpperCase()}
                    </div>
                    <div style={{fontFamily: FONTE, fontWeight: 700, fontSize: 24, lineHeight: 1.2, color: '#fff'}}>"{m.texto}"</div>
                  </div>
                </div>
              );
            })}
          </div>
        ) : null}
      </AbsoluteFill>

      {carimbo >= 0 && !ocupado ? (
        <div style={{position: 'absolute', left: memeLado === 'left' ? 464 : 0, right: memeLado === 'right' ? 464 : 0, top: gridBottom + 114, display: 'flex', justifyContent: 'center', pointerEvents: 'none'}}>
          <div style={{position: 'relative', display: 'inline-flex', alignItems: 'center', justifyContent: 'center'}}>
            <div style={{position: 'absolute', inset: -14, borderRadius: 30, border: `6px solid ${r.expulso ? '#ff5555' : '#93c5fd'}`, transform: `scale(${interpolate(carimbo, [0, 14], [0.95, 1.38], cl)})`, opacity: interpolate(carimbo, [0, 14], [0.85, 0], cl)}} />
            <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: memeLado ? 78 : 94, color: '#fff', background: r.expulso ? 'linear-gradient(180deg, #ef2323, #b51010)' : 'linear-gradient(180deg, #4b5e84, #2f3c59)', border: '9px solid #fff', borderRadius: 22, padding: '4px 48px', transform: `rotate(-2.5deg) scale(${interpolate(carimbo, [0, 7], [2.2, 1], cl)})`, opacity: interpolate(f, [0, 3], [0, 1], cl), boxShadow: r.expulso ? '0 14px 0 #0009, 0 0 40px #ff222288' : '0 14px 0 #0009', ...CONTORNO(6)}}>
              {resultado}
            </div>
          </div>
        </div>
      ) : null}
    </AbsoluteFill>
  );
};

// ---------- ejecao ----------
export const Ejecao: React.FC<{log: Log; idx: number; f: number; dur: number}> = ({log, idx, f, dur}) => {
  const r = log.reunioes[Math.max(0, Math.min(log.reunioes.length - 1, idx))];
  const cor = r.expulso;
  const hCor = corHumano(log);
  const j = log.jogadores.find((x) => x.cor === cor);
  const ehHumano = Boolean(j?.ehHumano || (cor && cor === hCor));
  const revela = log.cfg.revelarExpulso !== false;
  const linha = !cor
    ? 'Ninguém foi expulso.'
    : !revela
      ? `${cor} foi ${FEM.has(cor) ? 'ejetada' : 'ejetado'}.`
      : `${cor} ${r.eraImpostor ? 'era' : 'não era'} ${FEM.has(cor) ? 'Impostora' : 'Impostor'}.`;
  const n = Math.floor(interpolate(f, [16, 16 + linha.length * 1.3], [0, linha.length], cl));
  const fimTxt = 16 + linha.length * 1.3;
  const xPos = interpolate(f, [0, Math.max(60, dur)], [-260, 2040]);
  const yPos = 290 + Math.sin(f / 20) * 32;
  const corHex = cor ? corDe(cor) : '#7c3aed';

  return (
    <AbsoluteFill>
      <Estrelas f={f} vel={6.5} />
      <AbsoluteFill style={{background: `radial-gradient(ellipse at ${50 + Math.sin(f / 45) * 12}% 38%, ${corHex}2a, transparent 58%)`, pointerEvents: 'none'}} />
      {cor ? (
        <>
          {[1, 2, 3, 4].map((k) => (
            <div key={k} style={{position: 'absolute', left: xPos - k * 54 + 40, top: yPos + 100 + Math.sin((f - k * 4) / 14) * 14, width: 32 - k * 5, height: 10 - k * 1.5, borderRadius: 99, background: corHex, opacity: 0.42 - k * 0.08, filter: 'blur(3px)'}} />
          ))}
          <div style={{position: 'absolute', left: xPos, top: yPos, transform: `rotate(${f * 5.4}deg)`, filter: `drop-shadow(0 0 28px ${corHex}88)`}}>
            <Crewmate4 cor={cor} size={230} t={f} />
          </div>
        </>
      ) : null}
      <div style={{position: 'absolute', left: 0, right: 0, top: 604, textAlign: 'center'}}>
        <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 84, color: '#fff', ...CONTORNO(10)}}>{linha.slice(0, n)}</div>
        {cor && j ? (
          <div style={{marginTop: 18, opacity: interpolate(f, [fimTxt + 4, fimTxt + 12], [0, 1], cl), transform: `scale(${interpolate(f, [fimTxt + 4, fimTxt + 12], [1.5, 1], cl)})`, display: 'flex', justifyContent: 'center', alignItems: 'center', gap: 18, flexWrap: 'wrap'}}>
            {revela ? (
              <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 52, color: '#fff', background: corTime(r.eraImpostor ? 'impostor' : j.time === 'impostor' ? 'tripulante' : j.time), border: '6px solid #fff', borderRadius: 16, padding: '2px 28px', boxShadow: '0 10px 0 #0007'}}>
                {papelNome(String(r.papelExpulso ?? j.papel)).toUpperCase()}
              </span>
            ) : (
              <span style={{display: 'inline-flex', alignItems: 'center', gap: 14, fontFamily: FONTE, fontWeight: 900, fontSize: 44, color: '#fde68a', background: 'linear-gradient(180deg, #1e293b, #0f172a)', border: '5px dashed #fbbf24', borderRadius: 16, padding: '4px 28px', boxShadow: '0 0 30px rgba(251,191,36,0.28)'}}>
                <svg width={36} height={36} viewBox="0 0 24 24" fill="none">
                  <rect x={5} y={11} width={14} height={10} rx={2.5} fill="#fbbf24" stroke="#000" strokeWidth={1.8} />
                  <path d="M8 11V7a4 4 0 0 1 8 0v4" stroke="#fbbf24" strokeWidth={2.5} strokeLinecap="round" />
                </svg>
                FUNÇÃO NÃO REVELADA
              </span>
            )}
            {ehHumano ? (
              <CrachaVoce vivo={false} ejetado fs={26} />
            ) : (
              <span style={{fontFamily: FONTE, fontWeight: 800, fontSize: 38, color: '#e0f2fe', ...CONTORNO(5)}}>{j.modelo}</span>
            )}
          </div>
        ) : null}
      </div>
    </AbsoluteFill>
  );
};

// ---------- cartoes de funcoes ----------
export type PapelCartao = {nome: string; time: string; frase: string; ideia?: string};
export const Papeis: React.FC<{lista: PapelCartao[]; titulo?: string; f: number; dur: number}> = ({lista, titulo = 'FUNÇÕES DESTA PARTIDA', f, dur}) => {
  const {fps} = useVideoConfig();
  const passo = Math.max(14, Math.min(50, (dur - 50) / Math.max(1, lista.length)));
  const cols = lista.length === 4 ? 2 : Math.min(3, lista.length);
  return (
    <AbsoluteFill>
      <Estrelas f={f} vel={2} />
      <div style={{position: 'absolute', left: 40, right: 40, top: 40, textAlign: 'center', fontFamily: FONTE, fontWeight: 900, fontSize: titulo.length > 30 ? 52 : 62, color: '#ffd84d', ...CONTORNO(8), letterSpacing: titulo.length > 30 ? 1 : 3}}>
        {titulo}
      </div>
      <div style={{position: 'absolute', left: 70, right: 70, top: 170, bottom: 50, display: 'grid', gridTemplateColumns: `repeat(${cols}, 1fr)`, gap: 26, alignContent: 'center', transform: `scale(${1 + 0.03 * (f / Math.max(1, dur))})`}}>
        {lista.map((p, i) => {
          const e = spring({frame: f - 8 - i * passo, fps, config: {damping: 12, stiffness: 150}});
          return (
            <div key={p.nome} style={{...PAINEL, border: `6px solid ${corTime(p.time)}`, padding: '16px 24px 18px', opacity: Math.min(1, e * 1.4), transform: `scale(${0.5 + 0.5 * e}) rotate(${(1 - e) * (i % 2 ? 6 : -6)}deg)`}}>
              <div style={{display: 'flex', alignItems: 'center', gap: 14}}>
                <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 50, color: '#fff', ...CONTORNO(6)}}>{p.nome}</span>
                <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 18, color: '#fff', background: corTime(p.time), border: '3px solid #000', borderRadius: 8, padding: '1px 10px', letterSpacing: 1}}>
                  {p.time.toUpperCase()}
                </span>
              </div>
              <div style={{fontFamily: FONTE, fontWeight: 700, fontSize: 30, color: '#e6eeff', lineHeight: 1.2, marginTop: 4}}>{p.frase}</div>
              {p.ideia ? (
                <div style={{marginTop: 10, display: 'inline-block', fontFamily: FONTE, fontWeight: 900, fontSize: 22, color: '#111', background: '#ffd84d', border: '3px solid #000', borderRadius: 10, padding: '1px 12px', transform: 'rotate(-2deg)'}}>
                  ideia de {p.ideia}
                </div>
              ) : null}
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

// ---------- elenco: 1 Humano (Roxo / VOCE) + 9 IAs (grid 5x2 grande e legivel) ----------
export const Elenco: React.FC<{
  log: Log;
  f: number;
  dur: number;
  titulo?: string;
  destaques?: string[];
  nota?: Record<string, string>;
}> = ({log, f, dur, titulo = '1 HUMANO VS 9 IAs · THE SKELD', destaques = [], nota = {}}) => {
  const {fps} = useVideoConfig();
  const hCor = corHumano(log);
  const cols = log.jogadores.length <= 10 ? 5 : 6;
  return (
    <AbsoluteFill>
      <Estrelas f={f} vel={2} />
      <div style={{position: 'absolute', left: 0, right: 0, top: 34, textAlign: 'center', fontFamily: FONTE, fontWeight: 900, fontSize: 62, color: '#ffd84d', ...CONTORNO(8), letterSpacing: 2}}>
        {titulo}
      </div>
      <div style={{position: 'absolute', left: 54, right: 54, top: 174, display: 'grid', gridTemplateColumns: `repeat(${cols}, 1fr)`, gap: '34px 18px', transform: `scale(${1 + 0.03 * (f / Math.max(1, dur))})`}}>
        {log.jogadores.map((j, i) => {
          const e = spring({frame: f - 4 - i * 2.6, fps, config: {damping: 11, stiffness: 180}});
          const ehHumano = Boolean(j.ehHumano || j.cor === hCor);
          const d = destaques.includes(j.cor);
          const bg = ehHumano ? 'rgba(139,92,246,0.22)' : d ? '#ffd84d26' : 'rgba(15,23,42,0.52)';
          const bd = ehHumano ? '5px solid #a855f7' : d ? '5px solid #ffd84d' : '3px solid rgba(255,255,255,0.16)';
          const shadow = ehHumano
            ? `0 0 ${26 + 10 * Math.sin(f / 8)}px rgba(168,85,247,0.65)`
            : d
              ? `0 0 ${24 + 10 * Math.sin(f / 9)}px #ffd84d88`
              : undefined;
          return (
            <div key={j.cor} style={{position: 'relative', display: 'flex', flexDirection: 'column', alignItems: 'center', padding: '18px 8px 14px', borderRadius: 22, background: bg, border: bd, boxShadow: shadow, transform: `scale(${e}) translateY(${Math.sin((f + i * 13) / 14) * 4}px)`}}>
              {ehHumano ? (
                <div style={{position: 'absolute', top: -20}}>
                  <CrachaVoce vivo fs={17} />
                </div>
              ) : d ? (
                <div style={{position: 'absolute', top: -20, fontFamily: FONTE, fontWeight: 900, fontSize: 17, color: '#111', background: '#ffd84d', border: '3px solid #000', borderRadius: 8, padding: '0 10px', letterSpacing: 1}}>
                  FIQUE DE OLHO
                </div>
              ) : null}
              <Crewmate4 cor={j.cor} size={cols === 5 ? 162 : 148} t={f + i * 9} />
              <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: cols === 5 ? 42 : 36, color: ehHumano ? '#f3e8ff' : '#fff', ...CONTORNO(5), marginTop: -2}}>
                {j.cor}
              </div>
              <div style={{fontFamily: FONTE, fontWeight: 800, fontSize: cols === 5 ? 23 : 19, color: ehHumano ? '#fff' : '#0b1020', background: ehHumano ? '#6d28d9' : '#edf2fa', border: '3px solid #000', borderRadius: 10, padding: '2px 12px', whiteSpace: 'nowrap', maxWidth: '96%', overflow: 'hidden', textOverflow: 'ellipsis'}}>
                {ehHumano ? 'Felipe · Humano' : j.modelo}
              </div>
              {nota[j.cor] ? (
                <div style={{marginTop: 7, fontFamily: FONTE, fontWeight: 900, fontSize: 18, color: '#fff', background: '#1f9d3a', border: '3px solid #000', borderRadius: 8, padding: '0 10px', whiteSpace: 'nowrap', transform: 'rotate(-2.5deg)'}}>
                  {nota[j.cor].toUpperCase()}
                </div>
              ) : null}
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

// ---------- placar ----------
export type LinhaPlacar = {rotulo: string; valor: string; cor?: string; quem?: string; em?: number};
export const Placar: React.FC<{titulo: string; linhas: LinhaPlacar[]; f: number; dur: number; memeAt?: number}> = ({titulo, linhas, f, dur, memeAt}) => {
  // Encolhe a tabela para baixo e para a esquerda quando entra o meme, para nada cobrir os premios
  const enc = memeAt === undefined ? 1 : interpolate(f, [memeAt - 14, memeAt], [1, 0.74], cl);
  const {fps} = useVideoConfig();
  const passo = Math.max(16, Math.min(70, (dur - 40) / Math.max(1, linhas.length)));
  return (
    <AbsoluteFill>
      <Estrelas f={f} vel={2} />
      <div style={{position: 'absolute', left: 0, right: 0, top: 36, textAlign: 'center', fontFamily: FONTE, fontWeight: 900, fontSize: 66, color: '#ffd84d', ...CONTORNO(8), letterSpacing: 2}}>
        {titulo}
      </div>
      <div style={{position: 'absolute', left: 110, right: 110, top: 160, bottom: 36, display: 'flex', flexDirection: 'column', justifyContent: 'center', gap: 14, transformOrigin: memeAt !== undefined ? '0% 100%' : '50% 50%', transform: `scale(${(1 + 0.03 * (f / Math.max(1, dur))) * enc})`}}>
        {linhas.map((l, i) => {
          // com `em`, o premio entra quando o narrador fala dele e fica em destaque ate o proximo
          const ini = l.em ?? 10 + i * passo;
          const prox = linhas[i + 1]?.em;
          const e = spring({frame: f - ini, fps, config: {damping: 13, stiffness: 160}});
          const dest = l.em === undefined ? 0 : interpolate(f, [ini, ini + 10, (prox ?? ini + 60) - 4, (prox ?? ini + 60) + 8], [0, 1, 1, 0], cl);
          return (
            <div key={l.rotulo} style={{...PAINEL, ...(dest > 0 ? {border: `6px solid ${l.cor ?? '#ffd84d'}`, boxShadow: `0 0 ${(30 + 14 * Math.sin(f / 7)) * dest}px ${l.cor ?? '#ffd84d'}`} : {}), display: 'flex', alignItems: 'center', gap: 22, padding: '10px 26px', opacity: Math.min(1, e * 1.5), transform: `translateX(${(1 - e) * (i % 2 ? 700 : -700)}px) scale(${1 + 0.035 * dest})`}}>
              {l.quem ? <Crewmate4 cor={l.quem} size={78} t={f} /> : null}
              <span style={{width: 440, flex: 'none', fontFamily: FONTE, fontWeight: 900, fontSize: 34, lineHeight: 1.1, color: '#fff'}}>{l.rotulo}</span>
              <span style={{flex: 1, textAlign: 'right', fontFamily: FONTE, fontWeight: 900, fontSize: l.valor.length > 40 ? 34 : 42, lineHeight: 1.15, color: l.cor ?? '#ffd84d', ...CONTORNO(5)}}>
                {l.valor}
              </span>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

// ---------- encerramento cinematografico: HUMANO (ROXO) vs 9 IAS ----------
export type EncerramentoCard = {cor: string; nome: string; sub: string; papel?: string; time?: string; frase: string};

export const Encerramento: React.FC<{
  titulo: string;
  sub?: string;
  f: number;
  dur: number;
  comMeme?: boolean;
  esquerda?: EncerramentoCard;
  direita?: EncerramentoCard;
  rodape?: string;
}> = ({
  titulo,
  sub,
  f,
  comMeme,
  esquerda = {cor: 'Roxo', nome: 'ROXO', sub: 'Felipe · Humano', papel: 'Humano', time: 'neutro', frase: 'Entrou na nave achando que ia enganar as máquinas'},
  direita = {cor: 'Vermelho', nome: 'AS 9 IAs', sub: 'Modelos em jogo', frase: 'Desconfiaram, votaram e viraram o jogo em 5 partidas'},
  rodape = 'QUER VER O HUMANO DE VOLTA NA NAVE? COMENTA AÍ!',
}) => {
  const {fps} = useVideoConfig();
  const eT = spring({frame: f, fps, config: {damping: 13, stiffness: 150}});
  const eL = spring({frame: f - 8, fps, config: {damping: 12, stiffness: 140}});
  const eR = spring({frame: f - 14, fps, config: {damping: 12, stiffness: 140}});
  const eVs = spring({frame: f - 20, fps, config: {damping: 10, stiffness: 180}});
  const pulse = 0.25 + 0.1 * Math.sin(f / 9);
  const floatL = Math.sin(f / 14) * 10;
  const floatR = Math.cos(f / 14) * 10;
  return (
    <AbsoluteFill>
      <Estrelas f={f} vel={2.6} />
      <AbsoluteFill style={{background: `radial-gradient(circle at 24% 54%, rgba(168,85,247,${pulse}), transparent 48%), radial-gradient(circle at 68% 54%, rgba(239,68,68,${pulse}), transparent 48%)`, pointerEvents: 'none'}} />
      <div style={{position: 'absolute', left: 0, right: 0, top: 0, height: 48, background: '#02040a', borderBottom: '2px solid rgba(255,216,77,0.35)'}} />
      <div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: 48, background: '#02040a', borderTop: '2px solid rgba(255,216,77,0.35)'}} />

      <div style={{position: 'absolute', left: 60, right: 60, top: 74, textAlign: 'center', transform: `scale(${0.8 + 0.2 * eT})`, opacity: eT}}>
        <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 74, color: '#ffd84d', letterSpacing: 2, lineHeight: 1.05, textShadow: '0 0 36px rgba(255,216,77,0.35)', ...CONTORNO(9)}}>
          {titulo.toUpperCase()}
        </div>
        {sub ? <div style={{fontFamily: FONTE, fontWeight: 800, fontSize: 30, color: '#e2e8f0', marginTop: 8, ...CONTORNO(5)}}>{sub}</div> : null}
      </div>

      <div style={{position: 'absolute', left: 70, right: comMeme ? 510 : 70, top: 248, bottom: 138, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 36}}>
        <div style={{flex: 1, maxWidth: 560, ...PAINEL, border: '6px solid #a855f7', background: 'linear-gradient(180deg, rgba(44,20,78,0.92), rgba(14,10,34,0.96))', padding: '26px 28px', display: 'flex', flexDirection: 'column', alignItems: 'center', textAlign: 'center', boxShadow: '0 20px 50px rgba(0,0,0,0.7), 0 0 42px rgba(168,85,247,0.3)', transform: `translateX(${(1 - eL) * -140}px) translateY(${floatL}px)`, opacity: eL}}>
          <Crewmate4 cor={esquerda.cor} size={175} t={f} />
          <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 52, color: '#e9d5ff', marginTop: 4, ...CONTORNO(6)}}>{esquerda.nome}</div>
          <div style={{display: 'flex', alignItems: 'center', gap: 10, marginTop: 4}}>
            <CrachaVoce vivo fs={17} />
            {esquerda.papel && esquerda.time && esquerda.papel !== 'Humano' ? <Chip papel={esquerda.papel} time={esquerda.time} fs={17} /> : null}
          </div>
          <div style={{fontFamily: FONTE, fontWeight: 800, fontSize: 24, color: '#fff', marginTop: 14, lineHeight: 1.25}}>{esquerda.frase}</div>
        </div>

        <div style={{flex: 'none', width: 106, height: 106, borderRadius: 999, background: 'linear-gradient(180deg, #ffd84d, #f59e0b)', border: '6px solid #fff', display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: FONTE, fontWeight: 900, fontSize: 44, color: '#0b1020', boxShadow: '0 12px 30px rgba(0,0,0,0.7), 0 0 36px rgba(255,216,77,0.55)', transform: `scale(${eVs}) rotate(-6deg)`}}>
          VS
        </div>

        <div style={{flex: 1, maxWidth: 560, ...PAINEL, border: '6px solid #ef4444', background: 'linear-gradient(180deg, rgba(72,22,22,0.92), rgba(24,10,14,0.96))', padding: '26px 28px', display: 'flex', flexDirection: 'column', alignItems: 'center', textAlign: 'center', boxShadow: '0 20px 50px rgba(0,0,0,0.7), 0 0 42px rgba(239,68,68,0.3)', transform: `translateX(${(1 - eR) * 140}px) translateY(${floatR}px)`, opacity: eR}}>
          <Crewmate4 cor={direita.cor} size={175} t={f + 12} virado />
          <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 52, color: '#fecaca', marginTop: 4, ...CONTORNO(6)}}>{direita.nome}</div>
          <div style={{display: 'flex', alignItems: 'center', gap: 10, marginTop: 4}}>
            <span style={{fontFamily: FONTE, fontWeight: 800, fontSize: 22, color: '#e2e8f0'}}>{direita.sub}</span>
            {direita.papel && direita.time ? <Chip papel={direita.papel} time={direita.time} fs={17} /> : null}
          </div>
          <div style={{fontFamily: FONTE, fontWeight: 800, fontSize: 24, color: '#fff', marginTop: 14, lineHeight: 1.25}}>{direita.frase}</div>
        </div>
      </div>

      <div style={{position: 'absolute', left: 60, right: 60, bottom: 68, textAlign: 'center', opacity: interpolate(f, [28, 44], [0, 1], cl)}}>
        <span style={{display: 'inline-block', fontFamily: FONTE, fontWeight: 900, fontSize: 26, color: '#fef08a', background: 'rgba(15,23,42,0.88)', border: '3px solid rgba(255,216,77,0.65)', borderRadius: 14, padding: '6px 28px', letterSpacing: 1}}>
          {rodape}
        </span>
      </div>
    </AbsoluteFill>
  );
};
