// Cenario 3: Arena de Provas, Resta Um e Telao Gigante (Modos Sincerao e Dossie VAR conforme R3).
// Safe Zones (direcao_visual_r2.md + direcao_visual_r3.md):
// - prova / resta_um: x: 80..1350, y: 140..730
// - telao: Telao Gigante x: 220..1350, y: 135..685 + faixa de reacoes y: 690..740
// - Safe Zone SEMPRE direita (Z3-D): x: 1385..1864, y: 145..560 (100% LIVRE!)
// - Z4 Balao baixo (LIVRE): y: 745..1015
// ZERO emojis.
import React from 'react';
import {AbsoluteFill, interpolate, spring, useVideoConfig} from 'remotion';
import {ProvaJogo} from './ProvaJogo';
import type {TurnoCasa} from './CasaSet';
import {
  AvatarParedao,
  CabecaIA,
  IconeAlerta,
  IconeAlvo,
  IconeCoroa,
  IconeTrofeu,
  IconeVAR,
  IconeX,
} from './AvataresParedao';
import {
  cl,
  CONTORNO,
  type DadosArenaProva,
  type DadosArenaRestaUm,
  type DadosArenaTelaoSincerao,
  type DadosArenaTelaoVAR,
  ElencoIA,
  FONTE,
  FONTE_MONO,
  getIA,
  JURADAS_ORDEM,
  PAINEL,
  type VisualArena,
} from './tipos';

