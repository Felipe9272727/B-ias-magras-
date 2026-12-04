// Cenario 4: Palco de Eliminacao, Paredao Duplo, Semifinal, Discursos Top 2 e Coroacao.
// Safe Zones (direcao_visual_r2.md):
// - Totens / Coroacao centrados: x: 420..1500, y: 140..735
// - Safe Zones laterais LIVRES: Z3-E (x: 56..395, y: 145..560) e Z3-D (x: 1525..1864, y: 145..560)
// - Z4 Balao baixo (LIVRE): y: 745..1015
// ZERO emojis.
import React from 'react';
import {AbsoluteFill, interpolate, spring, useVideoConfig} from 'remotion';
import {AvatarParedao, IconeCheck, IconeCoroa, IconeMicrofone, IconeTrofeu, IconeX} from './AvataresParedao';
import {cl, CONTORNO, ElencoIA, FONTE, FONTE_MONO, getIA, PAINEL, type VisualPalco} from './tipos';

const rnd = (i: number) => {
  const x = Math.sin(i * 91.7 + 143.1) * 43758.5453;
  return x - Math.floor(x);
};

export const PalcoParedao: React.FC<{
  visual: VisualPalco;
  f: number;
  dur: number;
  falandoIa?: string | null;
  elencoMap: Record<string, ElencoIA>;
}> = ({visual, f, dur, falandoIa, elencoMap}) => {
  const {fps} = useVideoConfig();
  const sub = visual.subtipo || 'eliminacao';
  const eliminadas = Array.isArray(visual.eliminada)
    ? visual.eliminada
    : visual.eliminada
      ? [visual.eliminada]
      : [];
  const placar = visual.placar ?? {};
  const pulso = 0.55 + 0.45 * Math.sin(f / 6);

  // Momento dramatico de revelar eliminacao no palco (~55% da cena)
  const mostraElim = f >= Math.min(dur * 0.52, 130);

  // ---------- MODO COROACAO (d6_campea) ----------
  if (sub === 'coroacao') {
    const campea = getIA(visual.campea || 'luna', elencoMap);
    const vice = getIA(visual.vice || 'deepseek', elencoMap);
    const pCampea = placar[campea.id] ?? 5;
    const pVice = placar[vice.id] ?? 2;
    const ent = spring({frame: f, fps, config: {damping: 11, stiffness: 130}});
    const confettiCores = ['#fbbf24', '#84cc16', '#38bdf8', '#f472b6', '#ffffff'];

    return (
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 42%, #2c240a 0%, #101226 55%, #050712 100%)'}}>
        {/* Raios dourados girando atras do podio */}
        <svg
          width={1920}
          height={1080}
          viewBox="0 0 1920 1080"
          style={{position: 'absolute', inset: 0, opacity: 0.25, pointerEvents: 'none'}}
        >
          <g transform={`translate(960, 440) rotate(${f * 0.4})`}>
            {Array.from({length: 14}).map((_, i) => (
              <polygon
                key={i}
                points="0,0 -55,-760 55,-760"
                fill={i % 2 === 0 ? '#fbbf24' : campea.cor}
                opacity={0.26}
                transform={`rotate(${(i * 360) / 14})`}
              />
            ))}
          </g>
        </svg>

        {/* Confetes geometricos puros (ZERO emojis) */}
        <AbsoluteFill style={{pointerEvents: 'none', overflow: 'hidden'}}>
          {Array.from({length: 42}).map((_, i) => {
            const x = 340 + rnd(i + 1) * 1240;
            const y = ((rnd(i + 50) * 1200 + f * (2.6 + rnd(i + 9) * 3.2)) % 1180) - 60;
            const rot = (f * (3 + (i % 5)) + i * 33) % 360;
            return (
              <div
                key={i}
                style={{
                  position: 'absolute',
                  left: x,
                  top: y,
                  width: 12 + (i % 6),
                  height: 7 + (i % 5),
                  borderRadius: 2,
                  background: confettiCores[i % confettiCores.length],
                  transform: `rotate(${rot}deg)`,
                  opacity: 0.85,
                }}
              />
            );
          })}
        </AbsoluteFill>

        {/* Palco Central de Coroacao — x: 420..1500, y: 140..735 */}
        <div
          style={{
            position: 'absolute',
            left: 420,
            top: 140,
            width: 1080,
            height: 595,
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'space-between',
          }}
        >
          <div style={{display: 'inline-flex', alignItems: 'center', gap: 14, background: 'rgba(15,23,42,0.9)', border: '4px solid #fbbf24', borderRadius: 16, padding: '8px 28px', boxShadow: '0 0 36px rgba(251,191,36,0.45)'}}>
            <IconeTrofeu size={34} cor="#fbbf24" />
            <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 34, color: '#fef08a', letterSpacing: 2, ...CONTORNO(4)}}>
              GRANDE CAMPEA · TEMPORADA 1
            </span>
            <IconeTrofeu size={34} cor="#fbbf24" />
          </div>

          {/* Campea ao centro + Vice prata ao lado */}
          <div style={{display: 'flex', alignItems: 'flex-end', justifyContent: 'center', gap: 46, width: '100%'}}>
            {/* Podio Campea */}
            <div
              style={{
                width: 470,
                ...PAINEL,
                border: `5px solid #fbbf24`,
                background: 'linear-gradient(180deg, rgba(64,52,14,0.88), rgba(12,16,32,0.96))',
                padding: '20px 24px',
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                transform: `scale(${0.75 + 0.25 * ent})`,
                boxShadow: `0 22px 54px rgba(0,0,0,0.7), 0 0 ${34 + pulso * 18}px rgba(251,191,36,0.55)`,
              }}
            >
              <div style={{display: 'inline-flex', alignItems: 'center', gap: 8, background: '#fbbf24', color: '#0b1020', borderRadius: 10, padding: '3px 16px', fontFamily: FONTE, fontWeight: 900, fontSize: 18, letterSpacing: 1.5, marginBottom: 8}}>
                <IconeCoroa size={20} cor="#0b1020" />
                <span>1O LUGAR · {pCampea} VOTOS</span>
              </div>
              <AvatarParedao id={campea.id} size={220} f={f} lider humor="vitorioso" elencoMap={elencoMap} />
              <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 46, color: '#fef08a', lineHeight: 1.05, ...CONTORNO(5)}}>
                {campea.apelido.toUpperCase()}
              </div>
              <div style={{fontFamily: FONTE, fontWeight: 800, fontSize: 20, color: '#e2e8f0'}}>{campea.modelo}</div>
            </div>

            {/* Podio Vice */}
            <div
              style={{
                width: 340,
                ...PAINEL,
                border: '3.5px solid #94a3b8',
                background: 'linear-gradient(180deg, rgba(30,41,59,0.88), rgba(10,14,28,0.95))',
                padding: '16px 20px',
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                opacity: interpolate(f, [8, 22], [0, 0.94], cl),
              }}
            >
              <div style={{fontFamily: FONTE_MONO, fontWeight: 700, fontSize: 16, color: '#cbd5e1', background: 'rgba(148,163,184,0.2)', borderRadius: 8, padding: '3px 12px', marginBottom: 6}}>
                2O LUGAR · {pVice} VOTOS
              </div>
              <AvatarParedao id={vice.id} size={156} f={f} humor="desconfiado" elencoMap={elencoMap} />
              <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 32, color: '#fff', lineHeight: 1.08, ...CONTORNO(3)}}>
                {vice.apelido}
              </div>
              <div style={{fontFamily: FONTE, fontWeight: 700, fontSize: 16, color: '#94a3b8'}}>{vice.modelo}</div>
            </div>
          </div>
        </div>
      </AbsoluteFill>
    );
  }

  // ---------- MODO SEMIFINAL (d5_palco) ----------
  if (sub === 'semifinal') {
    const top2 = Array.isArray(visual.top2) ? visual.top2 : ['luna', 'deepseek'];
    const fora = eliminadas.length ? eliminadas : ['inkling', 'hydrogen'];

    return (
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 35%, #1e1438 0%, #090b1a 75%)'}}>
        <div
          style={{
            position: 'absolute',
            left: 420,
            top: 140,
            width: 1080,
            height: 595,
            display: 'flex',
            flexDirection: 'column',
            justifyContent: 'space-between',
            gap: 16,
          }}
        >
          <div style={{textAlign: 'center'}}>
            <span style={{display: 'inline-flex', alignItems: 'center', gap: 10, ...PAINEL, border: '3.5px solid #38bdf8', padding: '7px 26px', fontFamily: FONTE, fontWeight: 900, fontSize: 28, color: '#e0f2fe', letterSpacing: 1.8}}>
              PALCO DA SEMIFINAL · VOTO PARA SALVAR
            </span>
          </div>

          {/* Linha de cima: TOP 2 NA FINAL */}
          <div style={{display: 'flex', gap: 24, justifyContent: 'center'}}>
            {top2.map((id, i) => {
              const ia = getIA(id, elencoMap);
              const fala = falandoIa === id;
              const ent = spring({frame: f - i * 6, fps, config: {damping: 13}});
              return (
                <div
                  key={id}
                  style={{
                    flex: 1,
                    ...PAINEL,
                    border: `4px solid ${fala ? '#fff' : '#4ade80'}`,
                    background: 'linear-gradient(180deg, rgba(16,44,32,0.85), rgba(10,16,30,0.96))',
                    padding: '14px 18px',
                    display: 'flex',
                    alignItems: 'center',
                    gap: 16,
                    transform: `scale(${(0.88 + 0.12 * ent) * (fala ? 1.04 : 1)})`,
                  }}
                >
                  <AvatarParedao id={id} size={132} f={f} falando={fala} humor="vitorioso" elencoMap={elencoMap} />
                  <div>
                    <div style={{display: 'inline-flex', alignItems: 'center', gap: 6, fontFamily: FONTE, fontWeight: 900, fontSize: 15, color: '#4ade80', letterSpacing: 1.2}}>
                      <IconeCheck size={18} cor="#4ade80" />
                      <span>NA GRANDE FINAL</span>
                    </div>
                    <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 36, color: '#fff', lineHeight: 1.05, ...CONTORNO(3)}}>
                      {ia.apelido}
                    </div>
                    <div style={{fontFamily: FONTE, fontWeight: 700, fontSize: 16, color: '#cbd5e1'}}>{ia.modelo}</div>
                  </div>
                </div>
              );
            })}
          </div>

          {/* Linha de baixo: Eliminadas na Semifinal */}
          <div style={{display: 'flex', gap: 24, justifyContent: 'center'}}>
            {fora.map((id, i) => {
              const ia = getIA(id, elencoMap);
              const fala = falandoIa === id;
              const ent = spring({frame: f - 10 - i * 6, fps, config: {damping: 13}});
              return (
                <div
                  key={id}
                  style={{
                    flex: 1,
                    ...PAINEL,
                    border: `3.5px solid ${mostraElim ? '#ef4444' : ia.cor}`,
                    background: mostraElim ? 'linear-gradient(180deg, rgba(72,16,22,0.82), rgba(14,10,18,0.95))' : 'rgba(15,23,42,0.86)',
                    padding: '14px 18px',
                    display: 'flex',
                    alignItems: 'center',
                    gap: 16,
                    opacity: ent,
                    transform: `scale(${fala ? 1.04 : 1})`,
                  }}
                >
                  <AvatarParedao id={id} size={122} f={f} falando={fala} eliminado={mostraElim} humor={mostraElim ? 'eliminado' : 'traido'} elencoMap={elencoMap} />
                  <div>
                    <div style={{display: 'inline-flex', alignItems: 'center', gap: 6, fontFamily: FONTE, fontWeight: 900, fontSize: 14, color: mostraElim ? '#fca5a5' : '#94a3b8', letterSpacing: 1.2}}>
                      {mostraElim ? <IconeX size={18} cor="#ef4444" /> : null}
                      <span>{mostraElim ? 'ELIMINADO NA SEMI' : 'EM RISCO'}</span>
                    </div>
                    <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 32, color: '#fff', lineHeight: 1.05, ...CONTORNO(3)}}>
                      {ia.apelido}
                    </div>
                    <div style={{fontFamily: FONTE, fontWeight: 700, fontSize: 15, color: '#cbd5e1'}}>{ia.modelo}</div>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </AbsoluteFill>
    );
  }

  // ---------- MODOS ELIMINACAO / PAREDAO DUPLO / DISCURSO TOP 2 ----------
  const emparedadas = Array.isArray(visual.emparedadas) && visual.emparedadas.length
    ? visual.emparedadas
    : Object.keys(placar);
  const ehDiscurso = visual.modo === 'discurso_top2' || sub === 'paredao';
  const ehDupla = sub === 'dupla';
  const tituloPalco = ehDiscurso
    ? 'DISCURSOS FINAIS · TOP 2'
    : ehDupla
      ? 'PAREDAO DUPLO · 2 ELIMINACOES'
      : 'PALCO DO PAREDAO · ELIMINACAO';

  return (
    <AbsoluteFill style={{background: ehDiscurso ? 'radial-gradient(ellipse at 50% 35%, #172554 0%, #060918 75%)' : 'radial-gradient(ellipse at 50% 35%, #3b0d1e 0%, #0a0814 75%)'}}>
      {/* Holofotes dramaticos do palco */}
      <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0, pointerEvents: 'none', opacity: 0.34}}>
        <polygon points="560,0 760,0 920,760 440,760" fill={ehDiscurso ? '#38bdf8' : '#ef4444'} opacity={0.28} />
        <polygon points="1160,0 1360,0 1480,760 1000,760" fill={ehDiscurso ? '#fbbf24' : '#f97316'} opacity={0.24} />
      </svg>

      {/* Totens Centrados — rigorosamente em x: 420..1500, y: 140..735 */}
      <div
        style={{
          position: 'absolute',
          left: 420,
          top: 140,
          width: 1080,
          height: 595,
          display: 'flex',
          flexDirection: 'column',
          justifyContent: 'space-between',
          alignItems: 'center',
        }}
      >
        <div style={{display: 'inline-flex', alignItems: 'center', gap: 12, ...PAINEL, border: `3.5px solid ${ehDiscurso ? '#fbbf24' : '#ef4444'}`, padding: '7px 26px'}}>
          {ehDiscurso ? <IconeMicrofone size={24} cor="#fbbf24" /> : <IconeX size={24} cor="#ef4444" />}
          <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 28, color: '#fff', letterSpacing: 1.8, ...CONTORNO(3)}}>
            {tituloPalco}
          </span>
        </div>

        {/* Grade de Totens */}
        <div style={{display: 'flex', gap: emparedadas.length >= 3 ? 22 : 42, width: '100%', justifyContent: 'center', alignItems: 'stretch', flex: 1, marginTop: 18}}>
          {emparedadas.map((id, i) => {
            const ia = getIA(id, elencoMap);
            const cai = !ehDiscurso && mostraElim && eliminadas.includes(id);
            const salva = !ehDiscurso && mostraElim && !eliminadas.includes(id);
            const fala = falandoIa === id;
            const votos = placar[id];
            const ent = spring({frame: f - i * 6, fps, config: {damping: 13, stiffness: 150}});

            return (
              <div
                key={id}
                style={{
                  flex: 1,
                  maxWidth: emparedadas.length === 2 ? 440 : 340,
                  ...PAINEL,
                  border: `4.5px solid ${cai ? '#ef4444' : salva ? '#4ade80' : fala ? '#fde047' : ia.cor}`,
                  background: cai
                    ? 'linear-gradient(180deg, rgba(105,18,24,0.88), rgba(14,8,14,0.97))'
                    : salva
                      ? 'linear-gradient(180deg, rgba(16,52,32,0.85), rgba(10,16,30,0.96))'
                      : 'linear-gradient(180deg, rgba(22,30,56,0.92), rgba(9,13,26,0.96))',
                  padding: '18px 18px 20px',
                  display: 'flex',
                  flexDirection: 'column',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                  transform: `scale(${(0.84 + 0.16 * ent) * (fala ? 1.04 : 1)})`,
                  boxShadow: cai
                    ? `0 0 ${24 + pulso * 14}px rgba(239,68,68,0.55)`
                    : fala
                      ? `0 0 32px ${ia.cor}88`
                      : '0 16px 36px rgba(0,0,0,0.6)',
                }}
              >
                {/* Badge topo do totem */}
                <div style={{width: '100%', display: 'flex', justifyContent: 'space-between', alignItems: 'center'}}>
                  <span style={{fontFamily: FONTE_MONO, fontWeight: 700, fontSize: 13, color: '#94a3b8', letterSpacing: 1}}>
                    {ehDiscurso ? `FINALISTA #${i + 1}` : `TOTEM #${i + 1}`}
                  </span>
                  {typeof votos === 'number' ? (
                    <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 22, color: cai ? '#fecaca' : '#fde047', background: 'rgba(2,6,23,0.8)', border: `2px solid ${cai ? '#ef4444' : '#fbbf24'}`, borderRadius: 10, padding: '2px 12px'}}>
                      {votos} {votos === 1 ? 'VOTO' : 'VOTOS'}
                    </span>
                  ) : null}
                </div>

                {/* Avatar */}
                <AvatarParedao
                  id={id}
                  size={emparedadas.length >= 3 ? 185 : 225}
                  f={f}
                  falando={fala}
                  eliminado={cai}
                  humor={cai ? 'eliminado' : salva ? 'vitorioso' : fala ? 'falando' : 'desconfiado'}
                  elencoMap={elencoMap}
                />

                {/* Nome + Selo de destino */}
                <div style={{textAlign: 'center', width: '100%'}}>
                  <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: emparedadas.length >= 3 ? 34 : 42, color: '#fff', lineHeight: 1.05, ...CONTORNO(4)}}>
                    {ia.apelido}
                  </div>
                  <div style={{fontFamily: FONTE, fontWeight: 700, fontSize: 16, color: '#cbd5e1', marginBottom: 8}}>{ia.modelo}</div>
                  {cai ? (
                    <div style={{display: 'inline-flex', alignItems: 'center', gap: 7, background: '#dc2626', color: '#fff', border: '2.5px solid #fff', borderRadius: 10, padding: '4px 16px', fontFamily: FONTE, fontWeight: 900, fontSize: 17, letterSpacing: 1.4}}>
                      <IconeX size={18} cor="#fff" />
                      <span>ELIMINADA</span>
                    </div>
                  ) : salva ? (
                    <div style={{display: 'inline-flex', alignItems: 'center', gap: 7, background: '#16a34a', color: '#fff', border: '2.5px solid #fff', borderRadius: 10, padding: '4px 16px', fontFamily: FONTE, fontWeight: 900, fontSize: 17, letterSpacing: 1.4}}>
                      <IconeCheck size={18} cor="#fff" />
                      <span>SALVA</span>
                    </div>
                  ) : ehDiscurso && fala ? (
                    <div style={{display: 'inline-flex', alignItems: 'center', gap: 7, background: '#fbbf24', color: '#0b1020', borderRadius: 10, padding: '4px 16px', fontFamily: FONTE, fontWeight: 900, fontSize: 16, letterSpacing: 1.2}}>
                      <IconeMicrofone size={17} cor="#0b1020" />
                      <span>NO MICROFONE</span>
                    </div>
                  ) : (
                    <div style={{height: 34}} />
                  )}
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </AbsoluteFill>
  );
};
