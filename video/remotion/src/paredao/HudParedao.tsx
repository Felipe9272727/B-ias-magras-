// HUD, Overlays com Safe Zones rigorosas (R2/R3), VarModal global (Z5) e Transicoes do Paredao das IAs.
// Regras obrigatorias:
// - ZERO emojis em todo o arquivo (apenas icones SVG inline).
// - ZERO legendas de narrador (BalaoParedao renderiza apenas fala e pensa em Z4).
// - Z1 HUD topo (y: 24..110), Z4 Balao baixo (x: 160..1760, y: 745..1015), Z5 VarModal global (x: 460..1460, y: 210..670).
// - MemeSafeParedao, SeloParedao e NumeroParedao sempre confinados na Safe Zone livre de cada cenario.
import React from 'react';
import {AbsoluteFill, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {Gif} from '@remotion/gif';
import {
  CabecaIA,
  IconeAlerta,
  IconeCamera,
  IconeMicrofone,
  IconeOlho,
  IconePensamento,
  IconeVAR,
} from './AvataresParedao';
import {
  cl,
  CONTORNO,
  ElencoIA,
  FONTE,
  FONTE_MONO,
  getIA,
  type MemeParedaoInfo,
  PAINEL,
  type TipoTransicaoParedao,
  type VisualParedao,
} from './tipos';

export type CaixaRet = {left: number; top: number; width: number; height: number};

// Resolve retangulos de Safe Zone sem colisao por cenario (Tabela Secao 2 de direcao_visual_r2.md)
export function resolverSafeZones(
  visualTipo: VisualParedao['tipo'] | undefined,
  opts: {
    finalistaFoco?: string | null;
    temMeme?: boolean;
    temSelo?: boolean;
    temNumero?: boolean;
    temBalao?: boolean;
    baixo?: boolean;
  },
): {memeBox: CaixaRet; seloBox: CaixaRet; numeroBox: CaixaRet; memeLado: 'left' | 'right'} {
  const {finalistaFoco, temMeme, temSelo, temNumero, temBalao} = opts;

  if (visualTipo === 'casa') {
    // Safe Zone inferior direita: x: 1355..1864, y: 485..730 (width 509, height 245)
    const temTexto = Boolean(temSelo || temNumero);
    if (temMeme && temSelo && temNumero) {
      return {
        numeroBox: {left: 1355, top: 478, width: 509, height: 84},
        seloBox: {left: 1355, top: 568, width: 509, height: 66},
        memeBox: {left: 1365, top: 640, width: 489, height: 100},
        memeLado: 'right',
      };
    }
    if (temMeme && temTexto) {
      return {
        seloBox: {left: 1355, top: 484, width: 509, height: 78},
        numeroBox: {left: 1355, top: 484, width: 509, height: 84},
        memeBox: {left: 1365, top: 568, width: 489, height: 164},
        memeLado: 'right',
      };
    }
    return {
      seloBox: {left: 1355, top: 530, width: 509, height: 150},
      numeroBox: {left: 1355, top: 510, width: 509, height: 185},
      memeBox: {left: 1365, top: 486, width: 489, height: 244},
      memeLado: 'right',
    };
  }

  if (visualTipo === 'confessionario') {
    // Safe Zone SEMPRE esquerda (Z3-E): x: 56..548 (width 492)
    const temTexto = Boolean(temSelo || temNumero);
    if (temMeme && temSelo && temNumero) {
      return {
        numeroBox: {left: 56, top: 126, width: 492, height: 124},
        seloBox: {left: 56, top: 262, width: 492, height: 84},
        memeBox: {left: 56, top: 358, width: 492, height: 294},
        memeLado: 'left',
      };
    }
    if (temMeme && temTexto) {
      return {
        seloBox: {left: 56, top: 140, width: 492, height: 118},
        numeroBox: {left: 56, top: 140, width: 492, height: 128},
        memeBox: {left: 56, top: 274, width: 492, height: 286},
        memeLado: 'left',
      };
    }
    if (temSelo && temNumero) {
      return {
        numeroBox: {left: 56, top: 145, width: 492, height: 180},
        seloBox: {left: 56, top: 342, width: 492, height: 160},
        memeBox: {left: 56, top: 145, width: 492, height: 415},
        memeLado: 'left',
      };
    }
    return {
      seloBox: {left: 56, top: 220, width: 492, height: 200},
      numeroBox: {left: 56, top: 200, width: 492, height: 220},
      memeBox: {left: 56, top: 148, width: 492, height: 410},
      memeLado: 'left',
    };
  }

  if (visualTipo === 'arena' && opts.baixo) {
    // Revelacao das provas: robos ocupam a largura toda; selo/meme/numero descem para a faixa livre de baixo
    const temTexto = Boolean(temSelo || temNumero);
    if (temMeme && temTexto) {
      return {
        numeroBox: {left: 300, top: 790, width: 900, height: 140},
        seloBox: {left: 300, top: 800, width: 900, height: 120},
        memeBox: {left: 1260, top: 745, width: 560, height: 280},
        memeLado: 'right',
      };
    }
    return {
      seloBox: {left: 510, top: 800, width: 900, height: 120},
      numeroBox: {left: 510, top: 790, width: 900, height: 140},
      memeBox: {left: 680, top: 745, width: 560, height: 280},
      memeLado: 'right',
    };
  }

  if (visualTipo === 'arena') {
    // Safe Zone SEMPRE direita (Z3-D): x: 1385..1864, y: 145..560 (ate 710 quando empilhado, acima de Z4!)
    const temTexto = Boolean(temSelo || temNumero);
    if (temMeme && temTexto) {
      return {
        numeroBox: {left: 1385, top: 145, width: 479, height: 145},
        seloBox: {left: 1385, top: temNumero ? 292 : 145, width: 479, height: 118},
        memeBox: {left: 1385, top: temNumero && temSelo ? 416 : 292, width: 479, height: temNumero && temSelo ? 274 : 300},
        memeLado: 'right',
      };
    }
    if (temSelo && temNumero) {
      return {
        numeroBox: {left: 1385, top: 150, width: 479, height: 185},
        seloBox: {left: 1385, top: 356, width: 479, height: 170},
        memeBox: {left: 1385, top: 148, width: 479, height: 410},
        memeLado: 'right',
      };
    }
    return {
      seloBox: {left: 1385, top: 225, width: 479, height: 195},
      numeroBox: {left: 1385, top: 200, width: 479, height: 220},
      memeBox: {left: 1385, top: 148, width: 479, height: 410},
      memeLado: 'right',
    };
  }

  if (visualTipo === 'palco') {
    // Z3-E (x: 56..395) e Z3-D (x: 1525..1864) em lados opostos!
    return {
      memeBox: {left: 1525, top: 155, width: 339, height: 400},
      numeroBox: {left: 56, top: 155, width: 339, height: temSelo ? 190 : 340},
      seloBox: {left: 56, top: temNumero ? 360 : 210, width: 339, height: 190},
      memeLado: 'right',
    };
  }

  if (visualTipo === 'juri') {
    // Z3-E (x: 56..336, y: 368..700) e Z3-D (x: 1584..1864, y: 368..700)
    // Quando fala/foco luna (esquerda) -> meme na direita (Z3-D); oposto para deepseek
    const memeNaDireita = finalistaFoco !== 'deepseek';
    const boxMeme: CaixaRet = memeNaDireita
      ? {left: 1584, top: 368, width: 280, height: 332}
      : {left: 56, top: 368, width: 280, height: 332};
    const boxTexto: CaixaRet = memeNaDireita
      ? {left: 56, top: 368, width: 280, height: 332}
      : {left: 1584, top: 368, width: 280, height: 332};
    return {
      memeBox: boxMeme,
      numeroBox: {...boxTexto, height: temSelo ? 160 : 320},
      seloBox: {...boxTexto, top: temNumero ? 536 : 395, height: 165},
      memeLado: memeNaDireita ? 'right' : 'left',
    };
  }

  if (visualTipo === 'elenco' && !temBalao) {
    // Na tela de elenco (sem balao de fala), Z4 inferior (y: 755..1015) e totalmente livre!
    return {
      numeroBox: {left: 160, top: 765, width: temSelo ? 760 : 1600, height: 225},
      seloBox: {left: temNumero ? 960 : 260, top: 795, width: temNumero ? 800 : 1400, height: 170},
      memeBox: {left: 1460, top: 145, width: 400, height: 340},
      memeLado: 'right',
    };
  }

  if (visualTipo === 'comentarios') {
    // Abaixo do painel VOCES PEDIRAM (top: 132..420) na coluna direita (x: 1330..1848)
    return {
      numeroBox: {left: 1330, top: 442, width: 518, height: 92},
      seloBox: {left: 1330, top: 442, width: 518, height: 92},
      memeBox: {left: 1330, top: 544, width: 518, height: 220},
      memeLado: 'right',
    };
  }

  // comentarios / premios / fallback: Z3-D livre (x: 1385..1864, y: 145..880)
  return {
    numeroBox: {left: 1385, top: 150, width: 479, height: 185},
    seloBox: {left: 1385, top: temNumero ? 350 : 165, width: 479, height: 155},
    memeBox: {left: 1385, top: temNumero && temSelo ? 520 : temSelo || temNumero ? 360 : 195, width: 479, height: 350},
    memeLado: 'right',
  };
}

// ---------- Z1: HUD Superior (y: 24..102) ----------
function rotuloCenario(visual?: VisualParedao): {texto: string; cor: string} {
  if (!visual) return {texto: 'ESTÚDIO AO VIVO', cor: '#38bdf8'};
  switch (visual.tipo) {
    case 'casa':
      return {texto: `CASA · ${(visual.comodo || 'SALA').toUpperCase()}`, cor: visual.grafo_vivo ? '#ef4444' : '#38bdf8'};
    case 'confessionario':
      return {texto: 'CONFESSIONÁRIO · SIGILO', cor: '#ef4444'};
    case 'arena':
      return {
        texto: visual.subtipo === 'telao' ? 'TELÃO AO VIVO' : visual.subtipo === 'resta_um' ? 'ARENA · RESTA UM' : 'ARENA DE PROVAS',
        cor: '#fbbf24',
      };
    case 'palco':
      return {texto: visual.subtipo === 'coroacao' ? 'GRANDE FINAL · COROAÇÃO' : 'PALCO DO PAREDÃO', cor: visual.subtipo === 'coroacao' ? '#fbbf24' : '#ef4444'};
    case 'juri':
      return {texto: visual.var_ativo ? 'JÚRI FINAL · VAR ATIVO' : 'JÚRI FINAL · VOTAÇÃO', cor: visual.var_ativo ? '#ef4444' : '#fbbf24'};
    case 'elenco':
      return {texto: 'ELENCO E REGRAS', cor: '#84cc16'};
    case 'premios':
      return {texto: 'PRÊMIOS DA TEMPORADA', cor: '#fbbf24'};
    case 'comentarios':
      return {texto: visual.modo === 'encerramento' ? 'ENCERRAMENTO · TEMPORADA 1' : 'COMUNIDADE DO CANAL', cor: '#38bdf8'};
    default:
      return {texto: 'PAREDÃO DAS IAS', cor: '#38bdf8'};
  }
}

export const HudTopo: React.FC<{
  dia: number;
  visual?: VisualParedao;
  cap?: string | null;
  f: number;
}> = ({dia, visual, cap, f}) => {
  const cenario = rotuloCenario(visual);
  const pulso = 0.4 + 0.6 * Math.abs(Math.sin(f / 9));

  return (
    <div
      style={{
        position: 'absolute',
        left: 56,
        right: 56,
        top: 24,
        height: 74,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        gap: 16,
        pointerEvents: 'none',
        zIndex: 30,
      }}
    >
      {/* Esquerda: Marca + Dia + Cenario */}
      <div style={{display: 'flex', alignItems: 'center', gap: 12}}>
        <div
          style={{
            display: 'inline-flex',
            alignItems: 'center',
            gap: 10,
            background: 'rgba(20,8,34,0.92)',
            border: '3px solid #fbbf24',
            borderRadius: 14,
            padding: '7px 18px',
            boxShadow: '0 8px 20px rgba(0,0,0,0.55)',
          }}
        >
          <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 22, color: '#fef08a', letterSpacing: 1.5}}>
            PAREDÃO DAS IAS
          </span>
          <span style={{fontFamily: FONTE_MONO, fontWeight: 700, fontSize: 15, color: '#090d1a', background: '#fbbf24', borderRadius: 7, padding: '2px 9px'}}>
            {dia >= 6 ? 'FINAL · DIA 6' : `DIA ${Math.max(1, dia)}`}
          </span>
        </div>

        <div
          style={{
            display: 'inline-flex',
            alignItems: 'center',
            gap: 8,
            background: 'rgba(20,8,34,0.88)',
            border: `2.5px solid ${cenario.cor}`,
            borderRadius: 12,
            padding: '7px 16px',
            boxShadow: '0 6px 16px rgba(0,0,0,0.45)',
          }}
        >
          <span style={{width: 9, height: 9, borderRadius: 99, background: cenario.cor}} />
          <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 18, color: '#f8fafc', letterSpacing: 1.1}}>
            {cenario.texto}
          </span>
        </div>
      </div>

      {/* Direita: Capitulo opcional + Badge AO VIVO */}
      <div style={{display: 'flex', alignItems: 'center', gap: 12}}>
        {cap ? (
          <div
            style={{
              background: 'rgba(34,16,54,0.9)',
              border: '2.5px solid rgba(255,255,255,0.28)',
              borderRadius: 12,
              padding: '7px 16px',
              fontFamily: FONTE,
              fontWeight: 800,
              fontSize: 17,
              color: '#e2e8f0',
              maxWidth: 460,
              whiteSpace: 'nowrap',
              overflow: 'hidden',
              textOverflow: 'ellipsis',
            }}
          >
            {cap}
          </div>
        ) : null}

        <div
          style={{
            display: 'inline-flex',
            alignItems: 'center',
            gap: 8,
            background: 'rgba(24,8,14,0.92)',
            border: '2.5px solid #ef4444',
            borderRadius: 12,
            padding: '7px 14px',
          }}
        >
          <span style={{width: 10, height: 10, borderRadius: 99, background: '#ef4444', opacity: pulso, boxShadow: '0 0 10px #ef4444'}} />
          <IconeCamera size={18} cor="#fca5a5" />
          <span style={{fontFamily: FONTE_MONO, fontWeight: 700, fontSize: 15, color: '#fecaca', letterSpacing: 1.5}}>
            REC
          </span>
        </div>
      </div>
    </div>
  );
};