const ArenaProvaView: React.FC<{
  titulo: string;
  dados: DadosArenaProva;
  f: number;
  dur: number;
  falandoIa?: string | null;
  elencoMap: Record<string, ElencoIA>;
  revelaAt?: number;
}> = ({titulo, dados, f, dur, falandoIa, elencoMap, revelaAt}) => {
  const {fps} = useVideoConfig();
  const mapaBruto: Record<string, number> =
    dados.valores ?? dados.palpites ?? dados.apostas ?? dados.escolhas ?? {};
  const vencedor = typeof dados.vencedor === 'string' ? dados.vencedor : '';
  const alvo = typeof dados.alvo === 'number' ? dados.alvo : null;
  const ehUnico = titulo.toUpperCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').includes('UNICO');

  // Contagem de frequencia de valores para destacar colisoes na Prova 4 (Menor Numero Unico)
  const freq: Record<string, number> = {};
  for (const val of Object.values(mapaBruto)) {
    const k = String(val);
    freq[k] = (freq[k] ?? 0) + 1;
  }

  const entries = Object.entries(mapaBruto).sort((a, b) => {
    if (a[0] === vencedor) return -1;
    if (b[0] === vencedor) return 1;
    if (alvo !== null) {
      return Math.abs(a[1] - alvo) - Math.abs(b[1] - alvo);
    }
    return b[1] - a[1];
  });

  const maxVal = Math.max(1, ...entries.map(([, v]) => Math.abs(v)), alvo ?? 0);
  const venceObj = vencedor ? getIA(vencedor, elencoMap) : null;
  // Revelacao uma a uma, do pior para o melhor: a vencedora aparece por ultimo
  const n = entries.length;
  // Suspense: placar escondido ate a narracao do resultado; contagem 3-2-1; outras do pior pro melhor;
  // pausa com rufar e a vencedora por ultimo com flash, zoom e faixa grande.
  const inicioRev = typeof revelaAt === 'number' ? revelaAt : Math.max(46, Math.floor(dur * 0.45));
  const passoRev = Math.max(10, Math.min(22, Math.floor(150 / Math.max(1, n))));
  const PAUSA_VENC = 50;
  const tRevela = (idx: number) => (idx === 0 ? inicioRev + (n - 1) * passoRev + PAUSA_VENC : inicioRev + (n - 1 - idx) * passoRev);
  const tVencedor = tRevela(0);
  const revelaVencedor = f >= tVencedor;
  const flashVence = revelaVencedor && f - tVencedor < 16 ? 1 - (f - tVencedor) / 16 : 0;
  const alvoPct = alvo !== null ? (Math.abs(alvo) / maxVal) * 100 : null;
  const compacto = entries.length >= 8;
  const dCont = f - (inicioRev - 48);
  const numCont = dCont >= 0 && dCont < 48 ? 3 - Math.floor(dCont / 16) : 0;
  const fCont = dCont >= 0 ? (dCont % 16) / 16 : 0;
  const naPausa = f >= tRevela(1 < n ? 1 : 0) + 8 && f < tVencedor && n > 1;
  const dV = f - tVencedor;
    const socoPainel = dV >= 0 && dV < 14 ? 0.035 * (1 - dV / 14) : 0;
  const tremor = dV >= 0 && dV < 12 ? (12 - dV) * 0.9 : 0;

  return (
    <div
      style={{
        position: 'absolute',
        left: 80,
        top: 138,
        width: 1270,
        height: 594,
        ...PAINEL,
        border: '3.5px solid rgba(255,201,60,0.7)',
        padding: '18px 24px',
        boxSizing: 'border-box',
        display: 'flex',
        flexDirection: 'column',
        gap: 12,
        transform: `scale(${1 + socoPainel}) translate(${Math.sin(f * 2.7) * tremor}px, ${Math.cos(f * 3.3) * tremor}px)`,
      }}
    >
      {/* Contagem 3-2-1 antes do resultado */}
      {numCont > 0 ? (
        <div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 20, pointerEvents: 'none', background: `rgba(10,4,20,${0.35 * (1 - fCont)})`, borderRadius: 20}}>
          <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 300, color: numCont === 1 ? '#ff2d55' : '#ffc93c', transform: `scale(${1.7 - 0.7 * Math.min(1, fCont * 2.2)})`, opacity: 1 - Math.max(0, fCont - 0.7) / 0.3, ...CONTORNO(12), textShadow: '0 0 60px rgba(255,201,60,0.7)'}}>
            {numCont}
          </div>
        </div>
      ) : null}
      {/* Pausa dramatica antes da vencedora */}
      {naPausa ? (
        <div style={{position: 'absolute', left: 0, right: 0, bottom: -64, display: 'flex', justifyContent: 'center', zIndex: 20}}>
          <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 40, color: '#fff', background: '#1a0b2e', border: '3px solid #ffc93c', borderRadius: 14, padding: '6px 26px', letterSpacing: 2, transform: `scale(${1 + 0.05 * Math.sin(f / 2.2)})`, ...CONTORNO(2)}}>
            E QUEM LEVA É...
          </div>
        </div>
      ) : null}
      {/* Faixa da vencedora + flash */}
      {dV >= 0 && dV < 10 ? <div style={{position: 'absolute', inset: -40, background: '#fff', opacity: 0.75 * (1 - dV / 10), zIndex: 21, pointerEvents: 'none', borderRadius: 24}} /> : null}
      {venceObj && dV >= 0 && dV < 112 ? (
        <CartaoVencedora id={venceObj.id} apelido={venceObj.apelido} cor={venceObj.cor} dV={dV} f={f} fps={fps} elencoMap={elencoMap} />
      ) : null}
      {/* Cabecalho da Prova */}
      <div style={{display: 'flex', alignItems: 'center', justifyContent: 'space-between', borderBottom: '2px solid rgba(255,255,255,0.12)', paddingBottom: 10}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 12}}>
          <IconeTrofeu size={30} cor="#fbbf24" />
          <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 30, color: '#fef08a', letterSpacing: 1.2, ...CONTORNO(3)}}>
            {titulo}
          </span>
        </div>
        <div style={{display: 'flex', alignItems: 'center', gap: 10}}>
          {alvo !== null ? (
            <span style={{fontFamily: FONTE_MONO, fontWeight: 700, fontSize: 18, color: '#07111f', background: '#38bdf8', borderRadius: 9, padding: '4px 12px', transform: `scale(${1 + 0.06 * Math.sin(f / 5)})`, boxShadow: '0 0 14px #38bdf8'}}>
              ALVO: {alvo}
            </span>
          ) : null}
          {venceObj && revelaVencedor ? (
            <span style={{display: 'inline-flex', alignItems: 'center', gap: 7, fontFamily: FONTE, fontWeight: 900, fontSize: 18, color: '#07111f', background: '#fbbf24', borderRadius: 9, padding: '4px 13px', transform: `scale(${1 + 0.5 * flashVence})`}}>
              <IconeCoroa size={18} cor="#1e1b08" />
              <span>VENCEU: {venceObj.apelido.toUpperCase()}</span>
            </span>
          ) : null}
        </div>
      </div>

      {/* Placar / Barras competitivas */}
      <div style={{display: 'flex', flexDirection: 'column', gap: compacto ? 5 : 12, flex: 1, justifyContent: 'center', minHeight: 0}}>
        {entries.map(([iaId, val], idx) => {
          const ia = getIA(iaId, elencoMap);
          const ehVencedor = iaId === vencedor;
          const colidiu = ehUnico && (freq[String(val)] ?? 0) > 1;
          const fala = falandoIa === iaId;
          const ent = spring({frame: f - 2 - idx * 3, fps, config: {damping: 14, stiffness: 150}});
          const dRev = f - tRevela(idx);
          const revelado = dRev >= 0;
          const cresce = revelado ? spring({frame: dRev, fps, config: {damping: 16, stiffness: 110}}) : 0;
          const barPct = Math.max(4, (Math.abs(val) / maxVal) * 100) * cresce;
          const valorMostrado = Number.isInteger(val) ? Math.round(val * Math.min(1, cresce)) : (val * Math.min(1, cresce)).toFixed(1);
          const popRev = revelado && dRev < 10 ? 1 + 0.05 * (1 - dRev / 10) : 1;
          return (
            <div
              key={iaId}
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: 14,
                background: ehVencedor
                  ? 'linear-gradient(90deg, rgba(251,191,36,0.22), rgba(34,16,54,0.85))'
                  : colidiu
                    ? 'rgba(127,29,29,0.26)'
                    : 'rgba(34,16,54,0.72)',
                border: `2.5px solid ${fala ? '#fff' : ehVencedor ? '#fbbf24' : colidiu ? '#ef4444' : 'rgba(255,255,255,0.12)'}`,
                borderRadius: 13,
                padding: compacto ? '2px 14px' : '9px 16px',
                transform: `translateX(${(1 - ent) * -60}px) scale(${(fala ? 1.02 : 1) * popRev})`,
                opacity: ent * (revelado ? 1 : 0.55),
                boxShadow: ehVencedor && flashVence > 0 ? `0 0 ${50 * flashVence}px rgba(253,224,71,0.9)` : undefined,
              }}
            >
              <CabecaIA id={iaId} size={compacto ? 36 : 50} f={f} lider={ehVencedor} elencoMap={elencoMap} />
              <div style={{width: 155, flex: 'none'}}>
                <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: compacto ? 19 : 23, color: '#fff', lineHeight: 1.05}}>
                  {ia.apelido}
                </div>
                <div style={{fontFamily: FONTE, fontWeight: 700, fontSize: 11, color: '#94a3b8', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis'}}>
                  {ia.modelo}
                </div>
              </div>

              {/* Barra animada */}
              <div style={{flex: 1, height: compacto ? 22 : 28, borderRadius: 8, background: 'rgba(14,5,24,0.75)', border: '2px solid rgba(255,255,255,0.12)', overflow: 'hidden', position: 'relative'}}>
                {!revelado ? (
                  <div style={{position: 'absolute', left: 0, top: 0, bottom: 0, width: `${30 + 25 * (0.5 + 0.5 * Math.sin(f / 7 + idx))}%`, background: 'linear-gradient(90deg, rgba(255,255,255,0.05), rgba(255,255,255,0.16))', borderRadius: 6}} />
                ) : null}
                <div
                  style={{
                    width: `${barPct}%`,
                    height: '100%',
                    borderRadius: 6,
                    boxShadow: revelado && dRev < 20 ? '0 0 16px rgba(255,255,255,0.6)' : undefined,
                    background: ehVencedor
                      ? 'linear-gradient(90deg, #f59e0b, #fde047)'
                      : colidiu
                        ? 'linear-gradient(90deg, #991b1b, #ef4444)'
                        : `linear-gradient(90deg, ${ia.cor}bb, ${ia.cor})`,
                  }}
                />
                {alvoPct !== null ? (
                  <div style={{position: 'absolute', left: `${alvoPct}%`, top: -2, bottom: -2, width: 4, marginLeft: -2, background: '#38bdf8', boxShadow: `0 0 ${6 + 6 * Math.abs(Math.sin(f / 6))}px #38bdf8`}} />
                ) : null}
              </div>

              {/* Status / Valor */}
              <div style={{width: 165, flex: 'none', display: 'flex', alignItems: 'center', justifyContent: 'flex-end', gap: 8}}>
                {colidiu && revelado ? (
                  <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 12, color: '#fecaca', background: '#991b1b', borderRadius: 6, padding: '2px 7px'}}>
                    ANULADO
                  </span>
                ) : ehVencedor && revelado ? (
                  <IconeCoroa size={20} cor="#fbbf24" />
                ) : null}
                <span style={{fontFamily: FONTE_MONO, fontWeight: 700, fontSize: compacto ? 24 : 30, color: ehVencedor && revelado ? '#fde047' : '#fff'}}>
                  {revelado ? valorMostrado : '?'}
                </span>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};

