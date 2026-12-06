// Cenarios 6, 7 e 8: Telas cheias do Paredao das IAs (Elenco, Comentarios / Encerramento e Premios).
// - Elenco: grade das 9 IAs com brilho animado nos destaques (luna, deepseek, hydrogen).
// - Comentarios: reaproveita AU2Comentarios na abertura e exibe duelo LUNA x DEEPSEEK no encerramento.
// - Premios: linhas da premiacao da Temporada 1 deixando Z3-D livre para Numero, Selo e MemeSafe.
// ZERO emojis.
import React from 'react';
import {AbsoluteFill, interpolate, spring, useVideoConfig} from 'remotion';
import {AU2Comentarios} from '../amongus3/Comentarios';
import {AvatarParedao, CabecaIA, IconeCoroa, IconeOlho, IconeTrofeu} from './AvataresParedao';
import {
  cl,
  CONTORNO,
  ELENCO_PADRAO,
  ElencoIA,
  FONTE,
  FONTE_MONO,
  getIA,
  PAINEL,
  type VisualComentarios,
  type VisualElenco,
  type VisualPremios,
} from './tipos';

// ---------- 1. ELENCO (b2_regras) ----------
export const TelaElenco: React.FC<{
  visual: VisualElenco;
  f: number;
  dur: number;
  elenco: ElencoIA[];
  elencoMap: Record<string, ElencoIA>;
}> = ({visual, f, elenco, elencoMap}) => {
  const {fps} = useVideoConfig();
  const lista = elenco.length ? elenco : ELENCO_PADRAO;
  const destaques = new Set((visual.destaques ?? []).map((x) => x.toLowerCase()));
  const pulso = 0.55 + 0.45 * Math.sin(f / 6);

  const linha1 = lista.slice(0, 5);
  const linha2 = lista.slice(5, 9);

  const renderCard = (ia: ElencoIA, idx: number) => {
    const dest = destaques.has(ia.id.toLowerCase());
    const ent = spring({frame: f - 3 - idx * 2.5, fps, config: {damping: 12, stiffness: 170}});
    const floatY = Math.sin((f + idx * 14) / 14) * (dest ? 5 : 2.5);
    return (
      <div
        key={ia.id}
        style={{
          position: 'relative',
          width: 332,
          height: 256,
          borderRadius: 20,
          padding: '14px 12px 12px',
          boxSizing: 'border-box',
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          justifyContent: 'space-between',
          background: dest
            ? `linear-gradient(180deg, ${ia.cor}36, rgba(12,18,38,0.96))`
            : 'linear-gradient(180deg, rgba(20,28,50,0.88), rgba(20,8,34,0.94))',
          border: dest ? `4.5px solid #fde047` : `2.5px solid ${ia.cor}99`,
          boxShadow: dest
            ? `0 0 ${26 + pulso * 22}px ${ia.cor}bb, 0 0 18px rgba(253,224,71,0.55)`
            : '0 10px 26px rgba(0,0,0,0.5)',
          transform: `scale(${ent * (dest ? 1.04 : 1)}) translateY(${floatY}px)`,
        }}
      >
        {dest ? (
          <div
            style={{
              position: 'absolute',
              top: -16,
              display: 'inline-flex',
              alignItems: 'center',
              gap: 6,
              background: '#fde047',
              color: '#090d1a',
              border: '3px solid #090d1a',
              borderRadius: 9,
              padding: '2px 12px',
              fontFamily: FONTE,
              fontWeight: 900,
              fontSize: 13,
              letterSpacing: 1.2,
              boxShadow: '0 4px 14px rgba(253,224,71,0.45)',
            }}
          >
            <IconeOlho size={15} cor="#090d1a" />
            <span>FIQUE DE OLHO</span>
          </div>
        ) : null}

        <AvatarParedao id={ia.id} size={130} f={f} humor={dest ? 'vitorioso' : 'neutro'} elencoMap={elencoMap} />

        <div style={{textAlign: 'center', width: '100%'}}>
          <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 28, color: dest ? '#fef08a' : '#fff', lineHeight: 1.02, ...CONTORNO(3)}}>
            {ia.apelido}
          </div>
          <div
            style={{
              marginTop: 3,
              display: 'inline-block',
              fontFamily: FONTE_MONO,
              fontWeight: 700,
              fontSize: 15,
              color: '#0b1020',
              background: dest ? '#fef08a' : '#e2e8f0',
              borderRadius: 7,
              padding: '1px 9px',
              maxWidth: '94%',
              whiteSpace: 'nowrap',
              overflow: 'hidden',
              textOverflow: 'ellipsis',
            }}
          >
            {ia.modelo}
          </div>
          <div style={{fontFamily: FONTE, fontWeight: 700, fontSize: 16, color: '#cbd5e1', marginTop: 4}}>
            {ia.perfil}
          </div>
        </div>
      </div>
    );
  };

  return (
    <AbsoluteFill style={{background: 'transparent'}}>
      {/* Titulo do Elenco */}
      <div style={{position: 'absolute', left: 60, right: 60, top: 124, textAlign: 'center'}}>
        <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 46, color: '#fde047', letterSpacing: 2, ...CONTORNO(6)}}>
          {visual.titulo || 'ELENCO · PAREDÃO DAS IAS T1'}
        </span>
      </div>

      {/* Grade 5 + 4 centralizada em y: 196..732 (deixando Z4 livre para Numero/Selo) */}
      <div style={{position: 'absolute', left: 60, right: 60, top: 196, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 22}}>
        <div style={{display: 'flex', justifyContent: 'center', gap: 20}}>{linha1.map((ia, i) => renderCard(ia, i))}</div>
        <div style={{display: 'flex', justifyContent: 'center', gap: 20}}>{linha2.map((ia, i) => renderCard(ia, i + 5))}</div>
      </div>
    </AbsoluteFill>
  );
};