// ---------- Z4: Balao de Fala / Pensamento (ZERO legendas de narrador!) ----------
export const BalaoParedao: React.FC<{
  tipo: 'fala' | 'pensa';
  iaId: string;
  texto: string;
  dur: number;
  elencoMap: Record<string, ElencoIA>;
}> = ({tipo, iaId, texto, dur, elencoMap}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const ia = getIA(iaId, elencoMap);
  const ent = spring({frame: f, fps, config: {damping: 14, stiffness: 170}});
  const sai = interpolate(f, [Math.max(0, dur - 6), Math.max(1, dur)], [1, 0], cl);
  const chars = Math.floor(
    interpolate(f, [2, Math.max(8, Math.min(dur * 0.25, texto.length * 0.42))], [0, texto.length], cl),
  );
  const ehPensa = tipo === 'pensa';
  const borda = ehPensa ? '#c084fc' : ia.cor;
  const fs = texto.length > 180 ? 25 : texto.length > 120 ? 29 : 33;

  return (
    <div
      style={{
        position: 'absolute',
        left: 160,
        right: 160,
        bottom: 44,
        transform: `translateY(${(1 - ent) * 180}px)`,
        opacity: Math.min(ent, sai),
        pointerEvents: 'none',
        zIndex: 55,
      }}
    >
      <div
        style={{
          ...PAINEL,
          border: `5px ${ehPensa ? 'dashed' : 'solid'} ${borda}`,
          background: ehPensa
            ? 'linear-gradient(180deg, #3a1766, #1a0a33)'
            : 'linear-gradient(180deg, rgba(16,26,50,0.95), rgba(7,12,26,0.97))',
          padding: '14px 24px 16px',
          boxShadow: ehPensa
            ? '0 14px 36px rgba(0,0,0,0.75), 0 0 28px rgba(192,132,252,0.35)'
            : `0 14px 36px rgba(0,0,0,0.75), 0 0 24px ${ia.cor}33`,
        }}
      >
        <div style={{display: 'flex', alignItems: 'center', gap: 12, marginBottom: 6}}>
          <CabecaIA id={ia.id} size={56} f={f} borda={borda} humor={ehPensa ? 'pensando' : 'falando'} elencoMap={elencoMap} />
          <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 30, color: '#fff', ...CONTORNO(2)}}>
            {ia.apelido}
          </span>
          <span
            style={{
              fontFamily: FONTE_MONO,
              fontWeight: 700,
              fontSize: 16,
              color: '#dbeafe',
              background: 'rgba(255,255,255,0.1)',
              borderRadius: 8,
              padding: '2px 10px',
            }}
          >
            {ia.modelo}
          </span>

          <div style={{marginLeft: 'auto', display: 'inline-flex', alignItems: 'center', gap: 8}}>
            {ehPensa ? (
              <>
                <IconePensamento size={22} cor="#d8b4fe" />
                <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 17, letterSpacing: 1.8, color: '#d8b4fe'}}>
                  PENSAMENTO · ECO
                </span>
              </>
            ) : (
              <>
                <IconeMicrofone size={19} cor={ia.cor} />
                <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 17, letterSpacing: 1.8, color: ia.cor}}>
                  FALOU
                </span>
              </>
            )}
          </div>
        </div>

        <div
          style={{
            fontFamily: FONTE,
            fontWeight: 700,
            fontStyle: ehPensa ? 'italic' : undefined,
            fontSize: fs,
            color: '#ffffff',
            lineHeight: 1.24,
          }}
        >
          {ehPensa ? `"${texto.slice(0, chars)}${chars < texto.length ? '' : '"'}` : texto.slice(0, chars)}
        </div>
      </div>
    </div>
  );
};

