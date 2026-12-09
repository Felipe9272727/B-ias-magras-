// Overlays 2D de 1a geracao sobre o cenario 3D: HUD de topo, Painel de Duelo 2v/3v,
// Balao progressivo com grifos #1..#8/% e waveform, MiniRadarMesa tatico,
// Selo, Numero, MemeSafe, Cartao de Capitulo e telas Elenco / Placar dinamicas. ZERO emojis.
import React from 'react';
import {AbsoluteFill, interpolate, spring, staticFile, useVideoConfig} from 'remotion';
import {Gif} from '@remotion/gif';
import {
  cadeiraPosicao,
  cl,
  CONTORNO,
  ELENCO_FANTASMA,
  type ElencoIA,
  extrairAlvoCadeira,
  FONTE,
  FONTE_COMIC,
  FONTE_MONO,
  getIA,
  getIAPorCadeira,
  type OverFantasma,
  type VisualFantasma,
} from './tipos';

const IconeTrofeuSvg: React.FC<{cor?: string; size?: number}> = ({cor = '#fde047', size = 24}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke={cor} strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round">
    <path d="M6 9H4.5a2.5 2.5 0 0 1 0-5H6" />
    <path d="M18 9h1.5a2.5 2.5 0 0 0 0-5H18" />
    <path d="M4 22h16" />
    <path d="M10 14.66V17c0 .55-.47.98-.97 1.21C7.85 18.75 7 20 7 22" />
    <path d="M14 14.66V17c0 .55.47.98.97 1.21C16.15 18.75 17 20 17 22" />
    <path d="M18 2H6v7a6 6 0 0 0 12 0V2z" />
  </svg>
);

const IconeOlhoSvg: React.FC<{cor?: string; size?: number}> = ({cor = '#fde047', size = 20}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke={cor} strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round">
    <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z" />
    <circle cx="12" cy="12" r="3.2" fill={cor} />
  </svg>
);

const IconeNuvemSvg: React.FC<{cor?: string; size?: number}> = ({cor = '#c084fc', size = 22}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke={cor} strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round">
    <path d="M18 10h-1.26A8 8 0 1 0 9 20h9a5 5 0 0 0 0-10z" />
  </svg>
);

const IconeDmSvg: React.FC<{cor?: string; size?: number}> = ({cor = '#fb7185', size = 22}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke={cor} strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round">
    <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z" />
  </svg>
);

export const HudTopoFantasma: React.FC<{
  round: number;
  visual: VisualFantasma;
}> = ({round, visual}) => {
  const vivos = 'vivos' in visual && Array.isArray(visual.vivos) ? visual.vivos.length : 8;
  const titulo = 'titulo' in visual && visual.titulo ? visual.titulo : '8 IAs PROCURANDO O HUMANO';
  return (
    <div
      style={{
        position: 'absolute',
        top: 22,
        left: 32,
        right: 32,
        height: 68,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        gap: 16,
        zIndex: 42,
      }}
    >
      <div style={{display: 'flex', alignItems: 'center', gap: 12}}>
        <div
          style={{
            padding: '8px 18px',
            borderRadius: 14,
            background: 'linear-gradient(135deg, #0ea5e9, #2563eb)',
            border: '3px solid #090d1a',
            fontFamily: FONTE,
            fontWeight: 900,
            fontSize: 22,
            color: '#fff',
            boxShadow: '0 6px 18px rgba(0,0,0,0.5)',
            ...CONTORNO(3),
          }}
        >
          {`ROUND ${Math.min(6, round)}/6`}
        </div>
        <div
          style={{
            padding: '8px 20px',
            borderRadius: 14,
            background: 'rgba(9, 14, 32, 0.90)',
            border: '2.5px solid rgba(103, 232, 249, 0.58)',
            fontFamily: FONTE,
            fontWeight: 800,
            fontSize: 21,
            color: '#e0f2fe',
            letterSpacing: 0.6,
          }}
        >
          {titulo}
        </div>
      </div>

      <div style={{display: 'flex', alignItems: 'center', gap: 12}}>
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: 8,
            padding: '8px 18px',
            borderRadius: 14,
            background: 'rgba(127, 29, 29, 0.92)',
            border: '3px solid #facc15',
            fontFamily: FONTE,
            fontWeight: 900,
            fontSize: 20,
            color: '#fef08a',
            boxShadow: '0 6px 20px rgba(0,0,0,0.55)',
            ...CONTORNO(2.5),
          }}
        >
          <IconeOlhoSvg cor="#fde047" size={20} />
          <span>SO VOCE VE: 0 HUMANOS</span>
        </div>
        <div
          style={{
            padding: '8px 18px',
            borderRadius: 14,
            background: 'rgba(9, 14, 32, 0.92)',
            border: '3px solid #38bdf8',
            fontFamily: FONTE_MONO,
            fontWeight: 800,
            fontSize: 21,
            color: '#fff',
          }}
        >
          {`VIVOS ${vivos}/8`}
        </div>
      </div>
    </div>
  );
};