const ArenaRestaUmView: React.FC<{
  titulo: string;
  dados: DadosArenaRestaUm;
  f: number;
  dur: number;
  falandoIa?: string | null;
  elencoMap: Record<string, ElencoIA>;
  revelaAt?: number;
  turnos?: TurnoCasa[];
  temOverlayZ3D?: boolean;
}> = ({titulo, dados, f, dur, falandoIa, elencoMap, revelaAt, turnos = [], temOverlayZ3D = false}) => {
  const {fps} = useVideoConfig();
  const ordem = Array.isArray(dados.ordem) ? dados.ordem : [];
  const sobra = typeof dados.sobra === 'string' ? dados.sobra : '';
  const sobraObj = sobra ? getIA(sobra, elencoMap) : null;
  const tUltima = turnos[0]?.at ?? Math.round(dur * 0.58);
  const passo = Math.max(10, Math.floor(Math.min(tUltima - 4, dur * 0.56) / Math.max(1, ordem.length - 1)));
  const tSobra = typeof revelaAt === 'number' ? revelaAt : Math.min(dur - 85, tUltima + 205);
  const tSlot = (i: number) => (i === ordem.length - 1 ? tUltima : i * passo);
  const revelaSobra = f >= tSobra;
  const dSobra = f - tSobra;
  const entSobra = revelaSobra ? spring({frame: dSobra, fps, config: {damping: 10, stiffness: 180}}) : 0;
  const salvosCount = ordem.filter((_, i) => f >= tSlot(i)).length;
  const faltamCount = Math.max(1, ordem.length + (sobraObj ? 1 : 0) - salvosCount);
  const restantes = [...ordem.filter((_, i) => f < tSlot(i)), ...(sobraObj && !revelaSobra ? [sobraObj.id] : [])];
  const pulsoAlarme = 0.55 + 0.45 * Math.sin(f / 5);

  return (
    <>
      <div
        style={{
          position: 'absolute',
          left: 64,
          top: 138,
          width: 1296,
          height: 584,
          ...PAINEL,
          border: '3.5px solid #f59e0b',
          padding: '18px 24px',
          boxSizing: 'border-box',
          display: 'flex',
          flexDirection: 'column',
          justifyContent: 'space-between',
        }}
      >
        <div style={{display: 'flex', alignItems: 'center', justifyContent: 'space-between', borderBottom: '2px solid rgba(255,255,255,0.12)', paddingBottom: 10}}>
          <div style={{display: 'flex', alignItems: 'center', gap: 12}}>
            <IconeAlerta size={28} cor="#fbbf24" />
            <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 30, color: '#fef08a', letterSpacing: 1.4, ...CONTORNO(3)}}>
              {titulo || 'DINÂMICA · RESTA UM'}
            </span>
          </div>
          <span style={{fontFamily: FONTE_MONO, fontWeight: 700, fontSize: 15, color: '#fde68a', background: 'rgba(245,158,11,0.18)', borderRadius: 8, padding: '4px 12px'}}>
            CORRENTE DE SALVAMENTO
          </span>
        </div>

        {/* Corrente de salvos (ordem; ultima vaga aguarda tUltima sem spoiler) */}
        <div style={{display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 8, padding: '14px 4px'}}>
          {ordem.map((iaId, i) => {
            const ia = getIA(iaId, elencoMap);
            const liberado = f >= tSlot(i);
            const ent = liberado ? spring({frame: f - tSlot(i), fps, config: {damping: 13, stiffness: 160}}) : 0;
            const fala = liberado && falandoIa === iaId;
            return (
              <React.Fragment key={iaId}>
                <div
                  style={{
                    flex: 1,
                    display: 'flex',
                    flexDirection: 'column',
                    alignItems: 'center',
                    gap: 6,
                    background: !liberado ? 'rgba(20,10,36,0.68)' : i === 0 ? 'rgba(251,191,36,0.18)' : 'rgba(34,16,54,0.84)',
                    border: `3px ${liberado ? 'solid' : 'dashed'} ${!liberado ? 'rgba(255,255,255,0.22)' : fala ? '#fff' : i === 0 ? '#fbbf24' : ia.cor}`,
                    borderRadius: 16,
                    padding: '12px 6px',
                    opacity: liberado ? Math.max(0.35, ent) : 0.72,
                    transform: `scale(${liberado ? 0.84 + 0.16 * ent : 0.94})`,
                  }}
                >
                  <span style={{fontFamily: FONTE_MONO, fontWeight: 700, fontSize: 13, color: !liberado ? '#fbbf24' : i === 0 ? '#fbbf24' : '#4ade80'}}>
                    {!liberado ? 'ÚLTIMA VAGA' : i === 0 ? 'LÍDER' : `SALVO #${i}`}
                  </span>
                  {liberado ? (
                    <>
                      <AvatarParedao id={iaId} size={86} f={f} lider={i === 0} falando={fala} elencoMap={elencoMap} />
                      <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 17, color: '#fff'}}>{ia.apelido}</span>
                    </>
                  ) : (
                    <>
                      <div style={{width: 86, height: 86, borderRadius: '50%', background: 'rgba(255,255,255,0.06)', border: '2px dashed rgba(251,191,36,0.45)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: FONTE, fontWeight: 900, fontSize: 42, color: '#fbbf24'}}>
                        ?
                      </div>
                      <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 16, color: '#cbd5e1'}}>EM ABERTO</span>
                    </>
                  )}
                </div>
                {i < ordem.length - 1 ? (
                  <svg width={24} height={24} viewBox="0 0 24 24" style={{flex: 'none', opacity: liberado ? ent : 0.25}}>
                    <path d="M3 12h16M13 6l6 6-6 6" stroke={liberado ? '#4ade80' : '#94a3b8'} strokeWidth={3} strokeLinecap="round" strokeLinejoin="round" fill="none" />
                  </svg>
                ) : null}
              </React.Fragment>
            );
          })}
        </div>

        {/* Cartao inferior: neutro em suspense ate tSobra, flash + revelacao em f >= tSobra */}
        {sobraObj ? (
          revelaSobra ? (
            <div
              style={{
                position: 'relative',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                gap: 20,
                background: `linear-gradient(90deg, rgba(153,27,27,${0.55 + 0.2 * pulsoAlarme}), rgba(30,10,16,0.92))`,
                border: '4px solid #ef4444',
                borderRadius: 18,
                padding: '14px 26px',
                boxShadow: `0 0 ${24 + pulsoAlarme * 20}px rgba(239,68,68,0.55)`,
                transform: `scale(${0.86 + 0.14 * entSobra})`,
                overflow: 'hidden',
              }}
            >
              {dSobra < 8 ? <div style={{position: 'absolute', inset: 0, background: '#ef4444', opacity: (1 - dSobra / 8) * 0.6, pointerEvents: 'none'}} /> : null}
              <div style={{display: 'flex', alignItems: 'center', gap: 18}}>
                <AvatarParedao id={sobraObj.id} size={108} f={f} humor="traido" elencoMap={elencoMap} />
                <div>
                  <div style={{display: 'inline-flex', alignItems: 'center', gap: 8, fontFamily: FONTE, fontWeight: 900, fontSize: 16, color: '#fecaca', letterSpacing: 1.6}}>
                    <IconeX size={20} cor="#f87171" />
                    <span>SOBROU NO RESTA UM</span>
                  </div>
                  <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 42, color: '#fff', lineHeight: 1.05, ...CONTORNO(4)}}>
                    {sobraObj.apelido.toUpperCase()} NO PAREDÃO!
                  </div>
                </div>
              </div>
              <div style={{fontFamily: FONTE_MONO, fontWeight: 700, fontSize: 20, color: '#fecaca', background: '#7f1d1d', border: '2px solid #fca5a5', borderRadius: 12, padding: '10px 18px', textAlign: 'center'}}>
                EMPAREDADO<br />DIRETO
              </div>
            </div>
          ) : (
            <div
              style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                gap: 20,
                background: 'linear-gradient(90deg, rgba(64,38,10,0.82), rgba(20,10,36,0.94))',
                border: '3.5px solid #f59e0b',
                borderRadius: 18,
                padding: '18px 26px',
                boxShadow: '0 0 24px rgba(245,158,11,0.3)',
              }}
            >
              <div style={{display: 'flex', alignItems: 'center', gap: 16}}>
                <div style={{width: 78, height: 78, borderRadius: '50%', background: 'rgba(245,158,11,0.18)', border: '3px solid #fbbf24', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
                  <IconeAlerta size={38} cor="#fbbf24" />
                </div>
                <div>
                  <div style={{fontFamily: FONTE_MONO, fontWeight: 700, fontSize: 15, color: '#fde68a', letterSpacing: 1.3}}>
                    {f < tUltima
                      ? `FALTAM ${faltamCount} NA CORRENTE`
                      : `ÚLTIMA ESCOLHA: ${(getIA(ordem[ordem.length - 1] || 'qwen', elencoMap).apelido).toUpperCase()} x ${sobraObj.apelido.toUpperCase()}`}
                  </div>
                  <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 32, color: '#fff', lineHeight: 1.1, ...CONTORNO(3)}}>
                    SOBROU NO RESTA UM = PAREDÃO DIRETO
                  </div>
                </div>
              </div>
              <div style={{fontFamily: FONTE_MONO, fontWeight: 700, fontSize: 18, color: '#fde68a', background: 'rgba(245,158,11,0.2)', border: '2px solid #fbbf24', borderRadius: 12, padding: '10px 18px'}}>
                AGUARDANDO...
              </div>
            </div>
          )
        ) : null}
      </div>

      {/* Painel direito Z3-D enquanto !temOverlayZ3D */}
      {!temOverlayZ3D ? (
        <div
          style={{
            position: 'absolute',
            left: 1385,
            top: 144,
            width: 463,
            height: 578,
            ...PAINEL,
            border: '3.5px solid rgba(251,191,36,0.72)',
            padding: '18px 20px',
            boxSizing: 'border-box',
            display: 'flex',
            flexDirection: 'column',
            gap: 14,
          }}
        >
          <div style={{borderBottom: '2px solid rgba(255,255,255,0.14)', paddingBottom: 10, display: 'flex', alignItems: 'center', justifyContent: 'space-between'}}>
            <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 22, color: '#fde047', letterSpacing: 1.2}}>
              AINDA SEM SALVAÇÃO
            </span>
            <span style={{fontFamily: FONTE_MONO, fontWeight: 700, fontSize: 16, color: '#fff', background: 'rgba(245,158,11,0.25)', borderRadius: 8, padding: '2px 10px'}}>
              {restantes.length}
            </span>
          </div>
          <div style={{display: 'flex', flexDirection: 'column', gap: 10, flex: 1, justifyContent: 'center'}}>
            {restantes.length ? (
              restantes.map((id) => {
                const ia = getIA(id, elencoMap);
                return (
                  <div
                    key={id}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      gap: 14,
                      background: 'rgba(34,16,54,0.82)',
                      border: `2.5px solid ${ia.cor}`,
                      borderRadius: 14,
                      padding: '8px 14px',
                    }}
                  >
                    <CabecaIA id={id} size={54} f={f} borda={ia.cor} humor="desconfiado" elencoMap={elencoMap} />
                    <div>
                      <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 22, color: '#fff', lineHeight: 1.05}}>{ia.apelido}</div>
                      <div style={{fontFamily: FONTE_MONO, fontWeight: 700, fontSize: 13, color: '#cbd5e1'}}>{ia.modelo}</div>
                    </div>
                  </div>
                );
              })
            ) : (
              <div style={{textAlign: 'center', fontFamily: FONTE, fontWeight: 800, fontSize: 22, color: '#fca5a5'}}>
                CORRENTE ENCERRADA
              </div>
            )}
          </div>
        </div>
      ) : null}
    </>
  );
};