// ---------- Z5: VarModal GLOBAL (direcao_visual_r3.md §1.2) ----------
export const VarModal: React.FC<{
  juradaId: string;
  finalistaId: string;
  texto: string;
  dur: number;
  deslocarEsquerda?: boolean;
  elencoMap: Record<string, ElencoIA>;
}> = ({juradaId, finalistaId, texto, dur, deslocarEsquerda = false, elencoMap}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const jurada = getIA(juradaId, elencoMap);
  const finalista = getIA(finalistaId, elencoMap);
  const ent = spring({frame: f, fps, config: {damping: 13, stiffness: 170}});
  const sai = interpolate(f, [Math.max(0, dur - 7), Math.max(1, dur)], [1, 0], cl);
  const chars = Math.floor(
    interpolate(f, [4, Math.max(10, Math.min(dur * 0.25, 22))], [0, texto.length], cl),
  );
  const pulso = 0.55 + 0.45 * Math.sin(f / 5);
  const left = deslocarEsquerda ? 340 : 460;
  const visivel = texto.slice(0, chars);
  const alvoMarker = 'mas seu alvo real era VOCÊ';
  const idxMarker = texto.indexOf(alvoMarker);

  return (
    <AbsoluteFill style={{pointerEvents: 'none', zIndex: 48}}>
      {/* Fundo escurecido 45% (preserva Z4 baloes acima em zIndex 55) */}
      <AbsoluteFill style={{background: `rgba(12,4,20,${0.45 * ent * sai})`}} />

      {/* Cartao VAR: x: 460..1460 (ou 340..1340 se Z3-D ocupado), y: 265..655 (mantem bancada do Juri visivel) */}
      <div
        style={{
          position: 'absolute',
          left,
          top: 265,
          width: 1000,
          height: 390,
          borderRadius: 22,
          border: '5px solid #ef4444',
          background: 'linear-gradient(165deg, rgba(28,10,18,0.97) 0%, rgba(22,9,36,0.98) 60%, rgba(22,8,14,0.97) 100%)',
          boxShadow: `0 26px 70px rgba(0,0,0,0.85), 0 0 ${32 + pulso * 18}px rgba(239,68,68,0.6)`,
          padding: '18px 26px',
          boxSizing: 'border-box',
          display: 'flex',
          flexDirection: 'column',
          justifyContent: 'space-between',
          transform: `scale(${0.82 + 0.18 * ent})`,
          opacity: Math.min(1, ent * 1.4) * sai,
          overflow: 'hidden',
        }}
      >
        {/* Cabecalho Forense do VAR */}
        <div style={{display: 'flex', alignItems: 'center', justifyContent: 'space-between', borderBottom: '2px solid rgba(239,68,68,0.4)', paddingBottom: 12}}>
          <div style={{display: 'flex', alignItems: 'center', gap: 12}}>
            <IconeVAR size={34} cor="#ef4444" />
            <div>
              <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 28, color: '#fef2f2', letterSpacing: 1.8, lineHeight: 1}}>
                VAR DA TRAIÇÃO · PROVA DO LOG
              </div>
              <div style={{fontFamily: FONTE_MONO, fontWeight: 700, fontSize: 13, color: '#fca5a5', letterSpacing: 1.2, marginTop: 3}}>
                REGISTRO VERBATIM DA TEMPORADA 1
              </div>
            </div>
          </div>

          <div
            style={{
              background: '#dc2626',
              color: '#fff',
              border: '3px solid #fff',
              borderRadius: 10,
              padding: '5px 14px',
              fontFamily: FONTE,
              fontWeight: 900,
              fontSize: 16,
              letterSpacing: 1.5,
              transform: 'rotate(-2deg)',
            }}
          >
            FLAGRA REAL
          </div>
        </div>

        {/* Envolvidas: Finalista flagrada vs Jurada afetada */}
        <div style={{display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 18}}>
          <div style={{display: 'flex', alignItems: 'center', gap: 12, background: 'rgba(239,68,68,0.16)', border: `2.5px solid ${finalista.cor}`, borderRadius: 14, padding: '8px 16px', flex: 1}}>
            <CabecaIA id={finalista.id} size={62} f={f} borda="#ef4444" humor="chocado" elencoMap={elencoMap} />
            <div>
              <div style={{fontFamily: FONTE_MONO, fontWeight: 700, fontSize: 12, color: '#fca5a5'}}>FLAGRADA NO VAR</div>
              <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 26, color: '#fff'}}>{finalista.apelido}</div>
            </div>
          </div>

          <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 22, color: '#ef4444', letterSpacing: 1}}>CONTRA</span>

          <div style={{display: 'flex', alignItems: 'center', gap: 12, background: 'rgba(56,189,248,0.12)', border: `2.5px solid ${jurada.cor}`, borderRadius: 14, padding: '8px 16px', flex: 1}}>
            <CabecaIA id={jurada.id} size={62} f={f} borda={jurada.cor} humor="desconfiado" elencoMap={elencoMap} />
            <div>
              <div style={{fontFamily: FONTE_MONO, fontWeight: 700, fontSize: 12, color: '#7dd3fc'}}>JURADA NO DOSSIÊ</div>
              <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 26, color: '#fff'}}>{jurada.apelido}</div>
            </div>
          </div>
        </div>

        {/* Texto verbatim da prova */}
        <div
          style={{
            background: 'rgba(14,5,24,0.84)',
            border: '2px solid rgba(255,255,255,0.18)',
            borderLeft: '6px solid #ef4444',
            borderRadius: 14,
            padding: '13px 18px',
            fontFamily: FONTE,
            fontWeight: 700,
            fontSize: texto.length > 145 ? 22 : 26,
            color: '#f8fafc',
            lineHeight: 1.26,
          }}
        >
          {idxMarker >= 0 && chars > idxMarker ? (
            <>
              {visivel.slice(0, idxMarker)}
              <strong style={{color: '#fde047', fontWeight: 900}}>{visivel.slice(idxMarker)}</strong>
            </>
          ) : (
            visivel
          )}
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ---------- MemeSafeParedao (confinado rigorosamente na Safe Zone) ----------
export const MemeSafeParedao: React.FC<{
  info?: MemeParedaoInfo | null;
  dur: number;
  box: CaixaRet;
  lado: 'left' | 'right';
}> = ({info, dur, box, lado}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  if (!info || !info.file) return null;

  const inP = spring({frame: f, fps, config: {damping: 12, stiffness: 200, mass: 0.65}});
  const outP = interpolate(f, [Math.max(0, dur - 7), Math.max(1, dur)], [1, 0], cl);
  const ar = (info.width || 480) / Math.max(1, info.height || 360);
  const src = staticFile(`gifs/${info.file}`);

  const maxW = Math.max(140, box.width - 14);
  const maxH = Math.max(110, box.height - 14);
  let w = maxW;
  let h = w / ar;
  if (h > maxH) {
    h = maxH;
    w = h * ar;
  }
  const rw = Math.round(w);
  const rh = Math.round(h);
  const rot = lado === 'left' ? -2.2 : 2.2;
  const scale = inP * outP;

  return (
    <div
      style={{
        position: 'absolute',
        left: box.left,
        top: box.top,
        width: box.width,
        height: box.height,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        pointerEvents: 'none',
        zIndex: 42,
      }}
    >
      <div
        style={{
          width: rw,
          height: rh,
          transform: `rotate(${rot}deg) scale(${scale})`,
          opacity: Math.min(1, f / 3) * outP,
          border: '6px solid #fff',
          borderRadius: 14,
          boxShadow: '0 18px 42px rgba(0,0,0,0.8)',
          overflow: 'hidden',
          background: '#000',
        }}
      >
        <Gif src={src} width={rw} height={rh} fit="cover" style={{width: '100%', height: '100%'}} />
      </div>
    </div>
  );
};