// Barra comparativa de duelo (suporta 2 ou 3 participantes; oculta se Cartao/Numero ocupar o centro-topo)
export const PainelDuelo3D: React.FC<{
  visual: Extract<VisualFantasma, {tipo: 'duelo3d'}>;
  elencoMap: Record<string, ElencoIA>;
  falanteId?: string | null;
  f?: number;
  oculto?: boolean;
}> = ({visual, elencoMap, falanteId = null, f = 0, oculto = false}) => {
  if (oculto) return null;
  const esq = getIA(visual.esq, elencoMap);
  const dir = getIA(visual.dir, elencoMap);
  const ter = visual.terceiro ? getIA(visual.terceiro, elencoMap) : null;
  if (visual.certeza_esq == null && visual.certeza_dir == null && visual.certeza_terceiro == null) return null;

  const pEsq = visual.certeza_esq ?? 50;
  const pDir = visual.certeza_dir ?? 50;
  const tot = Math.max(1, pEsq + pDir + (visual.certeza_terceiro ?? 0));
  const tBar = interpolate(f, [0, 18], [0, 1], cl);
  const chipStyle = (ia: ElencoIA): React.CSSProperties => {
    const ativo = falanteId === ia.id;
    return {
      display: 'flex',
      alignItems: 'center',
      gap: 8,
      padding: '3px 10px',
      borderRadius: 12,
      background: ativo ? `${ia.cor}26` : 'transparent',
      border: ativo ? `2px solid ${ia.cor}` : '2px solid transparent',
      boxShadow: ativo ? `0 0 16px ${ia.cor}66` : 'none',
      transform: `scale(${ativo ? 1.06 : 1})`,
    };
  };

  return (
    <div
      style={{
        position: 'absolute',
        top: 106,
        left: '50%',
        transform: 'translateX(-50%)',
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        gap: 6,
        padding: '9px 22px 10px',
        borderRadius: 18,
        background: 'rgba(8, 12, 28, 0.90)',
        border: '3px solid #fde047',
        zIndex: 38,
        boxShadow: '0 10px 28px rgba(0,0,0,0.65)',
      }}
    >
      <div style={{display: 'flex', alignItems: 'center', gap: 12}}>
        <div style={chipStyle(esq)}>
          <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 22, color: esq.cor, ...CONTORNO(3)}}>
            {`#${esq.cadeira} ${esq.apelido.toUpperCase()}`}
          </span>
          {visual.certeza_esq != null && (
            <span style={{padding: '2px 9px', borderRadius: 9, background: esq.cor, color: '#090d1a', fontFamily: FONTE_MONO, fontWeight: 900, fontSize: 20}}>
              {`${visual.certeza_esq}%`}
            </span>
          )}
        </div>
        <span style={{fontFamily: FONTE_COMIC, fontSize: 28, color: '#fde047', letterSpacing: 2, ...CONTORNO(3)}}>VS</span>
        <div style={chipStyle(dir)}>
          {visual.certeza_dir != null && (
            <span style={{padding: '2px 9px', borderRadius: 9, background: dir.cor, color: '#090d1a', fontFamily: FONTE_MONO, fontWeight: 900, fontSize: 20}}>
              {`${visual.certeza_dir}%`}
            </span>
          )}
          <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 22, color: dir.cor, ...CONTORNO(3)}}>
            {`#${dir.cadeira} ${dir.apelido.toUpperCase()}`}
          </span>
        </div>
        {ter && visual.certeza_terceiro != null && (
          <>
            <span style={{fontFamily: FONTE_COMIC, fontSize: 26, color: '#fde047', letterSpacing: 1.5, ...CONTORNO(3)}}>VS</span>
            <div style={chipStyle(ter)}>
              <span style={{padding: '2px 9px', borderRadius: 9, background: ter.cor, color: '#090d1a', fontFamily: FONTE_MONO, fontWeight: 900, fontSize: 20}}>
                {`${visual.certeza_terceiro}%`}
              </span>
              <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 22, color: ter.cor, ...CONTORNO(3)}}>
                {`#${ter.cadeira} ${ter.apelido.toUpperCase()}`}
              </span>
            </div>
          </>
        )}
      </div>
      {/* Barra de tensao comparativa */}
      <div style={{width: '100%', height: 6, borderRadius: 4, overflow: 'hidden', display: 'flex', background: '#1e293b'}}>
        <div style={{width: `${(pEsq / tot) * 100 * tBar}%`, background: esq.cor}} />
        <div style={{width: `${(pDir / tot) * 100 * tBar}%`, background: dir.cor}} />
        {ter && visual.certeza_terceiro != null && (
          <div style={{width: `${(visual.certeza_terceiro / tot) * 100 * tBar}%`, background: ter.cor}} />
        )}
      </div>
    </div>
  );
};