// Telao Gigante: Modo Sincerao ('texto_telao' in dados) OU Modo Dossie VAR ('total_falsidades' in dados)
const ArenaTelaoView: React.FC<{
  titulo: string;
  dados: DadosArenaTelaoSincerao & DadosArenaTelaoVAR;
  f: number;
  dur: number;
  falandoIa?: string | null;
  elencoMap: Record<string, ElencoIA>;
}> = ({titulo, dados, f, dur, falandoIa, elencoMap}) => {
  const {fps} = useVideoConfig();
  const ehDossieVAR = 'total_falsidades' in dados && typeof dados.total_falsidades === 'number';
  const pulso = 0.55 + 0.45 * Math.sin(f / 6);

  // Participantes para a faixa de reacoes abaixo do telao (y: 690..740)
  const reacoesIds = ehDossieVAR ? JURADAS_ORDEM : ['luna', 'deepseek', 'haiku', 'hydrogen', 'qwen', 'mimo', 'glm', 'inkling'];

  return (
    <>
      {/* TELAO GIGANTE — x: 180..1350, y: 146..666 */}
      <div
        style={{
          position: 'absolute',
          left: 180,
          top: 146,
          width: 1170,
          height: 520,
          borderRadius: 22,
          border: `5px solid ${ehDossieVAR ? '#ef4444' : '#38bdf8'}`,
          background: ehDossieVAR
            ? 'linear-gradient(160deg, #1b0b16 0%, #0a0d1c 60%, #170a12 100%)'
            : 'linear-gradient(160deg, #2a0f45 0%, #12061f 65%, #1f0a14 100%)',
          boxShadow: `0 24px 64px rgba(0,0,0,0.8), 0 0 ${26 + pulso * 14}px ${ehDossieVAR ? 'rgba(239,68,68,0.45)' : 'rgba(56,189,248,0.35)'}`,
          padding: '18px 24px',
          boxSizing: 'border-box',
          display: 'flex',
          flexDirection: 'column',
          justifyContent: 'space-between',
          overflow: 'hidden',
        }}
      >
        {/* Scanlines sutis de tela de estudio */}
        <div
          style={{
            position: 'absolute',
            inset: 0,
            backgroundImage: 'repeating-linear-gradient(0deg, rgba(255,255,255,0.028) 0px, rgba(255,255,255,0.028) 2px, transparent 2px, transparent 6px)',
            pointerEvents: 'none',
          }}
        />

        {/* Cabecalho do Telao */}
        <div style={{position: 'relative', display: 'flex', alignItems: 'center', justifyContent: 'space-between', borderBottom: '2px solid rgba(255,255,255,0.14)', paddingBottom: 10}}>
          <div style={{display: 'flex', alignItems: 'center', gap: 12}}>
            <IconeVAR size={30} cor={ehDossieVAR ? '#ef4444' : '#38bdf8'} />
            <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 28, color: '#fff', letterSpacing: 1.5, ...CONTORNO(3)}}>
              {titulo || (ehDossieVAR ? 'VAR DA TRAIÇÃO · DOSSIÊ ABERTO' : 'SINCERÃO · TELÃO NA SALA')}
            </span>
          </div>
          <span
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              gap: 8,
              fontFamily: FONTE_MONO,
              fontWeight: 700,
              fontSize: 15,
              color: '#fecaca',
              background: 'rgba(220,38,38,0.28)',
              border: '2px solid #ef4444',
              borderRadius: 8,
              padding: '4px 12px',
            }}
          >
            <span style={{width: 9, height: 9, borderRadius: 99, background: '#ef4444', opacity: pulso}} />
            <span>{ehDossieVAR ? 'AUDITORIA VAR' : 'PRINT EXPOSTO'}</span>
          </span>
        </div>

        {ehDossieVAR ? (
          /* MODO DOSSIE VAR (d6_var_abertura) */
          (() => {
            const total = dados.total_falsidades ?? 30;
            const nDeep = dados.deepseek ?? 9;
            const nLuna = dados.luna ?? 2;
            const prog = spring({frame: f - 8, fps, config: {damping: 15, stiffness: 120}});
            const maxF = Math.max(nDeep, nLuna, 10);
            return (
              <div style={{position: 'relative', flex: 1, display: 'flex', flexDirection: 'column', justifyContent: 'space-around', paddingTop: 8}}>
                <div style={{textAlign: 'center'}}>
                  <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 58, color: '#fde047', lineHeight: 1, ...CONTORNO(6)}}>
                    {Math.round(total * prog)} FALSIDADES GRAVADAS
                  </div>
                  <div style={{fontFamily: FONTE, fontWeight: 800, fontSize: 19, color: '#fca5a5', letterSpacing: 1.5, marginTop: 4}}>
                    COMPARATIVO DAS FINALISTAS NO ARQUIVO DO VAR
                  </div>
                </div>

                {/* Barras frente a frente: DeepSeek vs Luna */}
                <div style={{display: 'flex', flexDirection: 'column', gap: 18, padding: '0 16px'}}>
                  {[
                    {id: 'deepseek', qtd: nDeep, cor: '#ef4444', tag: 'RECORDE DA TEMPORADA'},
                    {id: 'luna', qtd: nLuna, cor: '#84cc16', tag: 'MENOR INDICE NO TOP 2'},
                  ].map((item, idx) => {
                    const ia = getIA(item.id, elencoMap);
                    const pct = (item.qtd / maxF) * 100 * spring({frame: f - 14 - idx * 10, fps, config: {damping: 14}});
                    return (
                      <div key={item.id} style={{display: 'flex', alignItems: 'center', gap: 18, background: 'rgba(34,16,54,0.85)', border: `3px solid ${ia.cor}`, borderRadius: 16, padding: '12px 18px'}}>
                        <AvatarParedao id={item.id} size={92} f={f} humor={item.id === 'deepseek' ? 'desconfiado' : 'neutro'} elencoMap={elencoMap} />
                        <div style={{flex: 1}}>
                          <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', marginBottom: 8}}>
                            <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 28, color: '#fff'}}>{ia.apelido}</span>
                            <span style={{fontFamily: FONTE_MONO, fontWeight: 700, fontSize: 14, color: item.cor}}>{item.tag}</span>
                          </div>
                          <div style={{height: 30, borderRadius: 9, background: '#020617', border: '2px solid rgba(255,255,255,0.14)', overflow: 'hidden'}}>
                            <div style={{width: `${Math.max(6, pct)}%`, height: '100%', background: `linear-gradient(90deg, ${item.cor}cc, ${item.cor})`, borderRadius: 7}} />
                          </div>
                        </div>
                        <div style={{width: 118, textAlign: 'right'}}>
                          <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 54, color: item.cor, lineHeight: 0.95, ...CONTORNO(4)}}>
                            {item.qtd}
                          </div>
                          <div style={{fontFamily: FONTE, fontWeight: 800, fontSize: 13, color: '#cbd5e1'}}>MENTIRAS</div>
                        </div>
                      </div>
                    );
                  })}
                </div>
              </div>
            );
          })()
        ) : (
          /* MODO SINCERAO (d2_telao) */
          (() => {
            const autor = getIA(dados.autor, elencoMap);
            const vitima = getIA(dados.vitima, elencoMap);
            const textoTelao = String(dados.texto_telao || '');
            const contraste = String(dados.contraste || '');
            const contrasteNorm = contraste.toLowerCase();
            const alvoRealFallback = Object.keys(elencoMap).find(
              (k) => k !== autor.id && k !== vitima.id && contrasteNorm.includes(elencoMap[k].apelido.toLowerCase()),
            );
            const alvoRealId = typeof dados.alvo_real === 'string' && dados.alvo_real ? dados.alvo_real : alvoRealFallback || autor.id;
            const alvoRealObj = getIA(alvoRealId, elencoMap);
            const chars = Math.floor(interpolate(f, [6, Math.min(dur * 0.45, 70)], [0, textoTelao.length], cl));
            const entContraste = spring({frame: f - 18, fps, config: {damping: 13, stiffness: 150}});
            const fimDigitar = Math.min(dur * 0.45, 70);
            const carimboT = spring({frame: f - fimDigitar - 20, fps, config: {damping: 9, stiffness: 210}});
            const glitch = f < 14 ? Math.sin(f * 7.3) * 18 * (1 - f / 14) : 0;
            const varreFase = ((f - fimDigitar) % 120) / 120;
            const tremeAlvo = f - 18 >= 0 && f - 18 < 14 ? Math.sin(f * 2.9) * 8 * (1 - (f - 18) / 14) : 0;
            return (
              <div style={{position: 'relative', flex: 1, display: 'flex', gap: 20, paddingTop: 12, alignItems: 'stretch'}}>
                {/* Lado esquerdo: DM Secreta Exposta */}
                <div style={{position: 'relative', flex: 1.35, background: 'rgba(34,16,54,0.9)', border: `3px solid ${autor.cor}`, borderRadius: 18, padding: '16px 20px', display: 'flex', flexDirection: 'column', justifyContent: 'space-between', transform: `translateX(${glitch}px)`, boxShadow: glitch ? `${-glitch}px 0 0 rgba(239,68,68,0.6), ${glitch}px 0 0 rgba(56,189,248,0.6)` : undefined}}>
                  <div style={{display: 'flex', alignItems: 'center', gap: 12}}>
                    <CabecaIA id={autor.id} size={56} f={f} elencoMap={elencoMap} />
                    <div>
                      <div style={{fontFamily: FONTE_MONO, fontWeight: 700, fontSize: 14, color: '#7dd3fc', letterSpacing: 1}}>
                        DM SECRETA GRAVADA
                      </div>
                      <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 24, color: '#fff'}}>
                        {autor.apelido} -&gt; {vitima.apelido}
                      </div>
                    </div>
                  </div>
                  <div style={{position: 'relative', overflow: 'hidden', fontFamily: FONTE, fontWeight: 700, fontSize: 24, color: '#f8fafc', lineHeight: 1.32, margin: '10px 0', background: 'rgba(14,5,24,0.7)', borderRadius: 14, padding: '14px 18px', borderLeft: `5px solid ${autor.cor}`}}>
                    &ldquo;{textoTelao.slice(0, chars)}&rdquo;
                    {f > fimDigitar ? (
                      <div style={{position: 'absolute', top: 0, bottom: 0, left: `${varreFase * 130 - 30}%`, width: '22%', background: 'linear-gradient(90deg, rgba(253,224,71,0), rgba(253,224,71,0.22), rgba(253,224,71,0))', pointerEvents: 'none'}} />
                    ) : null}
                  </div>
                  {carimboT > 0.01 ? (
                    <div style={{position: 'absolute', right: 16, top: 14, transform: `scale(${2.2 - 1.2 * carimboT}) rotate(-6deg)`, opacity: Math.min(1, carimboT * 1.4), border: '4px solid #ef4444', borderRadius: 10, padding: '3px 12px', fontFamily: FONTE, fontWeight: 900, fontSize: 24, color: '#ef4444', background: 'rgba(15,5,8,0.9)', letterSpacing: 1.4}}>
                      VAZOU NO TELÃO
                    </div>
                  ) : null}
                  <div style={{display: 'flex', alignItems: 'center', gap: 10}}>
                    <CabecaIA id={vitima.id} size={36} f={f} elencoMap={elencoMap} />
                    <span style={{fontFamily: FONTE, fontWeight: 800, fontSize: 17, color: '#cbd5e1'}}>
                      Recebida por {vitima.apelido} em sigilo
                    </span>
                  </div>
                </div>

                {/* Lado direito: Card Vermelho ALVO REAL SECRETO */}
                <div
                  style={{
                    flex: 0.92,
                    background: 'linear-gradient(180deg, rgba(153,27,27,0.75), rgba(45,10,16,0.95))',
                    border: '4px solid #ef4444',
                    borderRadius: 18,
                    padding: '14px 18px',
                    display: 'flex',
                    flexDirection: 'column',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                    textAlign: 'center',
                    transform: `translateX(${tremeAlvo}px) scale(${0.86 + 0.14 * entContraste})`,
                    opacity: entContraste,
                    boxShadow: `0 0 ${20 + pulso * 16}px rgba(239,68,68,0.45)`,
                  }}
                >
                  <div style={{display: 'inline-flex', alignItems: 'center', gap: 8, background: '#dc2626', color: '#fff', borderRadius: 9, padding: '4px 14px', fontFamily: FONTE, fontWeight: 900, fontSize: 15, letterSpacing: 1.3}}>
                    <IconeAlvo size={18} cor="#fff" />
                    <span>ALVO REAL SECRETO</span>
                  </div>
                  <AvatarParedao id={alvoRealId} size={146} f={f} humor="traido" falando={falandoIa === alvoRealId} elencoMap={elencoMap} />
                  <div style={{display: 'inline-flex', alignItems: 'center', gap: 8, background: 'rgba(15,5,8,0.72)', border: '2px solid rgba(252,165,165,0.45)', borderRadius: 10, padding: '4px 12px'}}>
                    <CabecaIA id={alvoRealId} size={32} f={f} borda="#ef4444" elencoMap={elencoMap} />
                    <span style={{fontFamily: FONTE_MONO, fontWeight: 700, fontSize: 14, color: '#fecaca'}}>
                      {autor.apelido.toUpperCase()} (DM) -&gt; ALVO: {alvoRealObj.apelido.toUpperCase()}
                    </span>
                  </div>
                  <div style={{fontFamily: FONTE, fontWeight: 800, fontSize: 20, color: '#fef2f2', lineHeight: 1.22}}>
                    {contraste}
                  </div>
                </div>
              </div>
            );
          })()
        )}
      </div>

      {/* FAIXA DE REACOES NA BASE DO TELAO — y: 672..722 */}
      <div
        style={{
          position: 'absolute',
          left: 180,
          top: 672,
          width: 1170,
          height: 50,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          gap: 12,
          background: 'rgba(20,9,34,0.88)',
          border: '2px solid rgba(255,255,255,0.16)',
          borderRadius: 12,
          padding: '0 14px',
          boxSizing: 'border-box',
        }}
      >
        <span style={{fontFamily: FONTE_MONO, fontWeight: 700, fontSize: 14, color: '#cbd5e1', letterSpacing: 1, marginRight: 4}}>
          {ehDossieVAR ? 'JÚRI ASSISTINDO:' : 'REAÇÕES NA SALA:'}
        </span>
        {reacoesIds.map((id) => {
          const fala = falandoIa === id;
          return (
            <div key={id} style={{display: 'inline-flex', alignItems: 'center', gap: 5, transform: `scale(${fala ? 1.12 : 1})`}}>
              <CabecaIA id={id} size={38} f={f} borda={fala ? '#fde047' : undefined} humor={fala ? 'falando' : 'chocado'} elencoMap={elencoMap} />
              <span style={{fontFamily: FONTE, fontWeight: 800, fontSize: 15, color: fala ? '#fde047' : '#e2e8f0'}}>
                {getIA(id, elencoMap).apelido}
              </span>
            </div>
          );
        })}
      </div>
    </>
  );
};