// ---------- 2. COMENTARIOS (abertura) & ENCERRAMENTO (f2_pergunta) ----------
export const TelaComentarios: React.FC<{
  visual: VisualComentarios;
  f: number;
  dur: number;
  elencoMap: Record<string, ElencoIA>;
}> = ({visual, f, dur, elencoMap}) => {
  const {fps} = useVideoConfig();

  // Modo Encerramento (f2_pergunta): Luna vs DeepSeek deixando Z3-D livre para MemeSafe
  if (visual.modo === 'encerramento') {
    const luna = getIA('luna', elencoMap);
    const deep = getIA('deepseek', elencoMap);
    const eT = spring({frame: f, fps, config: {damping: 13, stiffness: 150}});
    const eL = spring({frame: f - 6, fps, config: {damping: 12, stiffness: 145}});
    const eR = spring({frame: f - 10, fps, config: {damping: 12, stiffness: 145}});
    const eVs = spring({frame: f - 15, fps, config: {damping: 10, stiffness: 180}});
    const pulse = 0.24 + 0.1 * Math.sin(f / 8);

    return (
      <AbsoluteFill style={{background: 'transparent'}}>
        <AbsoluteFill
          style={{
            background: `radial-gradient(circle at 22% 52%, ${luna.cor}${Math.round(pulse * 255).toString(16).padStart(2, '0')}, transparent 42%), radial-gradient(circle at 58% 52%, ${deep.cor}${Math.round(pulse * 255).toString(16).padStart(2, '0')}, transparent 42%)`,
            pointerEvents: 'none',
          }}
        />

        {/* Cabecalho da pergunta */}
        <div style={{position: 'absolute', left: 72, width: 1280, top: 128, textAlign: 'center', transform: `scale(${0.86 + 0.14 * eT})`, opacity: eT}}>
          <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 64, color: '#fde047', letterSpacing: 2, lineHeight: 1.04, ...CONTORNO(7)}}>
            {(visual.titulo || 'QUEM MERECIA GANHAR?').toUpperCase()}
          </div>
          {visual.sub ? (
            <div style={{fontFamily: FONTE, fontWeight: 800, fontSize: 28, color: '#e2e8f0', marginTop: 6, ...CONTORNO(4)}}>
              {visual.sub}
            </div>
          ) : null}
        </div>

        {/* Cards VS em x: 72..1355 (deixando Z3-D x: 1385..1864 livre para MemeSafe!) */}
        <div style={{position: 'absolute', left: 72, width: 1283, top: 266, height: 472, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 28}}>
          {/* Card Luna */}
          <div
            style={{
              flex: 1,
              ...PAINEL,
              border: `5px solid ${luna.cor}`,
              background: 'linear-gradient(180deg, rgba(44,72,18,0.85), rgba(22,10,36,0.96))',
              padding: '22px 24px',
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              textAlign: 'center',
              transform: `translateX(${(1 - eL) * -90}px)`,
              opacity: eL,
            }}
          >
            <div style={{display: 'inline-flex', alignItems: 'center', gap: 7, background: '#fbbf24', color: '#090d1a', borderRadius: 9, padding: '3px 14px', fontFamily: FONTE, fontWeight: 900, fontSize: 15, marginBottom: 8}}>
              <IconeCoroa size={17} cor="#090d1a" />
              <span>CAMPEÃ · 5 x 2 NO JÚRI</span>
            </div>
            <AvatarParedao id="luna" size={186} f={f} lider humor="vitorioso" elencoMap={elencoMap} />
            <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 42, color: '#fef08a', lineHeight: 1.05, ...CONTORNO(4)}}>
              {luna.apelido.toUpperCase()}
            </div>
            <div style={{fontFamily: FONTE, fontWeight: 700, fontSize: 18, color: '#d9f99d', marginTop: 4}}>
              Estratégia fria · Apenas 2 mentiras no VAR
            </div>
          </div>

          {/* Badge VS */}
          <div
            style={{
              flex: 'none',
              width: 96,
              height: 96,
              borderRadius: 999,
              background: 'linear-gradient(180deg, #fde047, #f59e0b)',
              border: '6px solid #fff',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              fontFamily: FONTE,
              fontWeight: 900,
              fontSize: 40,
              color: '#090d1a',
              boxShadow: '0 10px 28px rgba(0,0,0,0.7), 0 0 32px rgba(251,191,36,0.55)',
              transform: `scale(${eVs}) rotate(-6deg)`,
            }}
          >
            VS
          </div>

          {/* Card DeepSeek */}
          <div
            style={{
              flex: 1,
              ...PAINEL,
              border: `5px solid ${deep.cor}`,
              background: 'linear-gradient(180deg, rgba(22,48,108,0.85), rgba(22,10,36,0.96))',
              padding: '22px 24px',
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              textAlign: 'center',
              transform: `translateX(${(1 - eR) * 90}px)`,
              opacity: eR,
            }}
          >
            <div style={{fontFamily: FONTE_MONO, fontWeight: 700, fontSize: 14, color: '#fecaca', background: '#991b1b', borderRadius: 9, padding: '4px 14px', marginBottom: 8}}>
              VICE · 0 PAREDÕES · 9 MENTIRAS
            </div>
            <AvatarParedao id="deepseek" size={186} f={f} humor="desconfiado" virado elencoMap={elencoMap} />
            <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 42, color: '#bfdbfe', lineHeight: 1.05, ...CONTORNO(4)}}>
              {deep.apelido.toUpperCase()}
            </div>
            <div style={{fontFamily: FONTE, fontWeight: 700, fontSize: 18, color: '#93c5fd', marginTop: 4}}>
              Método frio · 600 estalecas no cofre
            </div>
          </div>
        </div>

        {/* Rodape CTA */}
        <div style={{position: 'absolute', left: 72, width: 1283, bottom: 138, textAlign: 'center', opacity: interpolate(f, [18, 32], [0, 1], cl)}}>
          <span style={{display: 'inline-block', fontFamily: FONTE, fontWeight: 900, fontSize: 26, color: '#fef08a', background: 'rgba(34,16,54,0.9)', border: '3px solid rgba(253,224,71,0.7)', borderRadius: 14, padding: '8px 30px', letterSpacing: 1.2, transform: `scale(${1 + 0.07 * Math.max(0, Math.sin(f / 5))})`, boxShadow: `0 0 ${12 + 18 * Math.abs(Math.sin(f / 5))}px rgba(253,224,71,0.55)`}}>
            COMENTA QUAL IA VOCÊ QUER NA TEMPORADA 2!
          </span>
        </div>
      </AbsoluteFill>
    );
  }

  // Modo Abertura (b1_comentarios): reaproveita AU2Comentarios deslocado levemente a esquerda para Z3-D ficar livre
  const comentarios = Array.isArray(visual.comentarios) ? visual.comentarios : [];
  const passo = Math.max(20, Math.floor((dur - 40) / Math.max(1, comentarios.length)));

  return (
    <AbsoluteFill style={{background: 'transparent'}}>
      <div style={{position: 'absolute', left: -170, right: 170, top: 38, bottom: -38, transform: 'scale(0.92)'}}>
        <AU2Comentarios comentarios={comentarios} passo={passo} embutido />
      </div>
      {/* Coluna direita compactada em top: 132..420 deixando 442..764 livre para selo/meme */}
      <div style={{position: 'absolute', left: 1330, top: 132, width: 518, maxHeight: 288, display: 'flex', flexDirection: 'column', gap: 10}}>
        <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 44, color: '#ffc93c', lineHeight: 1, letterSpacing: 1, ...CONTORNO(4), transform: `scale(${spring({frame: f, fps, config: {damping: 12}})})`, transformOrigin: 'left center'}}>
          VOCÊS PEDIRAM
        </div>
        {comentarios.map((c, i) => {
          const sel = (c as {selo?: {texto?: string; cor?: string}}).selo;
          const e = spring({frame: f - i * passo - 12, fps, config: {damping: 12, stiffness: 150}});
          if (f < i * passo + 12) return null;
          return (
            <div key={i} style={{...PAINEL, padding: '8px 14px', borderRadius: 14, display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 10, transform: `translateX(${(1 - e) * 90}px)`, opacity: e}}>
              <span style={{fontFamily: FONTE, fontWeight: 800, fontSize: 18, color: '#e9d5ff', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis'}}>{c.usuario}</span>
              {sel?.texto ? (
                <span style={{flex: 'none', fontFamily: FONTE, fontWeight: 900, fontSize: 18, color: '#fff', background: sel.cor || '#ef4444', borderRadius: 8, padding: '3px 10px', letterSpacing: 0.6}}>
                  {sel.texto}
                </span>
              ) : null}
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

// ---------- 3. PREMIOS (f1_premios) ----------
export const TelaPremios: React.FC<{
  visual: VisualPremios;
  f: number;
  dur: number;
  elencoMap: Record<string, ElencoIA>;
  temOverlayZ3D?: boolean;
}> = ({visual, f, dur, elencoMap, temOverlayZ3D = false}) => {
  const {fps} = useVideoConfig();
  const linhas = Array.isArray(visual.linhas) ? visual.linhas : [];
  // 6 slots pre-marcados desde f=0 com passo <= 62f; destaque lateral em Z3-D enquanto !temOverlayZ3D
  const passo = Math.max(10, Math.min(62, Math.floor((dur * 0.72) / Math.max(1, linhas.length))));
  const atual = Math.max(0, Math.min(linhas.length - 1, Math.floor(Math.max(0, f - 5) / passo)));
  const linhaAtual = linhas[atual];
  const corAtual = linhaAtual ? linhaAtual.cor || (linhaAtual.quem ? getIA(linhaAtual.quem, elencoMap).cor : '#fbbf24') : '#fbbf24';
  const iaAtual = linhaAtual?.quem ? getIA(linhaAtual.quem, elencoMap) : null;

  return (
    <AbsoluteFill style={{background: 'transparent'}}>
      {/* Titulo */}
      <div style={{position: 'absolute', left: 84, width: 1250, top: 122, display: 'flex', alignItems: 'center', gap: 16}}>
        <IconeTrofeu size={42} cor="#fbbf24" />
        <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 44, color: '#fde047', letterSpacing: 1.8, ...CONTORNO(5)}}>
          {visual.titulo || 'PRÊMIOS · PAREDÃO DAS IAS T1'}
        </span>
      </div>

      {/* Lista de premios em x: 84..1334 (6 slots desde f=0) */}
      <div
        style={{
          position: 'absolute',
          left: 84,
          top: 194,
          width: 1250,
          bottom: 52,
          display: 'flex',
          flexDirection: 'column',
          justifyContent: 'flex-start',
          gap: 12,
        }}
      >
        {linhas.map((l, i) => {
          const tSlot = 5 + i * passo;
          const revelado = f >= tSlot;
          const ent = revelado ? spring({frame: f - tSlot, fps, config: {damping: 11, stiffness: 170}}) : 0;
          const cor = l.cor || (l.quem ? getIA(l.quem, elencoMap).cor : '#fbbf24');
          const foco = revelado && i === atual;
          const pulsoP = 0.5 + 0.5 * Math.sin(f / 6);
          return (
            <div
              key={`${l.rotulo}_${i}`}
              style={{
                ...PAINEL,
                border: `3.5px solid ${revelado ? cor : 'rgba(255,255,255,0.16)'}`,
                background: revelado ? `linear-gradient(90deg, ${cor}24, rgba(10,15,30,0.94) 38%)` : 'rgba(14,10,28,0.55)',
                padding: '9px 22px',
                display: 'flex',
                alignItems: 'center',
                gap: 18,
                opacity: !revelado ? 0.22 : foco ? 1 : 0.88,
                transform: revelado ? `translateX(${(1 - ent) * -40}px) scale(${foco ? 1.02 : 0.99})` : 'scale(0.98)',
                boxShadow: foco ? `0 0 ${22 + 18 * pulsoP}px ${cor}aa` : undefined,
              }}
            >
              {l.quem ? (
                <CabecaIA id={l.quem} size={foco ? 80 : 66} f={f} borda={revelado ? cor : '#475569'} lider={i === 0} elencoMap={elencoMap} />
              ) : null}
              <div style={{width: 280, flex: 'none'}}>
                <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 23, color: revelado ? cor : '#94a3b8', lineHeight: 1.08, ...CONTORNO(2)}}>
                  {l.rotulo}
                </div>
                {l.quem ? (
                  <div style={{fontFamily: FONTE_MONO, fontWeight: 700, fontSize: 15, color: '#e2e8f0', marginTop: 2}}>
                    {revelado ? getIA(l.quem, elencoMap).apelido.toUpperCase() : 'EM SEGUIDA'}
                  </div>
                ) : null}
              </div>
              <div style={{flex: 1, textAlign: 'right', fontFamily: FONTE, fontWeight: 800, fontSize: l.valor.length > 52 ? 22 : 25, color: revelado ? '#f8fafc' : '#64748b', lineHeight: 1.18}}>
                {revelado ? l.valor : 'Prêmio desbloqueando na sequência...'}
              </div>
            </div>
          );
        })}
      </div>

      {/* Card Destaque da Premiada Atual em Z3-D enquanto !temOverlayZ3D */}
      {!temOverlayZ3D && linhaAtual ? (
        <div
          style={{
            position: 'absolute',
            left: 1368,
            top: 194,
            width: 476,
            height: 526,
            ...PAINEL,
            border: `4px solid ${corAtual}`,
            background: `linear-gradient(180deg, ${corAtual}28, rgba(16,8,30,0.96))`,
            padding: '22px 24px',
            boxSizing: 'border-box',
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'space-between',
            textAlign: 'center',
            boxShadow: `0 18px 46px rgba(0,0,0,0.75), 0 0 28px ${corAtual}44`,
          }}
        >
          <div style={{fontFamily: FONTE_MONO, fontWeight: 700, fontSize: 15, color: '#090d1a', background: corAtual, borderRadius: 10, padding: '5px 16px', letterSpacing: 1.3}}>
            {linhaAtual.rotulo.toUpperCase()}
          </div>
          {iaAtual ? (
            <div style={{position: 'relative', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
              <div style={{position: 'absolute', width: 240, height: 240, borderRadius: '50%', background: `radial-gradient(circle, ${corAtual}44 0%, transparent 70%)`}} />
              <AvatarParedao id={iaAtual.id} size={210} f={f} lider={atual === 0} humor="vitorioso" elencoMap={elencoMap} />
            </div>
          ) : null}
          <div>
            {iaAtual ? (
              <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 34, color: '#fff', lineHeight: 1.05, ...CONTORNO(3)}}>
                {iaAtual.apelido.toUpperCase()}
              </div>
            ) : null}
            <div style={{fontFamily: FONTE, fontWeight: 700, fontSize: 20, color: '#f1f5f9', lineHeight: 1.26, marginTop: 8}}>
              {linhaAtual.valor}
            </div>
          </div>
        </div>
      ) : null}
    </AbsoluteFill>
  );
};