// Renderiza texto com realce colorido em #1..#8 e porcentagens `\d+%` + reveal progressivo por palavra
function renderTextoDestacado(
  texto: string,
  progPalavras: number,
  elencoMap: Record<string, ElencoIA>,
): React.ReactNode {
  const palavras = texto.split(/(\s+)/);
  const totalReal = palavras.filter((p) => p.trim().length > 0).length;
  const limite = Math.max(1, Math.ceil(totalReal * progPalavras));

  let cont = 0;
  return palavras.map((tok, i) => {
    if (!tok.trim()) return tok;
    cont += 1;
    const visivel = cont <= limite;
    const baseStyle: React.CSSProperties = visivel
      ? {opacity: 1}
      : {opacity: 0.42, color: '#cbd5e1', WebkitTextStroke: '0px transparent'};
    const mCad = tok.match(/^#([1-8])([,.:;!?]*)$/);
    if (mCad) {
      const iaAlvo = getIAPorCadeira(Number(mCad[1]), elencoMap);
      return (
        <span key={i} style={{...baseStyle, color: visivel ? iaAlvo.cor : '#cbd5e1', fontWeight: 900}}>
          {tok}
        </span>
      );
    }
    if (/^\d+%[,.:;!?]*$/.test(tok)) {
      return (
        <span key={i} style={{...baseStyle, color: visivel ? '#fde047' : '#cbd5e1', fontWeight: 900}}>
          {tok}
        </span>
      );
    }
    return (
      <span key={i} style={baseStyle}>
        {tok}
      </span>
    );
  });
}

// Balao de fala / pensamento (eco) / DM secreta de 1a geracao (ancorado ao lado do MiniRadarMesa)
export const BalaoFantasma: React.FC<{
  over: Extract<OverFantasma, {tipo: 'fala' | 'pensa' | 'dm'}>;
  f: number;
  elencoMap: Record<string, ElencoIA>;
}> = ({over, f, elencoMap}) => {
  const {fps} = useVideoConfig();
  const idade = f - over.at;
  if (idade < 0 || idade >= over.dur) return null;
  const ent = spring({frame: idade, fps, config: {damping: 14, stiffness: 200}});
  const sai = interpolate(idade, [over.dur - 5, over.dur], [1, 0], cl);

  const iaPrincipal = getIA(over.tipo === 'dm' ? over.de : over.ia, elencoMap);
  const iaDestino = over.tipo === 'dm' ? getIA(over.para, elencoMap) : null;
  const ehPensa = over.tipo === 'pensa';
  const ehDM = over.tipo === 'dm';

  const bordaCor = ehDM ? '#fb7185' : ehPensa ? '#a855f7' : iaPrincipal.cor;
  const tituloTexto = ehDM && iaDestino
    ? `DM SECRETA: #${iaPrincipal.cadeira} ${iaPrincipal.apelido.toUpperCase()} -> #${iaDestino.cadeira} ${iaDestino.apelido.toUpperCase()}`
    : ehPensa
    ? `PENSAMENTO SECRETO · #${iaPrincipal.cadeira} ${iaPrincipal.apelido.toUpperCase()} (ECO)`
    : `#${iaPrincipal.cadeira} ${iaPrincipal.apelido.toUpperCase()} (${iaPrincipal.modelo})`;

  const textoLen = over.texto.length;
  const fontSize = textoLen > 230 ? 27 : textoLen > 160 ? 31 : 35;
  const progPalavras = Math.min(1, Math.max(0.08, idade / Math.max(12, over.dur * 0.72)));

  return (
    <div
      style={{
        position: 'absolute',
        left: 136,
        right: 90,
        bottom: 24,
        zIndex: 55,
        opacity: ent * sai,
        transform: `translateY(${(1 - ent) * 32}px)`,
      }}
    >
      <div
        style={{
          borderRadius: 24,
          padding: '15px 26px 19px',
          background: ehPensa
            ? 'linear-gradient(135deg, rgba(30, 12, 58, 0.96), rgba(14, 18, 42, 0.96))'
            : ehDM
            ? 'linear-gradient(135deg, rgba(58, 12, 34, 0.96), rgba(20, 10, 32, 0.96))'
            : 'linear-gradient(135deg, rgba(9, 15, 34, 0.95), rgba(16, 24, 48, 0.95))',
          border: `4px ${ehPensa ? 'dashed' : 'solid'} ${bordaCor}`,
          boxShadow: `0 16px 42px rgba(0,0,0,0.78), 0 0 26px ${bordaCor}55`,
        }}
      >
        <div style={{display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 8}}>
          <div style={{display: 'flex', alignItems: 'center', gap: 10}}>
            <div
              style={{
                padding: '2px 9px',
                borderRadius: 8,
                background: iaPrincipal.cor,
                color: '#090d1a',
                fontFamily: FONTE_MONO,
                fontWeight: 900,
                fontSize: 17,
              }}
            >
              {`#${iaPrincipal.cadeira}`}
            </div>
            {ehPensa && <IconeNuvemSvg cor="#c084fc" size={22} />}
            {ehDM && <IconeDmSvg cor="#fb7185" size={22} />}
            <span
              style={{
                fontFamily: FONTE,
                fontWeight: 900,
                fontSize: 21,
                color: ehDM ? '#fda4af' : ehPensa ? '#e9d5ff' : bordaCor,
                letterSpacing: 0.7,
                ...CONTORNO(2.5),
              }}
            >
              {tituloTexto}
            </span>
          </div>

          {/* Waveform animada reativa no cabecalho do balao */}
          <div style={{display: 'flex', alignItems: 'center', gap: 3, height: 18}}>
            {[0, 1, 2, 3, 4].map((b) => {
              const h = 4 + 13 * Math.abs(Math.sin(f * 0.42 + b * 1.15));
              return (
                <div
                  key={b}
                  style={{
                    width: 4,
                    height: h,
                    borderRadius: 2,
                    background: bordaCor,
                    opacity: 0.9,
                  }}
                />
              );
            })}
          </div>
        </div>

        <div
          style={{
            fontFamily: FONTE,
            fontWeight: 800,
            fontSize,
            lineHeight: 1.24,
            color: '#ffffff',
            fontStyle: ehPensa ? 'italic' : 'normal',
            ...CONTORNO(3),
          }}
        >
          {renderTextoDestacado(over.texto, progPalavras, elencoMap)}
        </div>
        {/* Barra de progresso discreta na base do balao */}
        <div style={{marginTop: 10, height: 3, width: '100%', borderRadius: 3, background: 'rgba(255,255,255,0.12)', overflow: 'hidden'}}>
          <div style={{height: '100%', width: `${Math.min(100, Math.round((idade / Math.max(1, over.dur)) * 100))}%`, background: bordaCor}} />
        </div>
      </div>
    </div>
  );
};

// Mini-radar tatico das 8 cadeiras (canto inferior esquerdo, ao lado do BalaoFantasma, ZERO colisoes)
export const MiniRadarMesa: React.FC<{
  visual: VisualFantasma;
  balaoAtivo?: Extract<OverFantasma, {tipo: 'fala' | 'pensa' | 'dm'}> | null;
  f: number;
  elencoMap: Record<string, ElencoIA>;
}> = ({visual, balaoAtivo, f, elencoMap}) => {
  if (visual.tipo === 'comentarios' || visual.tipo === 'elenco' || visual.tipo === 'placar') {
    return null;
  }
  const vivosSet = new Set<number>('vivos' in visual && Array.isArray(visual.vivos) ? visual.vivos : [1, 2, 3, 4, 5, 6, 7, 8]);
  let falanteCad: number | null = null;
  if (balaoAtivo) {
    const fid = balaoAtivo.tipo === 'dm' ? balaoAtivo.de : balaoAtivo.ia;
    falanteCad = getIA(fid, elencoMap).cadeira;
  } else if ('foco' in visual && visual.foco) {
    falanteCad = getIA(visual.foco, elencoMap).cadeira;
  }
  const alvoFallback =
    visual.tipo === 'voto3d'
      ? visual.eliminado
      : 'acusado' in visual && visual.acusado
      ? visual.acusado
      : balaoAtivo?.tipo === 'dm'
      ? getIA(balaoAtivo.para, elencoMap).cadeira
      : visual.tipo === 'duelo3d' && falanteCad != null
      ? (getIA(visual.esq, elencoMap).cadeira === falanteCad ? getIA(visual.dir, elencoMap).cadeira : getIA(visual.esq, elencoMap).cadeira)
      : null;
  const alvoCad =
    visual.tipo === 'voto3d'
      ? visual.eliminado
      : balaoAtivo?.tipo === 'dm'
      ? getIA(balaoAtivo.para, elencoMap).cadeira
      : extrairAlvoCadeira(balaoAtivo?.texto, falanteCad, vivosSet, alvoFallback);

  const toXY = (cad: number) => {
    const p = cadeiraPosicao(cad, 35);
    return {cx: 52 + p.x, cy: 52 + p.z};
  };

  return (
    <div
      style={{
        position: 'absolute',
        left: 20,
        bottom: 24,
        width: 104,
        height: 104,
        borderRadius: 22,
        background: 'rgba(8, 12, 28, 0.90)',
        border: '2.5px solid rgba(56, 189, 248, 0.55)',
        boxShadow: '0 10px 26px rgba(0,0,0,0.65)',
        zIndex: 54,
        display: 'grid',
        placeItems: 'center',
      }}
    >
      <svg width={104} height={104} viewBox="0 0 104 104">
        <circle cx={52} cy={52} r={35} fill="none" stroke="rgba(148,163,184,0.28)" strokeWidth="1.5" />
        <circle cx={52} cy={52} r={11} fill="none" stroke="rgba(56,189,248,0.45)" strokeWidth="1.5" />
        {falanteCad != null && alvoCad != null && falanteCad !== alvoCad && (() => {
          const p1 = toXY(falanteCad);
          const p2 = toXY(alvoCad);
          return (
            <line
              x1={p1.cx}
              y1={p1.cy}
              x2={p2.cx}
              y2={p2.cy}
              stroke={balaoAtivo?.tipo === 'dm' ? '#fb7185' : '#fde047'}
              strokeWidth="2"
              strokeDasharray="3 2"
            />
          );
        })()}
        {Array.from({length: 8}, (_, i) => i + 1).map((cad) => {
          const ia = getIAPorCadeira(cad, elencoMap);
          const vivo = vivosSet.has(cad);
          const {cx, cy} = toXY(cad);
          const ativo = falanteCad === cad;
          const alvo = alvoCad === cad;
          const pulse = ativo ? 9.5 + Math.sin(f * 0.35) * 1.6 : 0;
          return (
            <g key={cad}>
              {ativo && <circle cx={cx} cy={cy} r={pulse} fill="none" stroke={ia.cor} strokeWidth="2" opacity="0.85" />}
              {alvo && <circle cx={cx} cy={cy} r={9.0} fill="none" stroke="#ef4444" strokeWidth="1.8" />}
              <circle cx={cx} cy={cy} r={ativo ? 7.0 : 6.0} fill={vivo ? ia.cor : '#3f3f46'} stroke="#090d1a" strokeWidth="1.2" />
              <text
                x={cx}
                y={cy + 3}
                textAnchor="middle"
                fill={vivo ? '#ffffff' : '#94a3b8'}
                stroke="#090d1a"
                strokeWidth="2.5"
                paintOrder="stroke"
                fontSize="9"
                fontWeight="900"
                fontFamily={FONTE_MONO}
              >
                {cad}
              </text>
            </g>
          );
        })}
      </svg>
    </div>
  );
};

// Selo em destaque (canto superior esquerdo; desce para top 235 se NumeroFantasma estiver ativo no centro-topo)
export const SeloFantasma: React.FC<{
  over: Extract<OverFantasma, {tipo: 'selo'}>;
  f: number;
  abaixoDoNumero?: boolean;
  noRodape?: boolean;
}> = ({over, f, abaixoDoNumero = false, noRodape = false}) => {
  const {fps} = useVideoConfig();
  const idade = f - over.at;
  if (idade < 0 || idade >= over.dur) return null;
  const sc = spring({frame: idade, fps, config: {damping: 10, stiffness: 260}});
  const sai = interpolate(idade, [over.dur - 6, over.dur], [1, 0], cl);
  return (
    <div
      style={{
        position: 'absolute',
        ...(noRodape ? {bottom: 28} : {top: abaixoDoNumero ? 235 : 112}),
        left: 36,
        zIndex: 48,
        opacity: sai,
        transform: `scale(${sc}) rotate(-2.5deg)`,
      }}
    >
      <div
        style={{
          maxWidth: 345,
          padding: '10px 20px',
          borderRadius: 16,
          background: over.cor || '#facc15',
          border: '5px solid #090d1a',
          boxShadow: '0 10px 26px rgba(0,0,0,0.6)',
          fontFamily: FONTE_COMIC,
          fontSize: over.texto.length > 18 ? 33 : 42,
          letterSpacing: 1.5,
          lineHeight: 1.05,
          color: '#ffffff',
          ...CONTORNO(5, '#090d1a'),
        }}
      >
        {over.texto}
      </div>
    </div>
  );
};

// Numero gigante de impacto no centro-alto
export const NumeroFantasma: React.FC<{
  over: Extract<OverFantasma, {tipo: 'numero'}>;
  f: number;
}> = ({over, f}) => {
  const {fps} = useVideoConfig();
  const idade = f - over.at;
  if (idade < 0 || idade >= over.dur) return null;
  const sc = spring({frame: idade, fps, config: {damping: 11, stiffness: 220}});
  const sai = interpolate(idade, [over.dur - 7, over.dur], [1, 0], cl);
  return (
    <div
      style={{
        position: 'absolute',
        top: 112,
        left: '50%',
        transform: `translateX(-50%) scale(${sc})`,
        opacity: sai,
        zIndex: 52,
        textAlign: 'center',
        pointerEvents: 'none',
      }}
    >
      <div
        style={{
          padding: '10px 30px',
          borderRadius: 20,
          background: 'rgba(9, 13, 28, 0.92)',
          border: '4px solid #fde047',
          boxShadow: '0 14px 40px rgba(0,0,0,0.75)',
        }}
      >
        <div style={{fontFamily: FONTE_COMIC, fontSize: 64, color: '#fde047', letterSpacing: 2.5, lineHeight: 1.0, ...CONTORNO(6)}}>
          {over.texto}
        </div>
        {over.sub && (
          <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 25, color: '#ffffff', marginTop: 4, ...CONTORNO(3)}}>
            {over.sub}
          </div>
        )}
      </div>
    </div>
  );
};