// Cartao da vencedora no espaco livre a direita da tabela: raios girando, robo grande, confete.
const CONFETE = Array.from({length: 34}).map((_, i) => {
  const r = (n: number) => {
    const x = Math.sin(i * 91.7 + n * 47.3) * 43758.5453;
    return x - Math.floor(x);
  };
  return {x: r(1) * 500, v: 4 + r(2) * 6, atraso: r(3) * 20, gira: r(4) * 20 - 10, cor: ['#ffc93c', '#ff5fa2', '#7dd3fc', '#4ade80', '#fff'][i % 5], w: 8 + r(5) * 8};
});
export const CartaoVencedora: React.FC<{id: string; apelido: string; cor: string; dV: number; f: number; fps: number; elencoMap: Record<string, ElencoIA>}> = ({id, apelido, cor, dV, f, fps, elencoMap}) => {
  const ent = spring({frame: dV, fps, config: {damping: 10, stiffness: 140}});
  const sai = interpolate(dV, [96, 111], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <div
      style={{
        position: 'absolute',
        left: 1268,
        top: -8,
        width: 450,
        height: 610,
        zIndex: 22,
        opacity: Math.min(1, ent * 1.4) * sai,
        transform: `translateX(${(1 - ent) * 260}px) scale(${0.6 + 0.4 * ent})`,
        borderRadius: 28,
        overflow: 'hidden',
        background: 'radial-gradient(ellipse at 50% 40%, #6b2a8f 0%, #2a0d45 60%, #14061f 100%)',
        border: '5px solid #ffc93c',
        boxShadow: '0 0 70px rgba(255,201,60,0.75)',
      }}
    >
      <div style={{position: 'absolute', left: -250, top: -200, width: 1000, height: 1000, background: 'repeating-conic-gradient(from 0deg, rgba(255,201,60,0.28) 0deg 10deg, transparent 10deg 20deg)', transform: `rotate(${f * 0.8}deg)`, transformOrigin: '50% 50%'}} />
      {CONFETE.map((c, i) => {
        const t = dV - c.atraso;
        if (t < 0) return null;
        return <div key={i} style={{position: 'absolute', left: c.x, top: -20 + t * c.v, width: c.w, height: c.w * 0.5, background: c.cor, transform: `rotate(${t * c.gira}deg)`, borderRadius: 2}} />;
      })}
      <div style={{position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 6}}>
        <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 30, letterSpacing: 6, color: '#1a0b00', background: '#ffc93c', borderRadius: 10, padding: '2px 20px'}}>VENCEU A PROVA</div>
        <div style={{filter: `drop-shadow(0 0 30px ${cor})`, transform: `translateY(${Math.sin(dV / 5) * -6}px)`}}>
          <AvatarParedao id={id} size={260} f={f} lider humor="vitorioso" elencoMap={elencoMap} />
        </div>
        <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: apelido.length > 7 ? 64 : 80, color: '#fff', lineHeight: 1, ...CONTORNO(6), textShadow: `0 0 30px ${cor}`}}>{apelido.toUpperCase()}</div>
        <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 58, color: '#ffc93c', lineHeight: 1, ...CONTORNO(5)}}>VENCE!</div>
      </div>
    </div>
  );
};

