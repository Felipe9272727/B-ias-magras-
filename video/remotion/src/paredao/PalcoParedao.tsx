// Cenario 4: Palco de Eliminacao, Paredao Duplo, Semifinal, Discursos Top 2 e Coroacao.
// Safe Zones (direcao_visual_r2.md):
// - Totens / Coroacao centrados: x: 420..1500, y: 140..735
// - Safe Zones laterais LIVRES: Z3-E (x: 56..395, y: 145..560) e Z3-D (x: 1525..1864, y: 145..560)
// - Z4 Balao baixo (LIVRE): y: 745..1015
// ZERO emojis.
import React from 'react';
import {AbsoluteFill, interpolate, spring, useVideoConfig} from 'remotion';
import {AvatarParedao, CabecaIA, IconeCheck, IconeCoroa, IconeMicrofone, IconeTrofeu, IconeX} from './AvataresParedao';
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

  // Momento dramatico de revelar eliminacao: no numero do placar (revela_at) ou ~55% da cena
  const votosP = Array.isArray(visual.votos) ? visual.votos : [];
  const revelaAt = typeof visual.revela_at === 'number' ? visual.revela_at : Math.min(dur * 0.52, 130);
  const mostraElim = f >= revelaAt;
  const desdeRevela = f - revelaAt;
  const suspense = !mostraElim && revelaAt - f < 75;
  const chegaramPara = (id: string) => votosP.filter((v) => v.para === id && f >= v.at);
  const popVoto = (id: string) => {
    const ts = chegaramPara(id).map((v) => v.at);
    if (!ts.length) return 1;
    const d = f - Math.max(...ts);
    return d < 12 ? 1 + 0.4 * (1 - d / 12) : 1;
  };
  const FileiraVotos: React.FC<{id: string; size: number}> = ({id, size}) => {
    const lista = chegaramPara(id);
    if (!votosP.length) return null;
    return (
      <div style={{display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: 5, minHeight: size + 4}}>
        {lista.map((v, k) => {
          const sp = spring({frame: f - v.at, fps, config: {damping: 11, stiffness: 180}});
          return (
            <div key={`${v.de}_${k}`} style={{transform: `translateY(${(1 - sp) * -90}px) scale(${0.3 + 0.7 * sp})`, opacity: Math.min(1, sp * 1.5)}}>
              <CabecaIA id={v.de} size={size} f={f + k * 5} humor="desconfiado" elencoMap={elencoMap} />
            </div>
          );
        })}
      </div>
    );
  };
  // Carimbo X caindo + tremor na revelacao
  const carimbo = mostraElim ? spring({frame: desdeRevela, fps, config: {damping: 9, stiffness: 220}}) : 0;
  const tremorRev = mostraElim && desdeRevela < 14 ? Math.sin(f * 2.7) * 9 * (1 - desdeRevela / 14) : 0;

  // ---------- MODO COROACAO (d6_campea) ----------
  if (sub === 'coroacao') {
    const campea = getIA(visual.campea || 'luna', elencoMap);
    const vice = getIA(visual.vice || 'deepseek', elencoMap);
    const pCampea = placar[campea.id] ?? 5;
    const pVice = placar[vice.id] ?? 2;
    const ent = spring({frame: f, fps, config: {damping: 11, stiffness: 130}});
    const confettiCores = ['#fbbf24', '#84cc16', '#38bdf8', '#f472b6', '#ffffff'];

    return (
      <AbsoluteFill style={{background: 'transparent'}}>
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

        {/* Palco Central de Coroacao — x: 420..1500, y: 128..720 */}
        <div
          style={{
            position: 'absolute',
            left: 420,
            top: 128,
            width: 1080,
            height: 592,
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'space-between',
          }}
        >
          <div style={{display: 'inline-flex', alignItems: 'center', gap: 14, background: 'rgba(34,16,54,0.9)', border: '4px solid #fbbf24', borderRadius: 16, padding: '7px 28px', boxShadow: '0 0 36px rgba(251,191,36,0.45)'}}>
            <IconeTrofeu size={32} cor="#fbbf24" />
            <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 32, color: '#fef08a', letterSpacing: 2, ...CONTORNO(4)}}>
              GRANDE CAMPEÃ · TEMPORADA 1
            </span>
            <IconeTrofeu size={32} cor="#fbbf24" />
          </div>

          {/* Campea ao centro + Vice prata ao lado */}
          <div style={{display: 'flex', alignItems: 'flex-end', justifyContent: 'center', gap: 46, width: '100%'}}>
            {/* Podio Campea */}
            <div
              style={{
                width: 470,
                ...PAINEL,
                border: `5px solid #fbbf24`,
                background: 'linear-gradient(180deg, rgba(64,52,14,0.88), rgba(24,10,38,0.96))',
                padding: '16px 22px',
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                transform: `scale(${0.75 + 0.25 * ent})`,
                boxShadow: `0 22px 54px rgba(0,0,0,0.7), 0 0 ${34 + pulso * 18}px rgba(251,191,36,0.55)`,
              }}
            >
              <div style={{display: 'inline-flex', alignItems: 'center', gap: 8, background: '#fbbf24', color: '#0b1020', borderRadius: 10, padding: '3px 16px', fontFamily: FONTE, fontWeight: 900, fontSize: 18, letterSpacing: 1.5, marginBottom: 6}}>
                <IconeCoroa size={20} cor="#0b1020" />
                <span>1º LUGAR · {pCampea} VOTOS</span>
              </div>
              <AvatarParedao id={campea.id} size={200} f={f} lider humor="vitorioso" elencoMap={elencoMap} />
              <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 44, color: '#fef08a', lineHeight: 1.05, ...CONTORNO(5)}}>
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
                background: 'linear-gradient(180deg, rgba(52,26,80,0.88), rgba(22,9,36,0.95))',
                padding: '14px 20px',
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                opacity: interpolate(f, [8, 22], [0, 0.94], cl),
              }}
            >
              <div style={{fontFamily: FONTE_MONO, fontWeight: 700, fontSize: 16, color: '#cbd5e1', background: 'rgba(148,163,184,0.2)', borderRadius: 8, padding: '3px 12px', marginBottom: 6}}>
                2º LUGAR · {pVice} VOTOS
              </div>
              <AvatarParedao id={vice.id} size={150} f={f} humor="desconfiado" elencoMap={elencoMap} />
              <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 32, color: '#fff', lineHeight: 1.08, ...CONTORNO(3)}}>
                {vice.apelido}
              </div>
              <div style={{fontFamily: FONTE, fontWeight: 700, fontSize: 16, color: '#94a3b8'}}>{vice.modelo}</div>
            </div>
          </div>

          {/* Pilula de resumo da campanha entrando em f=120 */}
          {(() => {
            const pEnt = f >= 120 ? spring({frame: f - 120, fps, config: {damping: 13, stiffness: 150}}) : 0;
            return (
              <div
                style={{
                  ...PAINEL,
                  border: '3px solid #fbbf24',
                  background: 'rgba(20,8,34,0.94)',
                  padding: '8px 26px',
                  fontFamily: FONTE_MONO,
                  fontWeight: 700,
                  fontSize: 18,
                  color: '#fef08a',
                  letterSpacing: 1.4,
                  opacity: pEnt,
                  transform: `translateY(${(1 - pEnt) * 20}px) scale(${0.92 + 0.08 * pEnt})`,
                }}
              >
                3 VIPs · 2 MENTIRAS NO VAR · 5x2 NO JÚRI
              </div>
            );
          })()}
        </div>
      </AbsoluteFill>
    );
  }

  // ---------- MODO SEMIFINAL (d5_palco — grid 2x2 simetrico neutro ate revela_at) ----------
  if (sub === 'semifinal') {
    const top2 = Array.isArray(visual.top2) ? visual.top2 : ['luna', 'deepseek'];
    const fora = eliminadas.length ? eliminadas : ['inkling', 'hydrogen'];
    const ordemGrid = ['luna', 'hydrogen', 'deepseek', 'inkling'];
    const linhaCima = ordemGrid.slice(0, 2);
    const linhaBaixo = ordemGrid.slice(2, 4);

    const renderCardSemi = (id: string, idx: number) => {
      const ia = getIA(id, elencoMap);
      const fala = falandoIa === id;
      const ent = spring({frame: f - idx * 5, fps, config: {damping: 13}});
      const naFinalPos = top2.includes(id);
      const eliminadaPos = fora.includes(id);
      const ehImune = id === 'luna';
      const votosN = chegaramPara(id).length;

      const mostrarVerde = mostraElim ? naFinalPos : ehImune;
      const mostrarVermelho = mostraElim && eliminadaPos;
      const borda = fala ? '#fff' : mostrarVerde ? '#4ade80' : mostrarVermelho ? '#ef4444' : ia.cor;
      const bg = mostrarVerde
        ? 'linear-gradient(180deg, rgba(16,44,32,0.85), rgba(22,10,36,0.96))'
        : mostrarVermelho
          ? 'linear-gradient(180deg, rgba(72,16,22,0.82), rgba(14,10,18,0.95))'
          : 'linear-gradient(180deg, rgba(40,18,64,0.88), rgba(20,8,34,0.95))';
      const humorCard = mostrarVerde ? 'vitorioso' : mostrarVermelho ? 'eliminado' : 'desconfiado';

      return (
        <div
          key={id}
          style={{
            flex: 1,
            position: 'relative',
            ...PAINEL,
            border: `4px solid ${borda}`,
            background: bg,
            padding: '14px 18px',
            display: 'flex',
            alignItems: 'center',
            gap: 16,
            opacity: ent,
            transform: `translateX(${mostrarVermelho ? tremorRev : 0}px) scale(${(0.88 + 0.12 * ent) * (fala ? 1.05 : 1)})`,
            boxShadow: fala ? `0 0 28px ${ia.cor}88` : undefined,
          }}
        >
          <div style={{position: 'relative', flex: 'none'}}>
            <div style={{position: 'absolute', inset: -10, borderRadius: '50%', background: `radial-gradient(circle, ${ia.cor}3a 0%, transparent 70%)`, pointerEvents: 'none'}} />
            <AvatarParedao id={id} size={126} f={f} falando={fala} eliminado={mostrarVermelho} humor={humorCard} elencoMap={elencoMap} />
          </div>
          <div style={{minWidth: 0, flex: 1}}>
            <div style={{display: 'inline-flex', alignItems: 'center', gap: 6, fontFamily: FONTE, fontWeight: 900, fontSize: 15, color: mostrarVerde ? '#4ade80' : mostrarVermelho ? '#fca5a5' : '#fde68a', letterSpacing: 1.2}}>
              {mostrarVerde ? <IconeCheck size={18} cor="#4ade80" /> : mostrarVermelho ? <IconeX size={18} cor="#ef4444" /> : null}
              <span>
                {mostraElim
                  ? naFinalPos
                    ? 'NA GRANDE FINAL'
                    : 'ELIMINADO NA SEMI'
                  : ehImune
                    ? 'IMUNE NA FINAL'
                    : `${votosN} ${votosN === 1 ? 'VOTO' : 'VOTOS'} P/ SALVAR`}
              </span>
            </div>
            <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 34, color: '#fff', lineHeight: 1.05, ...CONTORNO(3)}}>
              {ia.apelido}
            </div>
            <div style={{fontFamily: FONTE, fontWeight: 700, fontSize: 16, color: '#cbd5e1'}}>{ia.modelo}</div>
            <FileiraVotos id={id} size={36} />
          </div>
          {mostrarVermelho && carimbo > 0 ? (
            <div style={{position: 'absolute', right: 16, top: 14, transform: `scale(${2.2 - 1.2 * carimbo}) rotate(-10deg)`, opacity: Math.min(1, carimbo * 1.4), pointerEvents: 'none'}}>
              <IconeX size={74} cor="#ef4444" />
            </div>
          ) : null}
        </div>
      );
    };

    return (
      <AbsoluteFill style={{background: 'transparent'}}>
        <div
          style={{
            position: 'absolute',
            left: 420,
            top: 136,
            width: 1080,
            height: 586,
            display: 'flex',
            flexDirection: 'column',
            justifyContent: 'space-between',
            gap: 14,
          }}
        >
          <div style={{textAlign: 'center'}}>
            <span style={{display: 'inline-flex', alignItems: 'center', gap: 10, ...PAINEL, border: '3.5px solid #38bdf8', padding: '7px 26px', fontFamily: FONTE, fontWeight: 900, fontSize: 28, color: '#e0f2fe', letterSpacing: 1.8}}>
              PALCO DA SEMIFINAL · VOTO PARA SALVAR
            </span>
          </div>
          <div style={{display: 'flex', gap: 24, justifyContent: 'center', flex: 1}}>{linhaCima.map((id, i) => renderCardSemi(id, i))}</div>
          <div style={{display: 'flex', gap: 24, justifyContent: 'center', flex: 1}}>{linhaBaixo.map((id, i) => renderCardSemi(id, i + 2))}</div>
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
      ? 'PAREDÃO DUPLO · 2 ELIMINAÇÕES'
      : 'PALCO DO PAREDÃO · ELIMINAÇÃO';

  return (
    <AbsoluteFill style={{background: ehDiscurso ? 'rgba(20,30,90,0.25)' : 'transparent'}}>
      {/* Holofotes dramaticos do palco com varredura pre-voto */}
      {(() => {
        const sweep = suspense ? Math.sin(f / 7) * 210 : Math.sin(f / 26) * 35;
        return (
          <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0, pointerEvents: 'none', opacity: suspense ? 0.44 : 0.34}}>
            <polygon points={`${560 + sweep},0 ${760 + sweep},0 ${920 + sweep * 0.7},760 ${440 + sweep * 0.7},760`} fill={ehDiscurso ? '#38bdf8' : '#ef4444'} opacity={0.28} />
            <polygon points={`${1160 - sweep},0 ${1360 - sweep},0 ${1480 - sweep * 0.7},760 ${1000 - sweep * 0.7},760`} fill={ehDiscurso ? '#fbbf24' : '#f97316'} opacity={0.24} />
          </svg>
        );
      })()}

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
            const votos = votosP.length ? chegaramPara(id).reduce((acc, v) => acc + (v.peso ?? 1), 0) : placar[id];
            const ent = spring({frame: f - i * 6, fps, config: {damping: 13, stiffness: 150}});
            const focoSuspense = suspense && Math.floor(f / 9) % emparedadas.length === i;

            return (
              <div
                key={id}
                style={{
                  flex: 1,
                  maxWidth: emparedadas.length === 2 ? 440 : 340,
                  ...PAINEL,
                  border: `4.5px solid ${cai ? '#ef4444' : salva ? '#4ade80' : fala || focoSuspense ? '#fde047' : ia.cor}`,
                  position: 'relative',
                  background: cai
                    ? 'linear-gradient(180deg, rgba(105,18,24,0.88), rgba(14,8,14,0.97))'
                    : salva
                      ? 'linear-gradient(180deg, rgba(16,52,32,0.85), rgba(22,10,36,0.96))'
                      : 'linear-gradient(180deg, rgba(46,20,72,0.92), rgba(20,8,34,0.96))',
                  padding: '18px 18px 20px',
                  display: 'flex',
                  flexDirection: 'column',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                  transform: `translateX(${cai ? tremorRev : 0}px) scale(${(0.84 + 0.16 * ent) * (fala ? 1.05 : focoSuspense ? 1.04 : 1)})`,
                  boxShadow: focoSuspense
                    ? '0 0 46px rgba(253,224,71,0.75)'
                    : cai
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
                    <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 22, color: cai ? '#fecaca' : '#fde047', background: 'rgba(14,5,24,0.8)', border: `2px solid ${cai ? '#ef4444' : '#fbbf24'}`, borderRadius: 10, padding: '2px 12px', transform: `scale(${popVoto(id)})`}}>
                      {votos} {votos === 1 ? 'VOTO' : 'VOTOS'}
                    </span>
                  ) : null}
                </div>

                {/* Rim-light radial + Avatar */}
                <div style={{position: 'relative', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
                  <div style={{position: 'absolute', width: 220, height: 220, borderRadius: '50%', background: `radial-gradient(circle, ${ia.cor}38 0%, transparent 70%)`, pointerEvents: 'none'}} />
                  <AvatarParedao
                    id={id}
                    size={votosP.length ? (emparedadas.length >= 3 ? 150 : 185) : emparedadas.length >= 3 ? 185 : 225}
                    f={f}
                    falando={fala}
                    eliminado={cai}
                    humor={cai ? 'eliminado' : salva ? 'vitorioso' : fala ? 'falando' : 'desconfiado'}
                    elencoMap={elencoMap}
                  />
                </div>

                {votosP.length ? <FileiraVotos id={id} size={emparedadas.length >= 3 ? 36 : 42} /> : null}

                {/* Carimbo X gigante caindo sobre a eliminada */}
                {cai && carimbo > 0 ? (
                  <div style={{position: 'absolute', left: '50%', top: '42%', transform: `translate(-50%, -50%) scale(${3.2 - 2.2 * carimbo}) rotate(${-14 + 4 * carimbo}deg)`, opacity: Math.min(1, carimbo * 1.4) * 0.92, pointerEvents: 'none'}}>
                    <IconeX size={200} cor="#ef4444" />
                  </div>
                ) : null}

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
