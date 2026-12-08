// Overlays 2D nitidos sobre o cenario 3D: HUD de topo, Balao de Fala/Pensamento/DM,
// Selo, Numero, MemeSafe (sempre longe das legendas!) e telas Elenco / Placar.
// ZERO emojis em todo o modulo.
import React from 'react';
import {AbsoluteFill, interpolate, spring, staticFile, useVideoConfig} from 'remotion';
import {Gif} from '@remotion/gif';
import {cl, CONTORNO, ELENCO_FANTASMA, type ElencoIA, FONTE, FONTE_COMIC, FONTE_MONO, getIA, type OverFantasma, type VisualFantasma} from './tipos';

const IconeOlhoSvg: React.FC<{cor?: string; size?: number}> = ({cor = '#fde047', size = 20}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke={cor} strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round">
    <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z" />
    <circle cx="12" cy="12" r="3.2" fill={cor} />
  </svg>
);

const IconeNuvemSvg: React.FC<{cor?: string; size?: number}> = ({cor = '#38bdf8', size = 22}) => (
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
  const titulo =
    'titulo' in visual && visual.titulo
      ? visual.titulo
      : '8 IAs PROCURANDO O HUMANO';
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
            background: 'rgba(9, 14, 32, 0.88)',
            border: '2.5px solid rgba(103, 232, 249, 0.55)',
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

// Barra lateral esquerda compacta de duelo quando visual.tipo === 'duelo3d'
export const PainelDuelo3D: React.FC<{
  visual: Extract<VisualFantasma, {tipo: 'duelo3d'}>;
  elencoMap: Record<string, ElencoIA>;
}> = ({visual, elencoMap}) => {
  const esq = getIA(visual.esq, elencoMap);
  const dir = getIA(visual.dir, elencoMap);
  if (visual.certeza_esq == null && visual.certeza_dir == null) return null;
  return (
    <div
      style={{
        position: 'absolute',
        top: 108,
        left: '50%',
        transform: 'translateX(-50%)',
        display: 'flex',
        alignItems: 'center',
        gap: 18,
        padding: '10px 24px',
        borderRadius: 18,
        background: 'rgba(8, 12, 28, 0.88)',
        border: '3px solid #fde047',
        zIndex: 38,
        boxShadow: '0 10px 28px rgba(0,0,0,0.6)',
      }}
    >
      <div style={{display: 'flex', alignItems: 'center', gap: 10}}>
        <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 24, color: esq.cor, ...CONTORNO(3)}}>
          {`#${esq.cadeira} ${esq.apelido.toUpperCase()}`}
        </span>
        {visual.certeza_esq != null && (
          <span style={{padding: '3px 10px', borderRadius: 10, background: esq.cor, color: '#090d1a', fontFamily: FONTE_MONO, fontWeight: 900, fontSize: 22}}>
            {`${visual.certeza_esq}%`}
          </span>
        )}
      </div>
      <span style={{fontFamily: FONTE_COMIC, fontSize: 30, color: '#fde047', letterSpacing: 2, ...CONTORNO(3)}}>VS</span>
      <div style={{display: 'flex', alignItems: 'center', gap: 10}}>
        {visual.certeza_dir != null && (
          <span style={{padding: '3px 10px', borderRadius: 10, background: dir.cor, color: '#090d1a', fontFamily: FONTE_MONO, fontWeight: 900, fontSize: 22}}>
            {`${visual.certeza_dir}%`}
          </span>
        )}
        <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 24, color: dir.cor, ...CONTORNO(3)}}>
          {`#${dir.cadeira} ${dir.apelido.toUpperCase()}`}
        </span>
      </div>
    </div>
  );
};