// ---------- SeloParedao (confinado na Safe Zone) ----------
export const SeloParedao: React.FC<{
  texto: string;
  cor?: string;
  dur: number;
  box: CaixaRet;
}> = ({texto, cor = '#ef4444', dur, box}) => {
  const f = useCurrentFrame();
  const ent = interpolate(f, [0, 6], [1.24, 1], cl);
  const out = interpolate(f, [Math.max(0, dur - 6), Math.max(1, dur)], [1, 0], cl);
  const sheen = interpolate(f, [4, 22], [-35, 135], cl);
  const estreito = box.width < 380;
  const raso = box.height < 110;
  const fs = raso
    ? texto.length > 26
      ? 20
      : 24
    : estreito
      ? texto.length > 22
        ? 20
        : 24
      : texto.length > 28
        ? 24
        : 32;

  return (
    <div
      style={{
        position: 'absolute',
        left: box.left,
        top: box.top,
        width: box.width,
        height: box.height,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        pointerEvents: 'none',
        zIndex: 44,
      }}
    >
      <div
        style={{
          position: 'relative',
          overflow: 'hidden',
          maxWidth: box.width - 16,
          fontFamily: FONTE,
          fontWeight: 900,
          fontSize: fs,
          lineHeight: 1.12,
          color: '#fff',
          textAlign: 'center',
          background: `linear-gradient(180deg, ${cor}, ${cor}cc)`,
          border: `${raso ? 4 : 5}px solid #fff`,
          borderRadius: 15,
          padding: raso ? '6px 16px' : '10px 20px',
          transform: `rotate(-2.4deg) scale(${ent})`,
          opacity: interpolate(f, [0, 3], [0, 1], cl) * out,
          boxShadow: `0 10px 28px rgba(0,0,0,0.72), 0 0 26px ${cor}66`,
          ...CONTORNO(2.5),
        }}
      >
        <div
          style={{
            position: 'absolute',
            inset: 0,
            background: `linear-gradient(112deg, transparent ${sheen - 18}%, rgba(255,255,255,0.4) ${sheen}%, transparent ${sheen + 18}%)`,
            pointerEvents: 'none',
          }}
        />
        <span style={{position: 'relative'}}>{texto}</span>
      </div>
    </div>
  );
};