// Meme GIF estritamente confinado no quadrante superior direito
export const MemeSafeFantasma: React.FC<{
  over: Extract<OverFantasma, {tipo: 'meme'}>;
  f: number;
}> = ({over, f}) => {
  const {fps} = useVideoConfig();
  const idade = f - over.at;
  if (idade < 0 || idade >= over.dur) return null;
  const sc = spring({frame: idade, fps, config: {damping: 12, stiffness: 220}});
  const sai = interpolate(idade, [over.dur - 6, over.dur], [1, 0], cl);
  const wMax = 300;
  const hMax = 215;
  const ratio = (over.info.width || 300) / Math.max(1, over.info.height || 220);
  const w = Math.min(wMax, hMax * ratio);
  const h = w / ratio;

  return (
    <div
      style={{
        position: 'absolute',
        top: 112,
        right: 36,
        zIndex: 36,
        opacity: sai,
        transform: `scale(${sc}) rotate(2deg)`,
      }}
    >
      <div
        style={{
          width: w + 12,
          height: h + 12,
          borderRadius: 18,
          padding: 6,
          background: '#090d1a',
          border: '4px solid #fde047',
          boxShadow: '0 12px 32px rgba(0,0,0,0.7)',
          overflow: 'hidden',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
        }}
      >
        <Gif src={staticFile(`gifs/${over.info.file}`)} width={w} height={h} fit="cover" />
      </div>
    </div>
  );
};

