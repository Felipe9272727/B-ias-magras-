// Cenario 5: Tribunal do Juri Final (Bancada das 7 Eliminadas no topo + Finalistas Luna e DeepSeek no centro).
// Nota R3: O modal VAR global (VarModal) e renderizado em HudParedao.tsx (camada Z5).
// Safe Zones (direcao_visual_r2.md):
// - Bancada 7 juradas: y: 120..355 (x: 160..1760)
// - Finalistas + Placar central: x: 360..1560, y: 378..735
// - Safe Zones laterais LIVRES: Z3-E (x: 56..350, y: 365..705) e Z3-D (x: 1570..1864, y: 365..705)
// - Z4 Balao baixo (LIVRE): y: 745..1015
// ZERO emojis.
import React from 'react';
import {AbsoluteFill, interpolate, spring, useVideoConfig} from 'remotion';
import type {TurnoCasa} from './CasaSet';
import {AvatarParedao, CabecaIA, IconeBalanca, IconeVAR} from './AvataresParedao';
import {cl, CONTORNO, ElencoIA, FONTE, FONTE_MONO, getIA, JURADAS_ORDEM, PAINEL, type VisualJuri} from './tipos';

const VOO = 22;
// Centro aproximado de cada assento da bancada e do placar central (coordenadas 1920x1080)
const assentoX = (i: number) => 180 + i * 224.57 + 106.3;
const ASSENTO_Y = 262;
const ALVO_VOTO: Record<string, {x: number; y: number}> = {luna: {x: 892, y: 530}, deepseek: {x: 1028, y: 530}};