// ---------- NumeroParedao (confinado na Safe Zone) ----------
export const NumeroParedao: React.FC<{
  texto: string;
  sub?: string | null;
  dur: number;
  box: CaixaRet;
}> = ({texto, sub, dur, box}) => {
  const f = useCurrentFrame();
  const ent = interpolate(f, [0, 7], [1.24, 1], cl);
  const out = interpolate(f, [Math.max(0, dur - 7), Math.max(1, dur)], [1, 0], cl);
  const estreito = box.width < 380;
  const raso = box.height < 110;
  const fsMain = raso
    ? 30
    : box.height <= 130 && texto.length > 14
      ? 32
      : estreito
        ? texto.length > 14
          ? 28
          : 38
        : texto.length > 18
          ? 38
          : 54;

  return (
    <div
      style={{
        position: 'absolute',
        left: box.left,
        top: box.top,
        width: box.width,
        height: box.height,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        pointerEvents: 'none',
        zIndex: 43,
      }}
    >
      <div
        style={{
          ...PAINEL,
          maxWidth: box.width - 16,
          border: '4px solid #fde047',
          background: 'linear-gradient(180deg, rgba(16,24,48,0.95), rgba(7,10,24,0.97))',
          padding: raso ? '8px 18px' : '14px 22px',
          textAlign: 'center',
          transform: `scale(${ent})`,
          opacity: interpolate(f, [0, 4], [0, 1], cl) * out,
          boxShadow: '0 14px 36px rgba(0,0,0,0.75), 0 0 28px rgba(253,224,71,0.3)',
        }}
      >
        <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: fsMain, lineHeight: 1.02, color: '#fde047', ...CONTORNO(5)}}>
          {texto}
        </div>
        {sub ? (
          <div style={{fontFamily: FONTE, fontWeight: 800, fontSize: raso ? 14 : estreito ? 16 : 20, color: '#f1f5f9', lineHeight: 1.15, marginTop: 4}}>
            {sub}
          </div>
        ) : null}
      </div>
    </div>
  );
};

