// Cenario 2: Confessionario 2.5D com poltrona central, troca automatica de IA (troca_ia: true)
// com flash "NO AR" de ~0.25s, e Cartao de Voto / Fato Citado a direita.
// Safe Zones (direcao_visual_r2.md):
// - Poltrona + Avatar central: x: 680..1240, y: 165..740
// - Cartao VOTO / FATO CITADO: direita x: 1270..1864, y: 150..530
// - Safe Zone SEMPRE esquerda (Z3-E): x: 56..540, y: 145..560 (100% LIVRE!)
// - Z4 Balao baixo (LIVRE): y: 745..1015
// ZERO emojis.
import React from 'react';
import {AbsoluteFill, interpolate, spring, useVideoConfig} from 'remotion';
import {AvatarParedao, CabecaIA, IconeAlvo, IconeCamera, IconeCoroa, IconeOlho} from './AvataresParedao';
import {cl, CONTORNO, ElencoIA, FONTE, FONTE_MONO, getIA, PAINEL, type VisualConfessionario} from './tipos';

const ROTULO_VOTO: Record<string, {titulo: string; cor: string}> = {
  LIDER: {titulo: 'INDICAÇÃO DO LÍDER', cor: '#fbbf24'},
  CASA: {titulo: 'VOTO DA CASA · SIGILO', cor: '#ef4444'},
  DUPLO: {titulo: 'PAREDÃO DUPLO · SIGILO', cor: '#f97316'},
  SEMIFINAL: {titulo: 'VOTO DA SEMIFINAL', cor: '#38bdf8'},
};