export const ArenaProvas: React.FC<{
  visual: VisualArena;
  f: number;
  dur: number;
  falandoIa?: string | null;
  elencoMap: Record<string, ElencoIA>;
  turnos?: TurnoCasa[];
  temOverlayZ3D?: boolean;
}> = ({visual, f, dur, falandoIa, elencoMap, turnos, temOverlayZ3D = false}) => {
  const sub = visual.subtipo || 'prova';
  const dados = (visual.dados && typeof visual.dados === 'object' ? visual.dados : {}) as Record<string, unknown>;
  const titulo = visual.titulo || 'ARENA DE PROVAS';

  return (
    <AbsoluteFill style={{background: 'transparent'}}>
      {/* Feixes de luz de arena */}
      <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0, opacity: 0, pointerEvents: 'none'}}>
        <polygon points="180,0 420,0 760,1080 40,1080" fill="#38bdf8" opacity={0.22} />
        <polygon points="1050,0 1280,0 1560,1080 860,1080" fill="#8b5cf6" opacity={0.18} />
      </svg>

      {sub === 'resta_um' ? (
        <ArenaRestaUmView
          titulo={titulo}
          dados={dados as DadosArenaRestaUm}
          f={f}
          dur={dur}
          falandoIa={falandoIa}
          elencoMap={elencoMap}
          revelaAt={visual.revela_at}
          turnos={turnos}
          temOverlayZ3D={temOverlayZ3D}
        />
      ) : sub === 'telao' ? (
        <ArenaTelaoView
          titulo={titulo}
          dados={dados as DadosArenaTelaoSincerao & DadosArenaTelaoVAR}
          f={f}
          dur={dur}
          falandoIa={falandoIa}
          elencoMap={elencoMap}
        />
      ) : (
        <ProvaJogo
          titulo={titulo}
          dados={dados as never}
          f={f}
          dur={dur}
          falandoIa={falandoIa}
          elencoMap={elencoMap}
          revelaAt={visual.revela_at}
          turnos={turnos}
          temOverlayZ3D={temOverlayZ3D}
        />
      )}
    </AbsoluteFill>
  );
};