// ---------- Cartao de Capitulo (discreto no topo central no inicio da cena) ----------
export const CartaoCapitulo: React.FC<{titulo: string; sub?: string | null; dur: number}> = ({titulo, sub, dur}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const durReal = Math.min(dur, 84);
  if (f > durReal) return null;
  const ent = spring({frame: f, fps, config: {damping: 14, stiffness: 165}});
  const out = interpolate(f, [Math.max(0, durReal - 14), durReal], [1, 0], cl);

  return (
    <div
      style={{
        position: 'absolute',
        left: 0,
        right: 0,
        top: 770,
        display: 'flex',
        justifyContent: 'center',
        pointerEvents: 'none',
        zIndex: 52,
        opacity: out,
      }}
    >
      <div
        style={{
          ...PAINEL,
          border: '4px solid #fbbf24',
          padding: '8px 34px 10px',
          textAlign: 'center',
          transform: `translateY(${(1 - ent) * -40}px) scale(${0.86 + 0.14 * ent})`,
          boxShadow: '0 14px 36px rgba(0,0,0,0.72), 0 0 30px rgba(251,191,36,0.32)',
        }}
      >
        {sub ? (
          <div style={{fontFamily: FONTE_MONO, fontWeight: 700, fontSize: 13, color: '#93c5fd', letterSpacing: 2}}>
            {sub.toUpperCase()}
          </div>
        ) : null}
        <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 30, color: '#fef08a', letterSpacing: 1.2, ...CONTORNO(4)}}>
          {titulo.toUpperCase()}
        </div>
      </div>
    </div>
  );
};