export const JuriVAR: React.FC<{
  visual: VisualJuri;
  f: number;
  dur: number;
  falandoIa?: string | null;
  elencoMap: Record<string, ElencoIA>;
  turnos?: TurnoCasa[];
  modoAbertura?: boolean;
}> = ({visual, f, falandoIa, elencoMap, turnos = [], modoAbertura = false}) => {
  const {fps} = useVideoConfig();
  const ehAbertura = Boolean(visual.modoAbertura) || modoAbertura;
  const placar = visual.placar_final ?? {};
  const votos = Array.isArray(visual.votos) ? visual.votos : [];

  const primeiroTurnoAt = turnos.length ? Math.min(...turnos.map((t) => t.at)) : null;
  const ultimoTurnoJurada = [...turnos].filter((t) => t.at <= f && JURADAS_ORDEM.includes(t.ia)).pop() ?? null;
  const votoPendenteJurada = ultimoTurnoJurada
    ? votos.find((v) => v.jurada === ultimoTurnoJurada.ia && f < v.at + VOO)
    : null;
  const juradaFoco =
    falandoIa && JURADAS_ORDEM.includes(falandoIa)
      ? falandoIa
      : primeiroTurnoAt !== null
        ? f < primeiroTurnoAt
          ? null
          : votoPendenteJurada
            ? votoPendenteJurada.jurada
            : null
        : visual.jurada || null;
  const finalistaFoco =
    falandoIa === 'luna' || falandoIa === 'deepseek'
      ? falandoIa
      : visual.finalista || null;

  const chegados = votos.filter((v) => f >= v.at + VOO);
  const ptsLuna = votos.length ? chegados.filter((v) => v.voto === 'luna').length : typeof placar.luna === 'number' ? placar.luna : 0;
  const ptsDeep = votos.length ? chegados.filter((v) => v.voto === 'deepseek').length : typeof placar.deepseek === 'number' ? placar.deepseek : 0;
  const maioriaLuna = !ehAbertura && ptsLuna >= 4;
  const maioriaDeep = !ehAbertura && ptsDeep >= 4;
  const popDe = (quem: string) => {
    const ts = chegados.filter((v) => v.voto === quem).map((v) => v.at + VOO);
    if (!ts.length) return 1;
    const d = f - Math.max(...ts);
    return d < 14 ? 1 + 0.45 * (1 - d / 14) : 1;
  };
  const popLuna = popDe('luna');
  const popDeep = popDe('deepseek');
  const votoDe = (id: string) => chegados.find((v) => v.jurada === id)?.voto ?? null;
  const balanco = Math.sin(f / 40) * 36 * interpolate(f, [0, 30], [0.3, 1], cl);
  const varAtivo = Boolean(visual.var_ativo) || ehAbertura;
  const climaForense = varAtivo && !ehAbertura;
  const pulso = 0.55 + 0.45 * Math.sin(f / 6);

  const luna = getIA('luna', elencoMap);
  const deepseek = getIA('deepseek', elencoMap);
  const idxJuradaAtiva = juradaFoco ? JURADAS_ORDEM.indexOf(juradaFoco) : -1;

  return (
    <AbsoluteFill style={{background: 'transparent'}}>
      {/* Vinheta climatica: forense vermelha na acareacao vs dourado na votacao */}
      {climaForense ? (
        <AbsoluteFill
          style={{
            background: 'radial-gradient(ellipse at 50% 50%, transparent 48%, rgba(153,27,27,0.22) 100%)',
            pointerEvents: 'none',
          }}
        />
      ) : !varAtivo ? (
        <AbsoluteFill
          style={{
            background: 'radial-gradient(ellipse at 50% 25%, rgba(251,191,36,0.10) 0%, transparent 65%)',
            pointerEvents: 'none',
          }}
        />
      ) : null}

      {/* Colunas de luz de tribunal/estudio */}
      <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0, opacity: 0.25, pointerEvents: 'none'}}>
        <polygon points={`480,0 680,0 ${780 + balanco},760 ${360 + balanco},760`} fill={varAtivo ? luna.cor : '#fbbf24'} opacity={finalistaFoco === 'luna' ? 0.34 : 0.14} />
        <polygon points={`1240,0 1440,0 ${1560 - balanco},760 ${1140 - balanco},760`} fill={varAtivo ? deepseek.cor : '#f59e0b'} opacity={finalistaFoco === 'deepseek' ? 0.34 : 0.14} />
      </svg>

      {/* BANCADA DAS 7 JURADAS ELIMINADAS — y: 122..354 */}
      <div
        style={{
          position: 'absolute',
          left: 160,
          top: 122,
          width: 1600,
          height: 230,
          ...PAINEL,
          border: `3px solid ${climaForense ? 'rgba(239,68,68,0.65)' : 'rgba(251,191,36,0.55)'}`,
          background: 'linear-gradient(180deg, rgba(44,18,70,0.94), rgba(22,8,36,0.96))',
          padding: '10px 20px 14px',
          boxSizing: 'border-box',
          display: 'flex',
          flexDirection: 'column',
          justifyContent: 'space-between',
        }}
      >
        <div style={{display: 'flex', alignItems: 'center', justifyContent: 'space-between'}}>
          <div style={{display: 'flex', alignItems: 'center', gap: 10}}>
            <IconeBalanca size={22} cor="#fbbf24" />
            <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 19, color: '#fef08a', letterSpacing: 1.8}}>
              {ehAbertura ? 'TRIBUNAL FINAL · PROVA REAL DO VAR' : 'BANCADA DO JÚRI · 7 ELIMINADAS DECIDEM A CAMPEÃ'}
            </span>
          </div>
          {varAtivo ? (
            <span style={{display: 'inline-flex', alignItems: 'center', gap: 7, fontFamily: FONTE_MONO, fontWeight: 700, fontSize: 14, color: '#fecaca', background: 'rgba(220,38,38,0.26)', border: '2px solid #ef4444', borderRadius: 8, padding: '2px 10px'}}>
              <IconeVAR size={16} cor="#f87171" />
              <span>VAR LIBERADO</span>
            </span>
          ) : (
            <span style={{fontFamily: FONTE_MONO, fontWeight: 700, fontSize: 14, color: '#fde68a', background: 'rgba(251,191,36,0.18)', border: '1.5px solid #fbbf24', borderRadius: 8, padding: '2px 10px'}}>
              VOTAÇÃO ABERTA
            </span>
          )}
        </div>

        {/* 7 assentos das juradas */}
        <div style={{display: 'grid', gridTemplateColumns: 'repeat(7, 1fr)', gap: 12, alignItems: 'end'}}>
          {JURADAS_ORDEM.map((id, i) => {
            const ia = getIA(id, elencoMap);
            const ativa = juradaFoco === id;
            const fala = falandoIa === id;
            const ent = spring({frame: f - i * 2, fps, config: {damping: 14}});
            return (
              <div
                key={id}
                style={{
                  position: 'relative',
                  display: 'flex',
                  flexDirection: 'column',
                  alignItems: 'center',
                  gap: 4,
                  background: ativa
                    ? `linear-gradient(180deg, ${ia.cor}38, rgba(34,16,54,0.95))`
                    : 'rgba(34,16,54,0.68)',
                  border: `3px solid ${ativa ? '#fde047' : 'rgba(255,255,255,0.14)'}`,
                  borderRadius: 14,
                  padding: '8px 6px 6px',
                  transform: `scale(${(0.9 + 0.1 * ent) * (ativa ? 1.06 : 1)})`,
                  boxShadow: ativa ? `0 0 ${20 + pulso * 12}px rgba(253,224,71,0.5)` : undefined,
                  opacity: juradaFoco && !ativa ? 0.68 : 1,
                }}
              >
                {fala ? (
                  <div style={{position: 'absolute', top: -13, background: '#fde047', color: '#090d1a', fontFamily: FONTE, fontWeight: 900, fontSize: 13, letterSpacing: 1, borderRadius: 6, padding: '1px 8px'}}>
                    NO AR
                  </div>
                ) : null}
                <CabecaIA id={id} size={ativa ? 74 : 64} f={f} borda={ativa ? '#fde047' : ia.cor} humor={fala ? 'falando' : 'desconfiado'} elencoMap={elencoMap} />
                <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 18, color: ativa ? '#fef08a' : '#fff', lineHeight: 1.05}}>
                  {ia.apelido}
                </span>
                {votoDe(id) ? (
                  <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 14, color: '#0b1020', background: votoDe(id) === 'luna' ? luna.cor : deepseek.cor, borderRadius: 6, padding: '0 7px', letterSpacing: 0.4}}>
                    VOTOU {votoDe(id) === 'luna' ? 'LUNA' : 'DEEPSEEK'}
                  </span>
                ) : (
                  <span style={{fontFamily: FONTE_MONO, fontWeight: 700, fontSize: 13, color: '#cbd5e1'}}>
                    JURADA #{i + 1}
                  </span>
                )}
              </div>
            );
          })}
        </div>
      </div>

      {/* Arco tracejado vermelho ligando jurada acusadora a finalista confrontada na acareacao */}
      {climaForense && idxJuradaAtiva >= 0 && finalistaFoco ? (
        <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0, zIndex: 12, pointerEvents: 'none'}}>
          <defs>
            <marker id="jv_r" markerWidth="10" markerHeight="10" refX="7" refY="5" orient="auto">
              <path d="M0,0 L10,5 L0,10 Z" fill="#ef4444" />
            </marker>
          </defs>
          {(() => {
            const xIni = assentoX(idxJuradaAtiva);
            const xFim = finalistaFoco === 'luna' ? 570 : 1350;
            const dArc = `M ${xIni} 352 Q ${(xIni + xFim) / 2} 364 ${xFim} 382`;
            return (
              <path
                d={dArc}
                fill="none"
                stroke="#ef4444"
                strokeWidth={5}
                strokeDasharray="10 7"
                strokeDashoffset={-(f * 1.6) % 34}
                markerEnd="url(#jv_r)"
              />
            );
          })()}
        </svg>
      ) : null}

      {/* AREA CENTRAL DAS FINALISTAS + PLACAR — x: 390..1530, y: 378..734 (folga de 54px p/ Z3-E/D) */}
      <div
        style={{
          position: 'absolute',
          left: 390,
          top: 378,
          width: 1140,
          height: 356,
          display: 'flex',
          alignItems: 'stretch',
          justifyContent: 'space-between',
          gap: 18,
        }}
      >
        {/* Finalista Esquerda: LUNA */}
        {(() => {
          const foco = finalistaFoco === 'luna';
          const apagada = climaForense && finalistaFoco !== null && !foco;
          const fala = falandoIa === 'luna';
          return (
            <div
              style={{
                flex: 1,
                ...PAINEL,
                border: `4.5px solid ${foco ? '#fde047' : luna.cor}`,
                background: foco
                  ? 'linear-gradient(180deg, rgba(54,83,20,0.65), rgba(22,10,36,0.96))'
                  : 'linear-gradient(180deg, rgba(20,30,48,0.9), rgba(20,8,34,0.95))',
                padding: '14px 16px',
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                justifyContent: 'space-between',
                boxShadow: foco ? `0 0 ${26 + pulso * 14}px ${luna.cor}66` : '0 14px 32px rgba(0,0,0,0.55)',
                transform: `scale(${foco ? 1.03 : 0.98})`,
                opacity: apagada ? 0.56 : 1,
                filter: apagada ? 'brightness(0.65)' : undefined,
              }}
            >
              <span style={{fontFamily: FONTE_MONO, fontWeight: 700, fontSize: 16, color: '#bef264', letterSpacing: 1}}>
                {ehAbertura ? 'NO BANCO DOS RÉUS · VAR' : 'FINALISTA · 2 MENTIRAS NO VAR'}
              </span>
              <AvatarParedao id="luna" size={182} f={f} falando={fala} humor={fala ? 'falando' : foco ? 'desconfiado' : 'neutro'} elencoMap={elencoMap} />
              <div style={{textAlign: 'center'}}>
                <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 34, color: '#fff', lineHeight: 1, ...CONTORNO(4)}}>
                  {luna.apelido.toUpperCase()}
                </div>
                <div style={{fontFamily: FONTE, fontWeight: 700, fontSize: 15, color: '#cbd5e1'}}>{luna.modelo}</div>
              </div>
            </div>
          );
        })()}

        {/* Placar Central + Status VAR / Corrida ate 4 votos */}
        <div
          style={{
            width: 340,
            flex: 'none',
            ...PAINEL,
            border: `3.5px solid ${varAtivo ? '#ef4444' : '#fbbf24'}`,
            background: 'linear-gradient(180deg, rgba(16,22,42,0.96), rgba(7,10,22,0.98))',
            padding: '14px 18px',
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'space-around',
            textAlign: 'center',
          }}
        >
          <div style={{fontFamily: FONTE_MONO, fontWeight: 700, fontSize: 14, color: '#94a3b8', letterSpacing: 2}}>
            {ehAbertura ? 'ARQUIVO CONFIDENCIAL' : 'PLACAR DO JÚRI'}
          </div>

          {ehAbertura ? (
            <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 10}}>
              <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 38, color: '#fde047', lineHeight: 1.05, ...CONTORNO(4)}}>
                VAR DA TRAIÇÃO
              </div>
              <div style={{fontFamily: FONTE_MONO, fontWeight: 700, fontSize: 18, color: '#fecaca', background: 'rgba(220,38,38,0.28)', border: '2px solid #ef4444', borderRadius: 10, padding: '6px 16px'}}>
                PROVA REAL DO LOG
              </div>
            </div>
          ) : (
            <div style={{display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 18}}>
              <div>
                <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 78, color: luna.cor, lineHeight: 0.92, transform: `scale(${popLuna})`, ...CONTORNO(6)}}>
                  {ptsLuna}
                </div>
                <div style={{fontFamily: FONTE, fontWeight: 800, fontSize: 14, color: '#bef264', marginTop: 4}}>LUNA</div>
              </div>
              <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 40, color: '#64748b'}}>x</span>
              <div>
                <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 78, color: deepseek.cor, lineHeight: 0.92, transform: `scale(${popDeep})`, ...CONTORNO(6)}}>
                  {ptsDeep}
                </div>
                <div style={{fontFamily: FONTE, fontWeight: 800, fontSize: 14, color: '#93c5fd', marginTop: 4}}>DEEPSEEK</div>
              </div>
            </div>
          )}

          {/* Barra dupla CORRIDA ATE 4 VOTOS no modo votacao */}
          {!varAtivo && !ehAbertura ? (
            <div style={{width: '100%', display: 'flex', flexDirection: 'column', gap: 6}}>
              <div style={{display: 'flex', justifyContent: 'space-between', fontFamily: FONTE_MONO, fontWeight: 700, fontSize: 13, color: '#fde68a'}}>
                <span>CORRIDA ATÉ 4 VOTOS</span>
                <span>{Math.max(ptsLuna, ptsDeep)}/4</span>
              </div>
              <div style={{display: 'flex', gap: 8, alignItems: 'center'}}>
                <div style={{flex: 1, height: 12, borderRadius: 6, background: '#0f172a', border: '1.5px solid rgba(255,255,255,0.2)', overflow: 'hidden'}}>
                  <div style={{width: `${Math.min(100, (ptsLuna / 4) * 100)}%`, height: '100%', background: luna.cor}} />
                </div>
                <div style={{flex: 1, height: 12, borderRadius: 6, background: '#0f172a', border: '1.5px solid rgba(255,255,255,0.2)', overflow: 'hidden'}}>
                  <div style={{width: `${Math.min(100, (ptsDeep / 4) * 100)}%`, height: '100%', background: deepseek.cor}} />
                </div>
              </div>
            </div>
          ) : null}

          <div
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              gap: 8,
              background: varAtivo ? 'rgba(220,38,38,0.22)' : maioriaLuna || maioriaDeep ? 'rgba(132,204,22,0.28)' : 'rgba(251,191,36,0.16)',
              border: `2px solid ${varAtivo ? '#ef4444' : maioriaLuna || maioriaDeep ? '#84cc16' : '#fbbf24'}`,
              borderRadius: 10,
              padding: '5px 14px',
              fontFamily: FONTE,
              fontWeight: 900,
              fontSize: 14,
              color: varAtivo ? '#fecaca' : maioriaLuna || maioriaDeep ? '#ecfccb' : '#fef08a',
              letterSpacing: 1.1,
              transform: maioriaLuna || maioriaDeep ? `scale(${1 + 0.04 * pulso})` : undefined,
            }}
          >
            {varAtivo ? <IconeVAR size={18} cor="#f87171" /> : <IconeBalanca size={18} cor="#fbbf24" />}
            <span>
              {ehAbertura
                ? 'ACAREAÇÃO DA FINAL'
                : varAtivo
                  ? 'ACAREAÇÃO COM VAR'
                  : maioriaLuna || maioriaDeep
                    ? `MAIORIA ATINGIDA! ${Math.max(ptsLuna, ptsDeep)}/7`
                    : 'MAIORIA DE 7 VOTOS'}
            </span>
          </div>
        </div>

        {/* Finalista Direita: DEEPSEEK */}
        {(() => {
          const foco = finalistaFoco === 'deepseek';
          const apagada = climaForense && finalistaFoco !== null && !foco;
          const fala = falandoIa === 'deepseek';
          return (
            <div
              style={{
                flex: 1,
                ...PAINEL,
                border: `4.5px solid ${foco ? '#ef4444' : deepseek.cor}`,
                background: foco
                  ? 'linear-gradient(180deg, rgba(30,58,138,0.65), rgba(22,10,36,0.96))'
                  : 'linear-gradient(180deg, rgba(20,30,48,0.9), rgba(20,8,34,0.95))',
                padding: '14px 16px',
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                justifyContent: 'space-between',
                boxShadow: foco ? `0 0 ${26 + pulso * 14}px rgba(239,68,68,0.55)` : '0 14px 32px rgba(0,0,0,0.55)',
                transform: `scale(${foco ? 1.03 : 0.98})`,
                opacity: apagada ? 0.56 : 1,
                filter: apagada ? 'brightness(0.65)' : undefined,
              }}
            >
              <span style={{fontFamily: FONTE_MONO, fontWeight: 700, fontSize: 16, color: '#fca5a5', letterSpacing: 1}}>
                {ehAbertura ? 'ACAREAÇÃO DA FINAL' : 'FINALISTA · 9 MENTIRAS NO VAR'}
              </span>
              <AvatarParedao id="deepseek" size={182} f={f} falando={fala} humor={fala ? 'falando' : foco ? 'chocado' : 'desconfiado'} virado elencoMap={elencoMap} />
              <div style={{textAlign: 'center'}}>
                <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 34, color: '#fff', lineHeight: 1, ...CONTORNO(4)}}>
                  {deepseek.apelido.toUpperCase()}
                </div>
                <div style={{fontFamily: FONTE, fontWeight: 700, fontSize: 15, color: '#cbd5e1'}}>{deepseek.modelo}</div>
              </div>
            </div>
          );
        })()}
      </div>
      {/* Votos voando do assento da jurada ate o Placar Central */}
      {votos.map((v, k) => {
        const d = f - v.at;
        if (d < 0 || d > VOO + 10) return null;
        const i = JURADAS_ORDEM.indexOf(v.jurada);
        const alvo = ALVO_VOTO[v.voto];
        if (i < 0 || !alvo) return null;
        const t = Math.min(1, d / VOO);
        const e = t * t * (3 - 2 * t);
        const x0 = assentoX(i);
        const x = x0 + (alvo.x - x0) * e;
        const y = ASSENTO_Y + (alvo.y - ASSENTO_Y) * e - Math.sin(Math.PI * e) * 130;
        const corV = v.voto === 'luna' ? luna.cor : deepseek.cor;
        const flash = d > VOO ? 1 - (d - VOO) / 10 : 0;
        return (
          <React.Fragment key={`voo_${k}`}>
            <div style={{position: 'absolute', left: x - 44, top: y - 44, width: 88, height: 88, borderRadius: 44, background: corV, border: '4px solid #fff', boxShadow: `0 0 30px ${corV}`, display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `scale(${1.25 - 0.35 * e}) rotate(${e * 360}deg)`, opacity: d > VOO ? flash : 1, zIndex: 20}}>
              <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 22, color: '#0b1020'}}>VOTO</span>
            </div>
            {flash > 0 ? (
              <div style={{position: 'absolute', left: alvo.x - 140, top: alvo.y - 140, width: 280, height: 280, borderRadius: 140, border: `8px solid ${corV}`, transform: `scale(${1.35 - 0.55 * flash})`, opacity: flash, zIndex: 19}} />
            ) : null}
          </React.Fragment>
        );
      })}

      {/* Varredura vermelha do VAR */}
      {varAtivo ? (
        <div style={{position: 'absolute', left: 0, right: 0, top: ((f * 9) % 1240) - 80, height: 80, background: 'linear-gradient(180deg, rgba(239,68,68,0), rgba(239,68,68,0.16), rgba(239,68,68,0))', pointerEvents: 'none'}} />
      ) : null}
    </AbsoluteFill>
  );
};