// Balao de fala / pensamento (eco) / DM secreta ancorado no rodape (zIndex 50)
export const BalaoFantasma: React.FC<{
  over: Extract<OverFantasma, {tipo: 'fala' | 'pensa' | 'dm'}>;
  f: number;
  elencoMap: Record<string, ElencoIA>;
}> = ({over, f, elencoMap}) => {
  const {fps} = useVideoConfig();
  const idade = f - over.at;
  if (idade < 0 || idade >= over.dur) return null;
  const ent = spring({frame: idade, fps, config: {damping: 14, stiffness: 200}});
  const sai = interpolate(idade, [over.dur - 6, over.dur], [1, 0], cl);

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

  return (
    <div
      style={{
        position: 'absolute',
        left: 110,
        right: 110,
        bottom: 26,
        zIndex: 55,
        opacity: ent * sai,
        transform: `translateY(${(1 - ent) * 32}px)`,
      }}
    >
      <div
        style={{
          borderRadius: 24,
          padding: '16px 28px 20px',
          background: ehPensa
            ? 'linear-gradient(135deg, rgba(30, 12, 58, 0.96), rgba(14, 18, 42, 0.96))'
            : ehDM
            ? 'linear-gradient(135deg, rgba(58, 12, 34, 0.96), rgba(20, 10, 32, 0.96))'
            : 'linear-gradient(135deg, rgba(9, 15, 34, 0.95), rgba(16, 24, 48, 0.95))',
          border: `4px solid ${bordaCor}`,
          boxShadow: `0 16px 42px rgba(0,0,0,0.75), 0 0 24px ${bordaCor}44`,
        }}
      >
        <div style={{display: 'flex', alignItems: 'center', gap: 10, marginBottom: 8}}>
          <div style={{width: 16, height: 16, borderRadius: 8, background: bordaCor}} />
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
          {over.texto}
        </div>
      </div>
    </div>
  );
};

// Selo em destaque (canto superior esquerdo, nunca bate no balao inferior)
export const SeloFantasma: React.FC<{
  over: Extract<OverFantasma, {tipo: 'selo'}>;
  f: number;
}> = ({over, f}) => {
  const {fps} = useVideoConfig();
  const idade = f - over.at;
  if (idade < 0 || idade >= over.dur) return null;
  const sc = spring({frame: idade, fps, config: {damping: 10, stiffness: 260}});
  const sai = interpolate(idade, [over.dur - 6, over.dur], [1, 0], cl);
  return (
    <div
      style={{
        position: 'absolute',
        top: 112,
        left: 36,
        zIndex: 48,
        opacity: sai,
        transform: `scale(${sc}) rotate(-2.5deg)`,
      }}
    >
      <div
        style={{
          padding: '12px 24px',
          borderRadius: 16,
          background: over.cor || '#facc15',
          border: '5px solid #090d1a',
          boxShadow: '0 10px 26px rgba(0,0,0,0.6)',
          fontFamily: FONTE_COMIC,
          fontSize: 44,
          letterSpacing: 2,
          color: '#ffffff',
          ...CONTORNO(6, '#090d1a'),
        }}
      >
        {over.texto}
      </div>
    </div>
  );
};

// Numero gigante de impacto no centro-alto (longe do balao do rodape)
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
        top: 116,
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
          background: 'rgba(9, 13, 28, 0.9)',
          border: '4px solid #fde047',
          boxShadow: '0 14px 40px rgba(0,0,0,0.72)',
        }}
      >
        <div style={{fontFamily: FONTE_COMIC, fontSize: 64, color: '#fde047', letterSpacing: 2.5, lineHeight: 1.0, ...CONTORNO(6)}}>
          {over.texto}
        </div>
        {over.sub && (
          <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 26, color: '#ffffff', marginTop: 4, ...CONTORNO(3)}}>
            {over.sub}
          </div>
        )}
      </div>
    </div>
  );
};

// Meme GIF estritamente confinado no quadrante superior direito (NUNCA tampa legendas/baloes!)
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

// Cartao de capitulo curto no inicio da cena
export const CartaoCapituloFantasma: React.FC<{titulo: string; f: number}> = ({titulo, f}) => {
  if (f >= 52) return null;
  const ent = interpolate(f, [0, 8], [0, 1], cl);
  const sai = interpolate(f, [40, 52], [1, 0], cl);
  return (
    <div
      style={{
        position: 'absolute',
        top: 108,
        left: '50%',
        transform: `translateX(-50%) translateY(${(1 - ent) * -28}px)`,
        opacity: ent * sai,
        zIndex: 62,
        padding: '10px 32px',
        borderRadius: 16,
        background: 'linear-gradient(135deg, #2563eb, #0ea5e9)',
        border: '4px solid #ffffff',
        boxShadow: '0 10px 30px rgba(0,0,0,0.65)',
        fontFamily: FONTE,
        fontWeight: 900,
        fontSize: 32,
        color: '#ffffff',
        ...CONTORNO(3.5),
      }}
    >
      {titulo}
    </div>
  );
};