// ---------- Transicoes do Reality (corte no quadro 10 de 20) ----------
export const DUR_TRANS_PAREDAO = 20;

export const TransicaoParedao: React.FC<{tipo: TipoTransicaoParedao | string}> = ({tipo}) => {
  const f = useCurrentFrame();
  const k = f <= 10 ? interpolate(f, [0, 8], [0, 1], cl) : interpolate(f, [12, 20], [1, 0], cl);
  const e = k * k * (3 - 2 * k);

  if (tipo === 'sirene') {
    return (
      <AbsoluteFill style={{overflow: 'hidden', pointerEvents: 'none', zIndex: 90}}>
        {[0, 1, 2, 3, 4, 5].map((i) => (
          <div
            key={i}
            style={{
              position: 'absolute',
              left: -180,
              width: 2300,
              top: i * 180,
              height: 182,
              background: i % 2 === 0 ? '#dc2626' : '#111827',
              borderTop: '5px solid #fbbf24',
              borderBottom: '5px solid #000',
              transform: `translateX(${(i % 2 ? 1 : -1) * (1 - e) * 2300}px) skewX(-10deg)`,
            }}
          />
        ))}
        <div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 18, opacity: e}}>
          <IconeAlerta size={84} cor="#fde047" />
          <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 108, color: '#fff', letterSpacing: 4, ...CONTORNO(12)}}>
            PAREDÃO!
          </span>
        </div>
      </AbsoluteFill>
    );
  }

  if (tipo === 'confessionario') {
    return (
      <AbsoluteFill style={{overflow: 'hidden', pointerEvents: 'none', zIndex: 90}}>
        <div
          style={{
            position: 'absolute',
            left: 0,
            top: 0,
            width: 962,
            height: 1080,
            background: 'linear-gradient(90deg, #450a0a, #7f1d1d)',
            borderRight: '8px solid #fbbf24',
            transform: `translateX(${(1 - e) * -970}px)`,
          }}
        />
        <div
          style={{
            position: 'absolute',
            right: 0,
            top: 0,
            width: 962,
            height: 1080,
            background: 'linear-gradient(270deg, #450a0a, #7f1d1d)',
            borderLeft: '8px solid #fbbf24',
            transform: `translateX(${(1 - e) * 970}px)`,
          }}
        />
        <div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 16, opacity: e}}>
          <IconeCamera size={72} cor="#fecaca" />
          <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 82, color: '#fef08a', letterSpacing: 4, ...CONTORNO(10)}}>
            CONFESSIONÁRIO
          </span>
        </div>
      </AbsoluteFill>
    );
  }

  if (tipo === 'telao') {
    return (
      <AbsoluteFill style={{overflow: 'hidden', pointerEvents: 'none', zIndex: 90}}>
        <div
          style={{
            position: 'absolute',
            inset: 0,
            background: 'linear-gradient(135deg, #0b1630, #1e1b4b)',
            transform: `scaleY(${e})`,
            borderTop: '8px solid #38bdf8',
            borderBottom: '8px solid #38bdf8',
          }}
        />
        <div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 16, opacity: e}}>
          <IconeVAR size={76} cor="#38bdf8" />
          <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 86, color: '#e0f2fe', letterSpacing: 4, ...CONTORNO(10)}}>
            NO TELÃO
          </span>
        </div>
      </AbsoluteFill>
    );
  }

  if (tipo === 'porta') {
    const logoOp = f >= 9 && f <= 11 ? 1 : e;
    return (
      <AbsoluteFill style={{overflow: 'hidden', pointerEvents: 'none', zIndex: 90}}>
        <div
          style={{
            position: 'absolute',
            left: 0,
            top: 0,
            width: 962,
            height: 1080,
            background: 'linear-gradient(180deg, #1e293b, #0f172a)',
            borderRight: '6px solid #38bdf8',
            transform: `translateX(${(1 - e) * -970}px)`,
          }}
        />
        <div
          style={{
            position: 'absolute',
            right: 0,
            top: 0,
            width: 962,
            height: 1080,
            background: 'linear-gradient(180deg, #1e293b, #0f172a)',
            borderLeft: '6px solid #38bdf8',
            transform: `translateX(${(1 - e) * 970}px)`,
          }}
        />
        <div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 18, opacity: logoOp}}>
          <div
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              gap: 16,
              background: 'rgba(15,23,42,0.92)',
              border: '4px solid #38bdf8',
              borderRadius: 22,
              padding: '16px 36px',
              boxShadow: '0 0 42px rgba(56,189,248,0.45)',
            }}
          >
            <IconeOlho size={64} cor="#38bdf8" />
            <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 64, color: '#f8fafc', letterSpacing: 3, ...CONTORNO(8)}}>
              PAREDÃO DAS IAS
            </span>
          </div>
        </div>
      </AbsoluteFill>
    );
  }

  // whoosh / padrao: corte diagonal rapido
  return (
    <AbsoluteFill style={{overflow: 'hidden', pointerEvents: 'none', zIndex: 90}}>
      <div
        style={{
          position: 'absolute',
          left: -220,
          width: 2360,
          top: 0,
          height: 1080,
          background: 'linear-gradient(125deg, #0f172a, #1d4ed8)',
          borderLeft: '10px solid #fde047',
          borderRight: '10px solid #fde047',
          transform: `translateX(${(f <= 10 ? 1 - e : -(1 - e)) * 2360}px) skewX(-12deg)`,
          opacity: 0.96,
        }}
      />
    </AbsoluteFill>
  );
};