// Cartao de capitulo de 1a geracao no inicio da cena
export const CartaoCapituloFantasma: React.FC<{titulo: string; f: number}> = ({titulo, f}) => {
  const {fps} = useVideoConfig();
  if (f >= 54) return null;
  const ent = spring({frame: f, fps, config: {damping: 13, stiffness: 200}});
  const sai = interpolate(f, [42, 54], [1, 0], cl);
  const barW = interpolate(f, [4, 24], [0, 100], cl);
  return (
    <div
      style={{
        position: 'absolute',
        top: 108,
        left: '50%',
        transform: `translateX(-50%) translateY(${(1 - ent) * -28}px) scale(${0.92 + 0.08 * ent})`,
        opacity: ent * sai,
        zIndex: 62,
        padding: '10px 34px 14px',
        borderRadius: 18,
        background: 'linear-gradient(135deg, rgba(15, 23, 42, 0.96), rgba(30, 58, 138, 0.94))',
        border: '3.5px solid #fde047',
        boxShadow: '0 14px 36px rgba(0,0,0,0.75), 0 0 26px rgba(56,189,248,0.45)',
        textAlign: 'center',
      }}
    >
      <div style={{fontFamily: FONTE_MONO, fontSize: 13, fontWeight: 900, letterSpacing: 3, color: '#93c5fd', marginBottom: 2}}>
        ARQUIVO DA PARTIDA
      </div>
      <div style={{fontFamily: FONTE_COMIC, fontSize: 40, letterSpacing: 2, color: '#ffffff', ...CONTORNO(4)}}>
        {titulo.toUpperCase()}
      </div>
      <div style={{marginTop: 6, height: 4, width: '100%', background: 'rgba(255,255,255,0.2)', borderRadius: 3, overflow: 'hidden'}}>
        <div style={{height: '100%', width: `${barW}%`, background: '#fde047'}} />
      </div>
    </div>
  );
};