// Tela de elenco (8 cadeiras com destaques) sobre o 3D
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
        background: 'rgba(6, 10, 24, 0.78)',
        padding: '112px 72px 210px',
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'center',
        gap: 24,
        zIndex: 32,
      }}
    >
      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(4, 1fr)',
          gap: 22,
        }}
      >
        {lista.map((ia, idx) => {
          const dest = destaques.has(ia.id.toLowerCase());
          const sc = spring({frame: f - idx * 2.5, fps, config: {damping: 13, stiffness: 180}});
          return (
            <div
              key={ia.id}
              style={{
                borderRadius: 20,
                padding: '18px 16px',
                background: dest
                  ? `linear-gradient(160deg, ${ia.cor}3a, rgba(12,18,38,0.95))`
                  : 'rgba(12, 18, 38, 0.92)',
                border: dest ? '4px solid #fde047' : `3px solid ${ia.cor}`,
                boxShadow: dest ? `0 0 28px ${ia.cor}99` : '0 10px 24px rgba(0,0,0,0.55)',
                transform: `scale(${sc})`,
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
              <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 32, color: '#ffffff', ...CONTORNO(3)}}>
                {ia.apelido}
              </div>
              <div style={{fontFamily: FONTE, fontWeight: 700, fontSize: 18, color: '#cbd5e1', marginTop: 2}}>
                {ia.modelo}
              </div>
              {dest && (
                <div
                  style={{
                    marginTop: 10,
                    display: 'inline-block',
                    padding: '3px 10px',
                    borderRadius: 8,
                    background: '#fde047',
                    color: '#090d1a',
                    fontFamily: FONTE,
                    fontWeight: 900,
                    fontSize: 14,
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

// Tela de placar final da paranoia
export const TelaPlacarFantasma: React.FC<{
  visual: Extract<VisualFantasma, {tipo: 'placar'}>;
  f: number;
  elencoMap: Record<string, ElencoIA>;
}> = ({visual, f, elencoMap}) => {
  const {fps} = useVideoConfig();
  return (
    <AbsoluteFill
      style={{
        background: 'rgba(6, 10, 24, 0.78)',
        padding: '118px 90px 220px',
        display: 'grid',
        gridTemplateColumns: 'repeat(2, 1fr)',
        gap: 24,
        alignContent: 'center',
        zIndex: 32,
      }}
    >
      {visual.premios.map((p, idx) => {
        const ia = getIA(p.ia, elencoMap);
        const sc = spring({frame: f - idx * 4, fps, config: {damping: 13, stiffness: 170}});
        return (
          <div
            key={idx}
            style={{
              borderRadius: 22,
              padding: '22px 26px',
              background: 'linear-gradient(155deg, rgba(16,24,48,0.95), rgba(8,12,26,0.96))',
              border: `4px solid ${ia.cor}`,
              boxShadow: `0 12px 34px rgba(0,0,0,0.65), 0 0 24px ${ia.cor}44`,
              transform: `scale(${sc})`,
            }}
          >
            <div style={{fontFamily: FONTE_COMIC, fontSize: 34, color: '#fde047', letterSpacing: 1.5, ...CONTORNO(3.5)}}>
              {p.titulo}
            </div>
            <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 30, color: ia.cor, marginTop: 4, ...CONTORNO(3)}}>
              {`#${ia.cadeira} ${ia.apelido.toUpperCase()} (${ia.modelo})`}
            </div>
            <div style={{fontFamily: FONTE, fontWeight: 700, fontSize: 22, color: '#e2e8f0', marginTop: 8}}>
              {p.detalhe}
            </div>
          </div>
        );
      })}
    </AbsoluteFill>
  );
};