export const Confessionario25D: React.FC<{
  visual: VisualConfessionario;
  f: number;
  dur: number;
  iaAtiva: string;
  trocaIdade: number;
  falandoIa?: string | null;
  pensandoIa?: string | null;
  temQuadroVotos?: boolean;
  quadroFade?: number;
  temOverlayZ3E?: boolean;
  elencoMap: Record<string, ElencoIA>;
}> = ({
  visual,
  f,
  iaAtiva,
  trocaIdade,
  falandoIa,
  pensandoIa,
  temQuadroVotos = false,
  quadroFade = 1,
  temOverlayZ3E = false,
  elencoMap,
}) => {
  const {fps} = useVideoConfig();
  const iaObj = getIA(iaAtiva, elencoMap);
  const trocouDaInicial = Boolean(visual.ia && iaAtiva !== visual.ia);
  const alvoId = !trocouDaInicial ? visual.alvo : null;
  const alvoObj = alvoId ? getIA(alvoId, elencoMap) : null;
  const tipoVoto = trocouDaInicial && visual.tipo_voto === 'LIDER' ? 'CASA' : visual.tipo_voto || 'CASA';
  const metaVoto = ROTULO_VOTO[tipoVoto] ?? {titulo: `VOTO · ${tipoVoto}`, cor: '#ef4444'};

  // Animacao de corte/troca de camera (~0.25s = 8 frames)
  const emFlashTroca = trocaIdade >= 0 && trocaIdade < 9;
  const flashOp = emFlashTroca ? interpolate(trocaIdade, [0, 3, 9], [0.75, 0.35, 0], cl) : 0;
  const popAvatar = spring({frame: Math.max(0, trocaIdade >= 0 ? trocaIdade : f), fps, config: {damping: 13, stiffness: 180}});
  const pulsoRec = 0.35 + 0.65 * Math.abs(Math.sin(f / 8));

  const estaFalando = falandoIa === iaAtiva;
  const estaPensando = pensandoIa === iaAtiva;
  const opCentral = temQuadroVotos ? quadroFade : 1;
  const scaleOrador = estaFalando || estaPensando ? 1.05 : 1;

  return (
    <AbsoluteFill style={{background: 'transparent'}}>
      {/* Parede acolchoada capitone em SVG (2.5D confessionario) */}
      <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0, opacity: 0.32, pointerEvents: 'none'}}>
        <defs>
          <pattern id="capitone" width="96" height="96" patternUnits="userSpaceOnUse">
            <path d="M48 0 L96 48 L48 96 L0 48 Z" fill="none" stroke="#9f1239" strokeWidth="2.5" />
            <circle cx="48" cy="48" r="4.5" fill="#fb7185" opacity="0.7" />
            <circle cx="0" cy="0" r="3.5" fill="#881337" />
            <circle cx="96" cy="96" r="3.5" fill="#881337" />
          </pattern>
        </defs>
        <rect width={1920} height={1080} fill="url(#capitone)" />
      </svg>

      {/* Feixe de holofote superior sobre a poltrona central (x: 680..1240) */}
      <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0, pointerEvents: 'none'}}>
        <defs>
          <linearGradient id="holofoteConf" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor={iaObj.cor} stopOpacity={0.34} />
            <stop offset="65%" stopColor="#fbbf24" stopOpacity={0.08} />
            <stop offset="100%" stopColor="#000" stopOpacity={0} />
          </linearGradient>
        </defs>
        <polygon points="840,95 1080,95 1290,760 630,760" fill="url(#holofoteConf)" />
      </svg>

      {/* Placa luminosa NO AR acima da poltrona */}
      <div
        style={{
          position: 'absolute',
          left: 830,
          top: 132,
          width: 260,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          gap: 10,
          background: emFlashTroca ? '#dc2626' : 'rgba(24,6,12,0.92)',
          border: `3px solid ${emFlashTroca ? '#fff' : '#ef4444'}`,
          borderRadius: 12,
          padding: '5px 16px',
          boxShadow: `0 0 ${emFlashTroca ? 36 : 18}px rgba(239,68,68,0.7)`,
          opacity: opCentral,
        }}
      >
        <span style={{width: 12, height: 12, borderRadius: 99, background: '#ff2e2e', opacity: emFlashTroca ? 1 : pulsoRec, boxShadow: '0 0 10px #ef4444'}} />
        <IconeCamera size={20} cor="#fecaca" />
        <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 20, color: '#fff', letterSpacing: 2.2}}>
          {emFlashTroca ? 'NO AR · CORTE' : 'NO AR'}
        </span>
      </div>

      {/* POLTRONA + AVATAR CENTRAL — x: 680..1240, y: 165..740 */}
      <div
        style={{
          position: 'absolute',
          left: 680,
          top: 185,
          width: 560,
          height: 550,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          justifyContent: 'flex-end',
          opacity: opCentral,
        }}
      >
        {/* Poltrona 2.5D de veludo vermelho com detalhes dourados */}
        <svg width={520} height={470} viewBox="0 0 520 470" style={{position: 'absolute', bottom: 18, left: 20, pointerEvents: 'none'}}>
          <defs>
            <linearGradient id="poltronaVeludo" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor="#991b1b" />
              <stop offset="100%" stopColor="#450a0a" />
            </linearGradient>
          </defs>
          {/* Sombra no chao */}
          <ellipse cx={260} cy={444} rx={215} ry={22} fill="rgba(0,0,0,0.6)" />
          {/* Encosto alto */}
          <path
            d="M84 68 C84 22 436 22 436 68 L452 340 C452 374 68 374 68 340 Z"
            fill="url(#poltronaVeludo)"
            stroke="#fbbf24"
            strokeWidth={5}
          />
          {/* Linhas de costura do encosto */}
          <path d="M168 50 L156 320 M260 40 L260 326 M352 50 L364 320" stroke="#7f1d1d" strokeWidth={4} opacity={0.75} />
          {/* Bracos laterais acolchoados */}
          <rect x={34} y={248} width={76} height={162} rx={36} fill="#7f1d1d" stroke="#fbbf24" strokeWidth={4.5} />
          <rect x={410} y={248} width={76} height={162} rx={36} fill="#7f1d1d" stroke="#fbbf24" strokeWidth={4.5} />
          {/* Assento */}
          <rect x={86} y={322} width={348} height={92} rx={24} fill="#b91c1c" stroke="#fbbf24" strokeWidth={4.5} />
        </svg>

        {/* Rim-light radial + Avatar sentado na poltrona */}
        <div
          style={{
            position: 'absolute',
            bottom: 130,
            width: 340,
            height: 340,
            borderRadius: '50%',
            background: `radial-gradient(circle, ${iaObj.cor}3a 0%, transparent 68%)`,
            pointerEvents: 'none',
          }}
        />
        <div
          style={{
            position: 'relative',
            marginBottom: 88,
            transform: `scale(${((0.84 + 0.16 * popAvatar) * scaleOrador).toFixed(4)})`,
            filter: `drop-shadow(0 18px 28px rgba(0,0,0,0.72))`,
          }}
        >
          <AvatarParedao
            id={iaAtiva}
            size={290}
            f={f}
            falando={estaFalando}
            lider={tipoVoto === 'LIDER'}
            humor={estaPensando ? 'pensando' : estaFalando ? 'falando' : 'desconfiado'}
            elencoMap={elencoMap}
          />
        </div>

        {/* Cracha do participante na base da poltrona */}
        <div
          style={{
            position: 'relative',
            marginBottom: 8,
            display: 'inline-flex',
            alignItems: 'center',
            gap: 12,
            background: 'rgba(20,8,34,0.94)',
            border: `3.5px solid ${iaObj.cor}`,
            borderRadius: 14,
            padding: '6px 22px',
            boxShadow: `0 8px 24px rgba(0,0,0,0.6), 0 0 22px ${iaObj.cor}55`,
          }}
        >
          <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 30, color: '#fff', ...CONTORNO(2)}}>{iaObj.apelido}</span>
          <span style={{fontFamily: FONTE, fontWeight: 800, fontSize: 18, color: '#cbd5e1', borderLeft: '2px solid rgba(255,255,255,0.2)', paddingLeft: 12}}>
            {iaObj.modelo}
          </span>
        </div>
      </div>

      {/* CARTAO VOTO / FATO CITADO — direita x: 1260..1836, y: 150..530 */}
      <div
        style={{
          position: 'absolute',
          left: 1260,
          top: 150,
          width: 576,
          height: 380,
          ...PAINEL,
          border: `4px solid ${metaVoto.cor}`,
          background: 'linear-gradient(180deg, rgba(24,14,28,0.94), rgba(10,8,18,0.97))',
          padding: '18px 22px',
          boxSizing: 'border-box',
          display: 'flex',
          flexDirection: 'column',
          justifyContent: 'space-between',
          boxShadow: `0 18px 46px rgba(0,0,0,0.7), 0 0 28px ${metaVoto.cor}33`,
          opacity: opCentral,
        }}
      >
        {/* Topo do Cartao */}
        <div style={{display: 'flex', alignItems: 'center', justifyContent: 'space-between', borderBottom: '2px solid rgba(255,255,255,0.14)', paddingBottom: 10}}>
          <div style={{display: 'flex', alignItems: 'center', gap: 10}}>
            {tipoVoto === 'LIDER' ? <IconeCoroa size={24} cor="#fbbf24" /> : <IconeAlvo size={24} cor={metaVoto.cor} />}
            <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 22, color: metaVoto.cor, letterSpacing: 1.2}}>
              {metaVoto.titulo}
            </span>
          </div>
          {visual.troca_ia ? (
            <span style={{fontFamily: FONTE_MONO, fontWeight: 700, fontSize: 14, color: '#fca5a5', background: 'rgba(239,68,68,0.18)', borderRadius: 6, padding: '3px 8px'}}>
              MULTI-CAM
            </span>
          ) : null}
        </div>

        {/* Linha de Voto: Quem vota -> Alvo */}
        <div style={{display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 14, padding: '8px 0'}}>
          <div style={{display: 'flex', alignItems: 'center', gap: 12, flex: 1, minWidth: 0}}>
            <CabecaIA id={iaAtiva} size={66} f={f} elencoMap={elencoMap} />
            <div style={{minWidth: 0}}>
              <div style={{fontFamily: FONTE, fontWeight: 800, fontSize: 14, color: '#94a3b8', letterSpacing: 1}}>NA POLTRONA</div>
              <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 26, color: '#fff', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis'}}>
                {iaObj.apelido}
              </div>
            </div>
          </div>

          {alvoObj ? (
            <>
              <svg width={36} height={24} viewBox="0 0 36 24" style={{flex: 'none'}}>
                <path d="M2 12h28M22 4l9 8-9 8" stroke={metaVoto.cor} strokeWidth={3.5} strokeLinecap="round" strokeLinejoin="round" fill="none" />
              </svg>
              <div style={{display: 'flex', alignItems: 'center', gap: 12, flex: 1, minWidth: 0, background: 'rgba(239,68,68,0.14)', border: '2px solid rgba(239,68,68,0.55)', borderRadius: 14, padding: '6px 10px'}}>
                <CabecaIA id={alvoObj.id} size={58} f={f} borda="#ef4444" elencoMap={elencoMap} />
                <div style={{minWidth: 0}}>
                  <div style={{fontFamily: FONTE, fontWeight: 800, fontSize: 14, color: '#fca5a5', letterSpacing: 1}}>ALVO</div>
                  <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 24, color: '#fff', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis'}}>
                    {alvoObj.apelido}
                  </div>
                </div>
              </div>
            </>
          ) : (
            <div style={{display: 'flex', alignItems: 'center', gap: 8, background: 'rgba(139,92,246,0.18)', border: '2px solid #c084fc', borderRadius: 12, padding: '8px 14px'}}>
              <IconeOlho size={20} cor="#d8b4fe" />
              <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 16, color: '#e9d5ff'}}>SIGILO ATIVO</span>
            </div>
          )}
        </div>

        {/* Fato Citado / Evento Concreto do Log */}
        <div
          style={{
            background: 'rgba(34,16,54,0.84)',
            border: '2px solid rgba(255,255,255,0.14)',
            borderLeft: `5px solid ${metaVoto.cor}`,
            borderRadius: 12,
            padding: '10px 14px',
          }}
        >
          <div style={{fontFamily: FONTE_MONO, fontWeight: 700, fontSize: 14, color: '#94a3b8', letterSpacing: 1.2, marginBottom: 4}}>
            FATO CITADO NO LOG
          </div>
          <div
            style={{
              fontFamily: FONTE,
              fontWeight: 700,
              fontSize: 19,
              color: '#f1f5f9',
              lineHeight: 1.24,
            }}
          >
            {visual.evento_concreto || 'Decisão registrada em sigilo no Confessionário.'}
          </div>
        </div>
      </div>

      {/* Card lateral esquerdo "NO AR NA POLTRONA" quando QuadroVotos ocupa o centro e Z3-E esta livre */}
      {temQuadroVotos && !temOverlayZ3E ? (
        <div
          style={{
            position: 'absolute',
            left: 56,
            top: 140,
            width: 492,
            height: 556,
            ...PAINEL,
            border: `4px solid ${iaObj.cor}`,
            background: 'linear-gradient(180deg, rgba(24,10,36,0.95), rgba(10,6,20,0.97))',
            padding: '20px 24px',
            boxSizing: 'border-box',
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'space-between',
            boxShadow: `0 16px 40px rgba(0,0,0,0.75), 0 0 26px ${iaObj.cor}33`,
          }}
        >
          <div style={{width: '100%', display: 'flex', alignItems: 'center', justifyContent: 'space-between', borderBottom: '2px solid rgba(255,255,255,0.14)', paddingBottom: 10}}>
            <div style={{display: 'flex', alignItems: 'center', gap: 8}}>
              <span style={{width: 11, height: 11, borderRadius: 99, background: '#ef4444', opacity: pulsoRec, boxShadow: '0 0 10px #ef4444'}} />
              <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 18, color: '#fecaca', letterSpacing: 1.5}}>
                NO AR NA POLTRONA
              </span>
            </div>
            <span style={{fontFamily: FONTE_MONO, fontWeight: 700, fontSize: 14, color: metaVoto.cor}}>
              {tipoVoto}
            </span>
          </div>

          <div style={{position: 'relative', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
            <div style={{position: 'absolute', width: 220, height: 220, borderRadius: '50%', background: `radial-gradient(circle, ${iaObj.cor}44 0%, transparent 70%)`}} />
            <AvatarParedao
              id={iaAtiva}
              size={190}
              f={f}
              falando={estaFalando}
              lider={tipoVoto === 'LIDER'}
              humor={estaPensando ? 'pensando' : estaFalando ? 'falando' : 'desconfiado'}
              elencoMap={elencoMap}
            />
          </div>

          <div style={{textAlign: 'center'}}>
            <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 34, color: '#fff', lineHeight: 1.05, ...CONTORNO(2)}}>
              {iaObj.apelido}
            </div>
            <div style={{fontFamily: FONTE_MONO, fontWeight: 700, fontSize: 16, color: '#cbd5e1', marginTop: 4}}>
              {iaObj.modelo}
            </div>
          </div>

          <div style={{width: '100%', background: 'rgba(255,255,255,0.06)', border: `2px solid ${alvoObj ? '#ef4444' : 'rgba(192,132,252,0.5)'}`, borderRadius: 14, padding: '10px 14px', display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 10}}>
            {alvoObj ? (
              <>
                <CabecaIA id={alvoObj.id} size={42} f={f} borda="#ef4444" elencoMap={elencoMap} />
                <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 18, color: '#fecaca'}}>
                  ALVO: {alvoObj.apelido.toUpperCase()}
                </span>
              </>
            ) : (
              <>
                <IconeOlho size={20} cor="#d8b4fe" />
                <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 17, color: '#e9d5ff'}}>
                  APURAÇÃO DO VOTO DA CASA
                </span>
              </>
            )}
          </div>
        </div>
      ) : null}

      {/* Flash curto (~0.25s) na troca de IA no Confessionario */}
      {flashOp > 0.01 ? (
        <AbsoluteFill
          style={{
            background: `linear-gradient(180deg, rgba(239,68,68,${flashOp * 0.55}), rgba(255,255,255,${flashOp * 0.65}))`,
            pointerEvents: 'none',
          }}
        />
      ) : null}
    </AbsoluteFill>
  );
};