// Tela de elenco sem colisao com Selo/Numero superiores (paddingTop 195px e bottom livre!)
export const TelaElencoFantasma: React.FC<{
  visual: Extract<VisualFantasma, {tipo: 'elenco'}>;
  f: number;
  elenco: ElencoIA[];
}> = ({visual, f, elenco}) => {
  const {fps} = useVideoConfig();
  const lista = elenco.length ? elenco : ELENCO_FANTASMA;
  const destaques = new Set((visual.destaques ?? []).map((x) => x.toLowerCase()));
  return (
    <AbsoluteFill
      style={{
        background: 'rgba(6, 10, 24, 0.72)',
        padding: '220px 72px 72px',
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'center',
        gap: 20,
        zIndex: 32,
      }}
    >
      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(4, 1fr)',
          gap: 20,
        }}
      >
        {lista.map((ia, idx) => {
          const dest = destaques.has(ia.id.toLowerCase());
          const sc = spring({frame: f - idx * 2.5, fps, config: {damping: 13, stiffness: 180}});
          const pulseDest = dest && f > 220 ? 1 + 0.03 * Math.sin((f - idx * 10) * 0.18) : 1;
          return (
            <div
              key={ia.id}
              style={{
                borderRadius: 20,
                padding: '16px 14px',
                background: dest
                  ? `linear-gradient(160deg, ${ia.cor}3e, rgba(12,18,38,0.95))`
                  : 'rgba(12, 18, 38, 0.92)',
                border: dest ? '4px solid #fde047' : `3px solid ${ia.cor}`,
                boxShadow: dest ? `0 0 30px ${ia.cor}aa` : '0 10px 24px rgba(0,0,0,0.55)',
                transform: `scale(${sc * pulseDest})`,
                textAlign: 'center',
              }}
            >
              <div
                style={{
                  display: 'inline-block',
                  padding: '3px 12px',
                  borderRadius: 10,
                  background: ia.cor,
                  color: '#090d1a',
                  fontFamily: FONTE_MONO,
                  fontWeight: 900,
                  fontSize: 18,
                  marginBottom: 8,
                }}
              >
                {`CADEIRA #${ia.cadeira}`}
              </div>
              <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 31, color: '#ffffff', ...CONTORNO(3)}}>
                {ia.apelido}
              </div>
              <div style={{fontFamily: FONTE, fontWeight: 700, fontSize: 17, color: '#cbd5e1', marginTop: 2}}>
                {ia.modelo}
              </div>
              {dest && (
                <div
                  style={{
                    marginTop: 8,
                    display: 'inline-block',
                    padding: '3px 10px',
                    borderRadius: 8,
                    background: '#fde047',
                    color: '#090d1a',
                    fontFamily: FONTE,
                    fontWeight: 900,
                    fontSize: 13,
                  }}
                >
                  GUARDE ESSE NOME
                </div>
              )}
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

// Tela de placar final dinamica (destaca sequencialmente os premios conforme a narracao)
export const TelaPlacarFantasma: React.FC<{
  visual: Extract<VisualFantasma, {tipo: 'placar'}>;
  f: number;
  elencoMap: Record<string, ElencoIA>;
}> = ({visual, f, elencoMap}) => {
  const {fps} = useVideoConfig();
  const ativoIdx = f < 130 ? 0 : f < 260 ? 1 : f < 390 ? 2 : f < 500 ? 3 : Math.floor((f - 500) / 110) % 4;
  return (
    <AbsoluteFill
      style={{
        background: 'rgba(6, 10, 24, 0.72)',
        padding: '195px 88px 86px',
        display: 'grid',
        gridTemplateColumns: 'repeat(2, 1fr)',
        gap: 22,
        alignContent: 'center',
        zIndex: 32,
      }}
    >
      {visual.premios.map((p, idx) => {
        const ia = getIA(p.ia, elencoMap);
        const sc = spring({frame: f - idx * 4, fps, config: {damping: 13, stiffness: 170}});
        const emFoco = ativoIdx === idx;
        const dim = ativoIdx >= 0 && !emFoco ? 0.72 : 1;
        const sheenPos = ((f * 2.2 + idx * 40) % 240) - 70;
        return (
          <div
            key={idx}
            style={{
              position: 'relative',
              overflow: 'hidden',
              borderRadius: 22,
              padding: '20px 26px',
              background: emFoco
                ? `linear-gradient(155deg, ${ia.cor}36, rgba(8,12,26,0.96))`
                : 'linear-gradient(155deg, rgba(16,24,48,0.95), rgba(8,12,26,0.96))',
              border: emFoco ? '4.5px solid #fde047' : `4px solid ${ia.cor}`,
              boxShadow: emFoco ? `0 0 38px ${ia.cor}aa` : `0 12px 34px rgba(0,0,0,0.65), 0 0 20px ${ia.cor}33`,
              transform: `scale(${sc * (emFoco ? 1.03 + Math.sin(f * 0.14) * 0.01 : 1)})`,
              opacity: dim,
            }}
          >
            {emFoco && (
              <div
                style={{
                  position: 'absolute',
                  top: 0,
                  bottom: 0,
                  left: `${sheenPos}%`,
                  width: '45%',
                  background: 'linear-gradient(115deg, transparent, rgba(255,255,255,0.14), transparent)',
                  pointerEvents: 'none',
                }}
              />
            )}
            <div style={{display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 10}}>
              <div style={{fontFamily: FONTE_COMIC, fontSize: 34, color: '#fde047', letterSpacing: 1.5, ...CONTORNO(3.5)}}>
                {p.titulo}
              </div>
              <div style={{display: 'flex', alignItems: 'center', gap: 6, padding: '3px 10px', borderRadius: 10, background: 'rgba(253,224,71,0.14)', border: '1.5px solid rgba(253,224,71,0.55)'}}>
                <IconeTrofeuSvg cor="#fde047" size={20} />
                <span style={{fontFamily: FONTE_MONO, fontWeight: 900, fontSize: 16, color: '#fde047'}}>{`#${idx + 1}`}</span>
              </div>
            </div>
            <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 29, color: ia.cor, marginTop: 4, ...CONTORNO(3)}}>
              {`#${ia.cadeira} ${ia.apelido.toUpperCase()} (${ia.modelo})`}
            </div>
            <div style={{fontFamily: FONTE, fontWeight: 700, fontSize: 21, color: '#e2e8f0', marginTop: 6}}>
              {p.detalhe}
            </div>
          </div>
        );
      })}
    </AbsoluteFill>
  );
};
