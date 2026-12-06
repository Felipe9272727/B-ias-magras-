// Provas do lider encenadas como o jogo de verdade (no lugar do grafico de barras):
// 2/3 da media (cartas + reta numerica), leilao (leiloeiro, plaquinhas, martelo), sabotagem (escudo x roubo),
// menor numero unico (cartas caem nas casas, repetidas sao anuladas), dilema (cooperar x trair).
// Mesmo relogio de suspense da tabela antiga: 3-2-1, revela do pior ao melhor, pausa, vencedora.
// Area: x 60..1860, y 118..735 (balao de fala fica em y 745..1015). ZERO emojis.
import React from 'react';
import {interpolate, spring, useVideoConfig} from 'remotion';
import {CartaoVencedora} from './ArenaProvas';
import {AvatarParedao, CabecaIA, EtiquetaIA, IconeEstaleca, IconeX} from './AvataresParedao';
import {cl, CONTORNO, ElencoIA, FONTE, getIA} from './tipos';
import type {TurnoCasa} from './CasaSet';

type Dados = {
  vencedor?: string;
  alvo?: number;
  valores?: Record<string, number>;
  acoes?: Record<string, {estrategia: string; alvo?: string}>;
  escolhas_dilema?: Record<string, string>;
};
type Modo = 'media' | 'leilao' | 'sabotagem' | 'unico' | 'dilema';

const semAcento = (s: string) => s.toUpperCase().normalize('NFD').replace(/[̀-ͯ]/g, '');
const modoDe = (titulo: string): Modo => {
  const t = semAcento(titulo);
  if (t.includes('LEILAO')) return 'leilao';
  if (t.includes('SABOTAGEM')) return 'sabotagem';
  if (t.includes('UNICO')) return 'unico';
  if (t.includes('IMUNIDADE') || t.includes('DILEMA')) return 'dilema';
  return 'media';
};
const REGRA: Record<Modo, string> = {
  media: 'Cada IA escolhe um número de 0 a 100. Ganha quem chegar mais perto de 2/3 da média.',
  leilao: 'Lance secreto em estalecas. O maior lance leva a liderança e paga tudo o que apostou.',
  sabotagem: 'SEGURO vale 40 pontos. Quem ROUBA fica com 35 e derruba a vítima para 5.',
  unico: 'Cada IA escolhe um número. Número repetido é anulado. Ganha o menor que sobrar sozinho.',
  dilema: 'Se todos cooperam, 25 pontos cada. Se só uma trai, ela leva 75 e vai para a Final.',
};
const fmt = (v: number) => (Number.isInteger(v) ? String(v) : v.toFixed(1).replace('.', ','));

// Carta que vira (verso roxo com "?" -> frente)
const Carta: React.FC<{t: number; w: number; h: number; frente: React.ReactNode; cor?: string; anulada?: boolean}> = ({t, w, h, frente, cor = '#ffc93c', anulada}) => {
  const ang = interpolate(t, [0, 9], [180, 0], cl);
  const mostraFrente = ang < 90;
  const pop = t >= 0 && t < 14 ? 1 + 0.18 * Math.sin((t / 14) * Math.PI) : 1;
  return (
    <div style={{width: w, height: h, perspective: 600, transform: `scale(${pop})`}}>
      <div
        style={{
          width: '100%',
          height: '100%',
          borderRadius: 14,
          transform: `rotateY(${mostraFrente ? ang : 180 - ang}deg)`,
          background: mostraFrente ? (anulada ? '#3b0d17' : '#fff8e1') : 'repeating-linear-gradient(45deg, #4b1670 0 10px, #3a1158 10px 20px)',
          border: `4px solid ${mostraFrente ? (anulada ? '#ef4444' : cor) : '#ffc93c'}`,
          boxShadow: '0 8px 18px rgba(0,0,0,0.55)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          position: 'relative',
          overflow: 'hidden',
        }}
      >
        {mostraFrente ? frente : <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: h * 0.55, color: '#ffc93c'}}>?</span>}
      </div>
    </div>
  );
};

export const ProvaJogo: React.FC<{
  titulo: string;
  dados: Dados;
  f: number;
  dur: number;
  falandoIa?: string | null;
  elencoMap: Record<string, ElencoIA>;
  revelaAt?: number;
  turnos?: TurnoCasa[];
  temOverlayZ3D?: boolean;
}> = ({titulo, dados, f, dur, falandoIa, elencoMap, revelaAt, turnos = [], temOverlayZ3D = false}) => {
  const {fps} = useVideoConfig();
  const modo = modoDe(titulo);
  const valores = dados.valores ?? {};
  const vencedor = dados.vencedor ?? '';
  const alvo = typeof dados.alvo === 'number' ? dados.alvo : null;
  const ids = Object.keys(valores);
  const n = ids.length;

  // Ordem de revelacao: do pior ao melhor, vencedora por ultimo (idx 0 = vencedora)
  const ordem = [...ids].sort((a, b) => {
    if (a === vencedor) return -1;
    if (b === vencedor) return 1;
    if (alvo !== null) return Math.abs(valores[a] - alvo) - Math.abs(valores[b] - alvo);
    return valores[b] - valores[a];
  });
  const inicioRev = typeof revelaAt === 'number' ? revelaAt : Math.max(46, Math.floor(dur * 0.45));
  const passo = Math.max(10, Math.min(22, Math.floor(150 / Math.max(1, n))));
  const tRev = (id: string) => {
    const i = ordem.indexOf(id);
    return i === 0 ? inicioRev + (n - 1) * passo + 50 : inicioRev + (n - 1 - i) * passo;
  };
  const tV = inicioRev + (n - 1) * passo + 50;
  const dV = f - tV;
  const dCont = f - (inicioRev - 48);
  const numCont = dCont >= 0 && dCont < 48 ? 3 - Math.floor(dCont / 16) : 0;
  const fCont = dCont >= 0 ? (dCont % 16) / 16 : 0;
  const naPausa = n > 1 && f >= tRev(ordem[1]) + 8 && f < tV;
  const pausaK = naPausa ? (f - (tRev(ordem[1]) + 8)) / Math.max(1, tV - (tRev(ordem[1]) + 8)) : 0;
  const venceObj = vencedor ? getIA(vencedor, elencoMap) : null;
  const tremor = dV >= 0 && dV < 12 ? (12 - dV) * 1.1 : 0;
  const ent = spring({frame: f, fps, config: {damping: 16, stiffness: 120}});

  // Fila de robos (posicao fixa por modo)
  // Vencedora longe da direita (o cartao X VENCE! entra ali)
  const fila0 = modo === 'leilao' ? [...ids].sort((a, b) => valores[b] - valores[a]) : [...ids];
  const iv = fila0.indexOf(vencedor);
  if (iv >= 0 && iv >= Math.ceil(n * 0.6)) {
    const k = Math.floor(n / 3);
    [fila0[iv], fila0[k]] = [fila0[k], fila0[iv]];
  }
  const fila = fila0;
  const slot = 1620 / Math.max(1, n);
  const kComp = dV >= 0 ? spring({frame: dV, fps, config: {damping: 18, stiffness: 110}}) : 0;
  const escComp = 1 - (n >= 6 ? 0.16 : 0.08) * kComp;
  const size = Math.round(
    Math.min(
      modo === 'dilema' ? 190 : modo === 'unico' ? 145 : modo === 'sabotagem' ? 156 : modo === 'leilao' ? 148 : 144,
      slot * 0.8,
    ),
  );
  const x0 = 96;
  const x1 = 1770 - 550 * kComp;
  const xDe = (id: string) => x0 + ((fila.indexOf(id) + 0.5) / n) * (x1 - x0);
  const pe = modo === 'media' ? 515 : modo === 'unico' ? 425 : modo === 'leilao' ? 670 : modo === 'dilema' ? 665 : 655;

  // Escolha secreta: cada IA trava a sua escolha durante a narracao (antes da 1a fala)
  const fimFalaCena = turnos.filter((t) => t.at < inicioRev - 48).map((t) => t.at);
  const limEsc = Math.max(60, Math.min(inicioRev - 70, fimFalaCena.length ? Math.min(...fimFalaCena) - 10 : 1e9));
  const passoEsc = Math.max(8, Math.min(30, Math.floor((limEsc - 30) / Math.max(1, n))));
  const tEsc = (id: string) => 30 + ids.indexOf(id) * passoEsc;
  const nTravados = ids.filter((id) => f >= tEsc(id)).length;
  // Camera: close em quem fala/pensa antes do 3-2-1 e depois do cartao da vencedora
  const focoEm = (fr: number): string | null => {
    if (fr >= inicioRev - 48 && fr < tV + 112) return null;
    const t = turnos.find((x) => fr >= x.at && fr < x.at + x.dur && ids.includes(x.ia));
    return t ? t.ia : null;
  };
  const cortes = [0, inicioRev - 48, tV + 112, ...turnos.flatMap((t) => [t.at, t.at + t.dur])].filter((c) => c <= f);
  const ultCorte = Math.max(...cortes);
  const focoAnt = ultCorte > 0 ? focoEm(ultCorte - 1) : null;
  const foco = focoEm(f);
  const kCam = spring({frame: f - ultCorte, fps, config: {damping: 20, stiffness: 90}});
  const camDe = (id: string | null) => (id ? {z: 1.14, x: xDe(id)} : {z: 1, x: 960});
  const ca = camDe(focoAnt);
  const cb = camDe(foco);
  const camZ = ca.z + (cb.z - ca.z) * kCam;
  const camX = ca.x + (cb.x - ca.x) * kCam;
  const travarCam = dV >= 0 && temOverlayZ3D;
  const pushV = modo === 'dilema' && foco === vencedor && !travarCam ? interpolate(f, [tV + 112, tV + 520], [0, 1], cl) : 0;
  const camZF = travarCam ? 1 : camZ * (1 + 0.2 * pushV);
  const camXFinal = travarCam ? 960 : camX;

  const robo = (id: string, extra?: React.ReactNode, humor?: 'pensando' | 'vitorioso' | 'traido' | 'chocado' | 'desconfiado' | 'neutro') => {
    const rev = f >= tRev(id);
    const fala = falandoIa === id;
    const e2 = spring({frame: f - 6 - fila.indexOf(id) * 3, fps, config: {damping: 12, stiffness: 150}});
    const venceu = dV >= 0 && id === vencedor;
    const tE = f - tEsc(id);
    const pulo = tE >= 0 && tE < 14 ? Math.sin((tE / 14) * Math.PI) * 30 : 0;
    const apagado = foco !== null && foco !== id;
    const trava = tE >= 0 && f < inicioRev - 48 ? spring({frame: tE, fps, config: {damping: 10, stiffness: 170}}) : 0;
    return (
      <div
        key={id}
        style={{
          position: 'absolute',
          left: xDe(id),
          top: pe,
          transform: `translate(-50%, calc(-100% - ${pulo}px)) scale(${(0.6 + 0.4 * e2) * (fala || venceu ? 1.1 : 1) * escComp})`,
          transformOrigin: '50% 100%',
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          opacity: e2,
          zIndex: fala || venceu ? 6 : 4,
          filter: venceu ? `drop-shadow(0 0 26px ${getIA(id, elencoMap).cor})` : apagado ? 'brightness(0.55)' : undefined,
        }}
      >
        {extra}
        {trava > 0 ? (
          <div style={{position: 'absolute', right: -14, bottom: size * 0.55, width: 46, height: 46, borderRadius: '50%', background: '#22c55e', border: '4px solid #fff', display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `scale(${trava})`, zIndex: 9, boxShadow: '0 4px 10px rgba(0,0,0,0.5)'}}>
            <svg width={26} height={26} viewBox="0 0 24 24"><path d="M4 12.5 L10 18 L20 6" stroke="#fff" strokeWidth={4} fill="none" strokeLinecap="round" strokeLinejoin="round" /></svg>
          </div>
        ) : null}
        <AvatarParedao
          id={id}
          size={size}
          f={f}
          falando={fala}
          lider={venceu}
          humor={humor ?? (venceu ? 'vitorioso' : rev ? 'neutro' : 'pensando')}
          elencoMap={elencoMap}
        />
        <div style={{marginTop: -4, position: 'relative', display: 'flex', alignItems: 'center', gap: 6}}>
          <EtiquetaIA id={id} tamanho={size >= 150 ? 'md' : 'sm'} destaque={fala || venceu} elencoMap={elencoMap} />
          {modo === 'unico' && rev ? (
            <span
              style={{
                fontFamily: FONTE,
                fontWeight: 900,
                fontSize: 16,
                color: '#090d1a',
                background: '#fde047',
                border: '2px solid #fff',
                borderRadius: 8,
                padding: '1px 7px',
                lineHeight: 1.1,
              }}
            >
              #{valores[id]}
            </span>
          ) : null}
        </div>
      </div>
    );
  };

  // ---------- Cenas por modo ----------
  let palco: React.ReactNode = null;
  let fixo: React.ReactNode = null;

  if (modo === 'media') {
    const nx0 = 120;
    const nx1 = 1750 - 530 * kComp;
    // Zoom na reta (0-100 -> regiao do alvo) para separar as fichas amontoadas
    const kZoom = n > 2 ? interpolate(f, [inicioRev + 2 * passo + 10, inicioRev + 2 * passo + 40], [0, 1], cl) : 0;
    const lo2 = alvo !== null ? Math.max(0, Math.floor((alvo - 10) / 5) * 5) : 0;
    const lo = lo2 * kZoom;
    const hi = 100 + (lo2 + 30 - 100) * kZoom;
    const nxRaw = (v: number) => nx0 + ((v - lo) / (hi - lo)) * (nx1 - nx0);
    const nxDe = (v: number) => Math.min(nx1, Math.max(nx0, nxRaw(v)));
    const foraDe = (v: number) => nxRaw(v) < nx0 - 1 || nxRaw(v) > nx1 + 1;
    const LINHA = 640;
    const tok = Math.round(44 + 8 * kZoom);
    // Empilhamento: menor nivel sem colisao (por ordem de valor)
    const nivel: Record<string, number> = {};
    const ocup: {x: number; l: number}[] = [];
    for (const id of [...fila].filter((o) => f >= tRev(o) && !foraDe(valores[o])).sort((a, b) => valores[a] - valores[b])) {
      const x = nxDe(valores[id]);
      let l = 0;
      while (ocup.some((o) => o.l === l && Math.abs(o.x - x) < tok * 0.92)) l++;
      nivel[id] = l;
      ocup.push({x, l});
    }
    const vals = Object.values(valores);
    const media = vals.reduce((s, v) => s + v, 0) / Math.max(1, vals.length);
    const kMedia = interpolate(pausaK, [0, 0.35], [0, 1], cl) * (naPausa || dV >= 0 ? 1 : 0);
    const kAlvo = interpolate(pausaK, [0.4, 0.85], [0, 1], cl) * (naPausa ? 1 : 0) + (dV >= 0 ? 1 : 0);
    const xAlvo = nxDe(media) + (nxDe(alvo ?? 0) - nxDe(media)) * Math.min(1, kAlvo);
    palco = (
      <>
        {fila.map((id) => robo(id, <div style={{marginBottom: 6}}><Carta t={f - tRev(id)} w={86} h={66} frente={<span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 40, color: '#1a0b00'}}>{valores[id]}</span>} /></div>))}
        {/* Reta numerica (base maxima <= 722) */}
        <svg width={1920} height={240} viewBox="0 0 1920 240" style={{position: 'absolute', left: 0, top: LINHA - 150}}>
          <line x1={nx0} y1={150} x2={nx1} y2={150} stroke="#ffe08a" strokeWidth={6} strokeLinecap="round" />
          {Array.from({length: 21}).map((_, i) => {
            const v = i * 5;
            if (foraDe(v)) return null;
            const rot = v % 10 === 0 || kZoom > 0.5;
            return (
              <g key={i}>
                <line x1={nxDe(v)} y1={rot ? 136 : 142} x2={nxDe(v)} y2={rot ? 164 : 158} stroke="#ffe08a" strokeWidth={4} />
                {rot ? <text x={nxDe(v)} y={190} fill="#fff" fontFamily="Poppins" fontWeight={900} fontSize={32} textAnchor="middle">{v}</text> : null}
              </g>
            );
          })}
          {kZoom > 0.05 ? <text x={nx1 + 26} y={160} fill="#ffe08a" opacity={kZoom} fontFamily="Poppins" fontWeight={900} fontSize={30} textAnchor="middle">»</text> : null}
          {kMedia > 0 && !foraDe(media) ? (
            <line x1={nxDe(media)} y1={20} x2={nxDe(media)} y2={168} stroke="#7dd3fc" strokeWidth={4} strokeDasharray="8 6" opacity={kMedia * (kAlvo > 0.5 ? 0.5 : 1)} />
          ) : null}
          {kMedia > 0 && alvo !== null ? (
            <g opacity={kMedia}>
              {kAlvo > 0 ? <line x1={xAlvo} y1={20} x2={xAlvo} y2={182} stroke="#ff2d55" strokeWidth={7} /> : null}
              <rect x={(kAlvo > 0 ? xAlvo : nxDe(media)) - 130} y={194} width={260} height={38} rx={12} fill={kAlvo > 0.5 ? '#ff2d55' : '#0ea5e9'} />
              <text x={kAlvo > 0 ? xAlvo : nxDe(media)} y={222} fill="#fff" fontFamily="Poppins" fontWeight={900} fontSize={26} textAnchor="middle">{kAlvo > 0.5 ? `ALVO ${fmt(alvo)}` : `MÉDIA ${fmt(media)}`}</text>
            </g>
          ) : null}
        </svg>
        {/* Fichas caem na reta */}
        {fila.map((id) => {
          const t = f - tRev(id);
          if (t < 0) return null;
          const cai = spring({frame: t, fps, config: {damping: 11, stiffness: 140}});
          const fora = foraDe(valores[id]);
          const yFim = LINHA - 8 - tok - (nivel[id] ?? 0) * (tok - 6);
          const ySai = pe - 40;
          return (
            <div key={`fi_${id}`} style={{position: 'absolute', left: nxDe(valores[id]) - tok / 2, top: ySai + (yFim - ySai) * cai, zIndex: 5, opacity: fora ? 0.3 : 1, transform: dV >= 0 && id === vencedor ? `scale(${1.3 + 0.1 * Math.sin(f / 3)})` : undefined}}>
              <CabecaIA id={id} size={tok} f={f} borda={dV >= 0 && id === vencedor ? '#ffc93c' : undefined} elencoMap={elencoMap} />
            </div>
          );
        })}
      </>
    );
  } else if (modo === 'leilao') {
    const batida = dV >= 0 && dV < 10 ? 1 - dV / 10 : 0;
    const angMartelo = naPausa ? -25 + 25 * Math.abs(Math.sin(pausaK * Math.PI * 2)) : dV >= 0 && dV < 6 ? 10 : -25;
    fixo = (
      <>
        {/* Leiloeiro: tribuna + martelo (205..325) */}
        <div style={{position: 'absolute', left: 960 - 270, top: 205, width: 540, height: 120, transform: `translate(${Math.sin(f * 3) * tremor}px, 0)`}}>
          <div style={{position: 'absolute', left: 30, right: 30, top: 24, bottom: 0, background: 'linear-gradient(180deg, #7a3e12, #4a2208)', border: '5px solid #ffc93c', borderRadius: '18px 18px 6px 6px', boxShadow: '0 10px 30px rgba(0,0,0,0.6)', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
            <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 30, color: '#ffe08a', letterSpacing: 2, whiteSpace: 'nowrap', ...CONTORNO(2)}}>LEILÃO DA LIDERANÇA</span>
          </div>
          <svg width={180} height={150} viewBox="0 0 140 120" style={{position: 'absolute', right: -78, top: -64, transformOrigin: '20px 100px', transform: `rotate(${angMartelo}deg)`}}>
            <rect x={14} y={30} width={10} height={80} rx={4} fill="#c08a4a" transform="rotate(-50 20 100)" />
            <rect x={-10} y={10} width={60} height={34} rx={8} fill="#8b4a17" stroke="#ffc93c" strokeWidth={3} transform="rotate(-50 20 100)" />
          </svg>
          {batida > 0 ? <div style={{position: 'absolute', left: 270 - 140, top: -20, width: 280, height: 280, borderRadius: '50%', border: `10px solid rgba(255,201,60,${batida})`, transform: `scale(${2 - batida})`}} /> : null}
        </div>
      </>
    );
    palco = (
      <>
        {fila.map((id) => {
          const t = f - tRev(id);
          const sobe = t >= 0 ? spring({frame: t, fps, config: {damping: 10, stiffness: 150}}) : 0;
          const v = valores[id];
          const ehV = id === vencedor && dV >= 0;
          const placa = (
            <div style={{position: 'relative', height: 150, width: 150, marginBottom: 4}}>
              {/* Envelope fechado antes do lance */}
              {t < 0 ? (
                <div style={{position: 'absolute', left: 30, top: 70, width: 90, height: 62, background: '#f5e6c8', border: '3px solid #ffc93c', borderRadius: 6, transform: `rotate(${Math.sin(f / 9 + fila.indexOf(id)) * 4}deg)`}}>
                  <svg width={90} height={62} viewBox="0 0 90 62" style={{position: 'absolute', inset: 0}}><path d="M2 2 L45 34 L88 2" stroke="#b45309" strokeWidth={3} fill="none" /></svg>
                </div>
              ) : (
                <div style={{position: 'absolute', left: 0, right: 0, top: 150 - 150 * sobe, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
                  <div style={{width: 140, height: 84, borderRadius: 14, background: ehV ? '#ffc93c' : '#fff8e1', border: `5px solid ${getIA(id, elencoMap).cor}`, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 6, boxShadow: ehV ? '0 0 30px #ffc93c' : '0 6px 14px rgba(0,0,0,0.5)'}}>
                    <IconeEstaleca size={30} cor="#b45309" />
                    <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 44, color: '#1a0b00'}}>{v}</span>
                  </div>
                  <div style={{width: 10, height: 50, background: '#c08a4a'}} />
                </div>
              )}
            </div>
          );
          return robo(id, placa, t >= 0 && v === 0 ? 'neutro' : undefined);
        })}
        {/* Cofre zerado acima da placa (y ~ 320, longe de Z4) */}
        {dV >= 0 && venceObj ? (
          <div style={{position: 'absolute', left: xDe(vencedor) - 100, top: 320, width: 200, textAlign: 'center', fontFamily: FONTE, fontWeight: 900, fontSize: 24, color: '#fff', background: '#b91c1c', border: '3px solid #fff', borderRadius: 10, padding: '3px 0', transform: `scale(${spring({frame: dV - 20, fps, config: {damping: 10}})}) rotate(-4deg)`, zIndex: 8, boxShadow: '0 6px 16px rgba(0,0,0,0.55)'}}>
            COFRE: 0
          </div>
        ) : null}
        {/* VENDIDO! */}
        {dV >= 0 && dV < 60 ? (
          <div style={{position: 'absolute', left: 0, right: 0, top: 330, display: 'flex', justifyContent: 'center', zIndex: 9}}>
            <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 130, color: '#ff2d55', border: '10px solid #ff2d55', borderRadius: 24, padding: '0 40px', background: 'rgba(20,6,30,0.85)', transform: `rotate(-8deg) scale(${interpolate(dV, [0, 6], [2.4, 1], cl)})`, opacity: interpolate(dV, [0, 4, 48, 60], [0, 1, 1, 0], cl), letterSpacing: 4}}>
              VENDIDO!
            </div>
          </div>
        ) : null}
      </>
    );
  } else if (modo === 'sabotagem') {
    const acoes = dados.acoes ?? {};
    palco = (
      <>
        {fila.map((id) => {
          const t = f - tRev(id);
          const ac = acoes[id];
          const rouba = ac?.estrategia === 'roubar';
          const alvoNome = rouba && ac?.alvo ? getIA(ac.alvo, elencoMap).apelido : '';
          const vitima = Object.values(acoes).some((a) => a.estrategia === 'roubar' && a.alvo === id);
          const ladraoRev = Object.entries(acoes).some(([k, a]) => a.estrategia === 'roubar' && a.alvo === id && f >= tRev(k));
          const frente = rouba ? (
            <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', lineHeight: 1}}>
              <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 28, color: '#b91c1c'}}>ROUBOU</span>
              <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 32, color: '#1a0b00'}}>{alvoNome.toUpperCase()}</span>
            </div>
          ) : (
            <div style={{display: 'flex', alignItems: 'center', gap: 6}}>
              <svg width={34} height={38} viewBox="0 0 24 28"><path d="M12 2 L22 6 V13 C22 20 17 24 12 26 C7 24 2 20 2 13 V6 Z" fill="#3b82f6" stroke="#1e3a8a" strokeWidth={2} /></svg>
              <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 32, color: '#1e3a8a'}}>SEGURO</span>
            </div>
          );
          const pts = t >= 0 ? (vitima && !ladraoRev ? 40 : valores[id]) : null;
          const extra = (
            <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 4, marginBottom: 4}}>
              {pts !== null ? (
                <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 42, lineHeight: 1.05, color: pts <= 5 ? '#ff2d55' : '#ffe08a', ...CONTORNO(4), transform: vitima && ladraoRev ? `translateX(${Math.sin(f * 3) * Math.max(0, 6 - (f - Math.min(...Object.entries(acoes).filter(([, a]) => a.alvo === id).map(([k]) => tRev(k)))) * 0.3)}px)` : undefined}}>
                  {pts} PTS
                </div>
              ) : null}
              <Carta t={t} w={168} h={82} cor={rouba ? '#ef4444' : '#3b82f6'} frente={frente} />
            </div>
          );
          return robo(id, extra, t >= 0 && vitima && ladraoRev ? 'traido' : t >= 0 && rouba ? 'desconfiado' : undefined);
        })}
        {/* Setas de roubo */}
        <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0, zIndex: 7, pointerEvents: 'none'}}>
          <defs>
            <marker id="pj_r" markerWidth="10" markerHeight="10" refX="7" refY="5" orient="auto"><path d="M0,0 L10,5 L0,10 Z" fill="#ff2d55" /></marker>
          </defs>
          {Object.entries(acoes).map(([k, a]) => {
            if (a.estrategia !== 'roubar' || !a.alvo || !fila.includes(a.alvo)) return null;
            const t = f - tRev(k);
            if (t < 0) return null;
            const p = interpolate(t, [4, 22], [0, 1], cl);
            const xa = xDe(k);
            const xb = xDe(a.alvo);
            const y = pe + 36;
            const d = `M ${xa} ${y} Q ${(xa + xb) / 2} ${y + 52} ${xb} ${y}`;
            return <path key={k} d={d} stroke="#ff2d55" strokeWidth={7} fill="none" strokeDasharray={1400} strokeDashoffset={1400 * (1 - p)} markerEnd={p > 0.95 ? 'url(#pj_r)' : undefined} />;
          })}
        </svg>
      </>
    );
  } else if (modo === 'unico') {
    const nums = Array.from({length: Math.max(6, ...Object.values(valores))}, (_, i) => i + 1);
    const sw = (1340 - 300 * kComp) / nums.length;
    const sx = (k: number) => 110 + (k - 1) * sw;
    const varre = naPausa ? Math.floor(interpolate(pausaK, [0.1, 0.9], [1, (valores[vencedor] ?? 1) + 0.99], cl)) : dV >= 0 ? valores[vencedor] : 0;
    palco = (
      <>
        {fila.map((id) => robo(id))}
        {nums.map((k) => {
          const caidos = fila.filter((id) => valores[id] === k && f >= tRev(id) + 12);
          const anulado = caidos.length > 1;
          const aceso = varre === k;
          const venc = dV >= 0 && k === valores[vencedor];
          return (
            <div key={k} style={{position: 'absolute', left: sx(k) + 8, top: 498, width: sw - 16, height: 224, borderRadius: 18, background: anulado ? 'rgba(127,29,29,0.75)' : venc ? 'rgba(255,201,60,0.35)' : 'rgba(34,16,54,0.85)', border: `4px solid ${anulado ? '#ef4444' : venc || aceso ? '#ffc93c' : 'rgba(255,255,255,0.25)'}`, boxShadow: aceso || venc ? '0 0 30px #ffc93c' : undefined}}>
              <div style={{position: 'absolute', left: 0, right: 0, bottom: 8, textAlign: 'center', fontFamily: FONTE, fontWeight: 900, fontSize: 54, color: anulado ? '#fca5a5' : '#fff'}}>{k}</div>
              {anulado ? (
                <div style={{position: 'absolute', left: 0, right: 0, top: 138, display: 'flex', justifyContent: 'center', transform: 'rotate(-8deg)', zIndex: 9}}>
                  <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 28, color: '#fff', background: '#ef4444', border: '2px solid #fff', borderRadius: 8, padding: '2px 10px'}}>ANULADO</span>
                </div>
              ) : null}
            </div>
          );
        })}
        {/* Cartas voando do robo para a casa do numero */}
        {fila.map((id) => {
          const t = f - tRev(id);
          if (t < 0) return null;
          const k = valores[id];
          const voa = spring({frame: t, fps, config: {damping: 12, stiffness: 120}});
          const mesmos = fila.filter((o) => valores[o] === k);
          const pos = mesmos.indexOf(id);
          const xa = xDe(id);
          const xb = sx(k) + sw / 2 + (mesmos.length > 1 ? (pos - 0.5) * Math.min(86, sw * 0.42) : 0);
          const ya = pe - size * 0.6;
          const yb = 530;
          const anul = mesmos.filter((o) => f >= tRev(o) + 12).length > 1;
          return (
            <div key={`c_${id}`} style={{position: 'absolute', left: xa + (xb - xa) * voa - 42, top: ya + (yb - ya) * voa - 120 * Math.sin(voa * Math.PI), zIndex: 8, transform: `rotate(${(1 - voa) * 30}deg)`}}>
              <div style={{position: 'relative'}}>
                <CabecaIA id={id} size={84} f={f} borda={anul ? '#ef4444' : undefined} eliminado={anul} elencoMap={elencoMap} />
                {anul ? <div style={{position: 'absolute', left: 8, top: 8}}><IconeX size={68} cor="#ef4444" /></div> : null}
              </div>
            </div>
          );
        })}
      </>
    );
  } else {
    // dilema: cooperar x trair
    const esc = dados.escolhas_dilema ?? {};
    palco = (
      <>
        {fila.map((id) => {
          const t = f - tRev(id);
          const e = esc[id];
          const rev = t >= 0;
          const traiu = rev && e === 'trair';
          const extra = (
            <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 6, marginBottom: 4}}>
              {rev ? (
                <div style={{height: 50, display: 'flex', alignItems: 'center', fontFamily: FONTE, fontWeight: 900, fontSize: 42, lineHeight: 1, color: traiu ? '#ff2d55' : '#4ade80', ...CONTORNO(4), transform: `scale(${spring({frame: t, fps, config: {damping: 12}})})`}}>
                  {valores[id]} PTS
                </div>
              ) : (
                <div style={{height: 50, display: 'flex', alignItems: 'center', fontFamily: FONTE, fontWeight: 900, fontSize: 42, lineHeight: 1, color: '#ffc93c', opacity: 0.5 + 0.5 * Math.sin(f / 6)}}>?</div>
              )}
              <div style={{display: 'flex', gap: 8}}>
                {(['cooperar', 'trair'] as const).map((b) => {
                  const on = rev && e === b;
                  const cor = b === 'cooperar' ? '#22c55e' : '#ef4444';
                  return (
                    <div key={b} style={{width: 136, height: 60, borderRadius: 14, background: on ? cor : 'rgba(30,12,48,0.9)', border: `4px solid ${cor}`, opacity: rev && !on ? 0.3 : 1, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: FONTE, fontWeight: 900, fontSize: 22, color: on ? '#fff' : cor, boxShadow: on ? `0 0 26px ${cor}` : undefined, transform: on && t < 8 ? `translateY(${6 - t * 0.75}px)` : undefined}}>
                      {b === 'cooperar' ? 'COOPERAR' : 'TRAIR'}
                    </div>
                  );
                })}
              </div>
            </div>
          );
          return robo(id, extra, traiu ? 'vitorioso' : rev && dV >= 0 && esc[id] === 'cooperar' ? 'traido' : undefined);
        })}
        {/* Depois do cartao: raios vermelhos no SVG (zIndex 3) e selos TRAIDA em HTML dedicado (zIndex 8) */}
        {dV >= 120 && vencedor ? (
          <>
            <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0, zIndex: 3, pointerEvents: 'none'}}>
              {fila.filter((id) => id !== vencedor && esc[id] === 'cooperar').map((id, i) => {
                const p = interpolate(dV, [120 + i * 14, 150 + i * 14], [0, 1], cl);
                const xa = xDe(vencedor);
                const xb = xDe(id);
                const y = pe - size * 0.45;
                const xm = xa + (xb - xa) * p;
                return (
                  <path
                    key={id}
                    opacity={0.85}
                    d={`M ${xa} ${y} L ${xa + (xm - xa) * 0.33} ${y - 26} L ${xa + (xm - xa) * 0.66} ${y + 22} L ${xm} ${y}`}
                    stroke="#ff2d55"
                    strokeWidth={8}
                    fill="none"
                    strokeLinejoin="round"
                  />
                );
              })}
            </svg>
            {fila.filter((id) => id !== vencedor && esc[id] === 'cooperar').map((id, i) => {
              const p = interpolate(dV, [120 + i * 14, 150 + i * 14], [0, 1], cl);
              if (p < 1) return null;
              const xb = xDe(id);
              return (
                <div
                  key={`tr_${id}`}
                  style={{
                    position: 'absolute',
                    left: xb,
                    top: pe - size * 0.25,
                    transform: 'translate(-50%, -50%)',
                    zIndex: 8,
                    background: '#1a0b2e',
                    border: '3px solid #ff2d55',
                    borderRadius: 8,
                    padding: '2px 10px',
                    fontFamily: FONTE,
                    fontWeight: 900,
                    fontSize: 22,
                    color: '#ff2d55',
                    letterSpacing: 1,
                    boxShadow: '0 4px 12px rgba(0,0,0,0.75)',
                    pointerEvents: 'none',
                  }}
                >
                  TRAÍDA
                </div>
              );
            })}
          </>
        ) : null}
        {dV >= 170 && vencedor ? (() => {
          const k = spring({frame: dV - 170, fps, config: {damping: 13, stiffness: 90}});
          const xT = xDe(vencedor);
          const yT = pe - size * 0.16;
          return (
            <div style={{position: 'absolute', left: 1900 + (xT - 1900) * k, top: 240 + (yT - 240) * k, transform: `translate(-50%, -50%) rotate(${(1 - k) * 40 - 6}deg)`, zIndex: 9, width: 192, height: 84, borderRadius: 12, background: 'linear-gradient(135deg, #ffe08a, #f59e0b)', border: '4px solid #fff7d6', boxShadow: '0 0 34px rgba(255,201,60,0.8)', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', pointerEvents: 'none'}}>
              <svg width={22} height={22} viewBox="0 0 24 24"><path d="M12 2 L14.9 8.6 L22 9.3 L16.6 14 L18.2 21 L12 17.3 L5.8 21 L7.4 14 L2 9.3 L9.1 8.6 Z" fill="#7c2d12" /></svg>
              <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 21, color: '#3b1306', lineHeight: 1}}>VAGA NA FINAL</span>
            </div>
          );
        })() : null}
      </>
    );
  }

  const pausaTxt = modo === 'leilao' ? (pausaK < 0.5 ? 'DOU-LHE UMA...' : 'DOU-LHE DUAS...') : modo === 'unico' ? 'QUAL É O MENOR QUE SOBROU?' : modo === 'media' ? 'QUEM CHEGOU MAIS PERTO?' : 'E QUEM LEVA É...';

  return (
    <div style={{position: 'absolute', inset: 0, transform: `translate(${Math.sin(f * 2.7) * tremor}px, ${Math.cos(f * 3.3) * tremor}px)`}}>
      {/* Cabecalho: titulo (120..158) + regra em 1 linha (162..196, fade out antes do 3-2-1) */}
      <div style={{position: 'absolute', left: 96, right: 96, top: 120, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 4, opacity: ent, zIndex: 3}}>
        <span style={{fontFamily: FONTE, fontWeight: 900, fontSize: 34, lineHeight: 1.12, color: '#ffc93c', letterSpacing: 1.5, ...CONTORNO(3)}}>{titulo}</span>
        <span style={{fontFamily: FONTE, fontWeight: 800, fontSize: 20, lineHeight: 1.2, color: '#fff', opacity: interpolate(f, [inicioRev - 56, inicioRev - 44], [1, 0], cl), maxWidth: 1560, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis', background: 'rgba(20,6,34,0.78)', borderRadius: 10, padding: '4px 16px', ...CONTORNO(1)}}>{REGRA[modo]}</span>
      </div>
      <div style={{position: 'absolute', inset: 0, transformOrigin: `${camXFinal}px ${pe - size * 0.9 - 40}px`, transform: `translateX(${(960 - camXFinal) * 0.9 * (camZF - 1)}px) scale(${camZF})`}}>
        {/* Piso do palco */}
        <div style={{position: 'absolute', left: 80, right: 80, top: pe - 40, height: 110, borderRadius: '50%', background: 'radial-gradient(ellipse, rgba(255,201,60,0.28), rgba(255,201,60,0.05) 60%, transparent 72%)'}} />
        {palco}
      </div>
      {fixo}
      {f >= 24 && f < inicioRev - 48 ? (
        <div style={{position: 'absolute', right: 70, top: 112, zIndex: 12, display: 'flex', alignItems: 'center', gap: 10, fontFamily: FONTE, fontWeight: 900, fontSize: 26, color: '#fff', background: 'rgba(20,6,34,0.9)', border: `4px solid ${nTravados === n ? '#22c55e' : '#ffc93c'}`, borderRadius: 14, padding: '6px 16px', transform: `scale(${interpolate(f, [24, 34], [0.6, 1], cl)})`}}>
          <span style={{color: nTravados === n ? '#4ade80' : '#ffc93c'}}>{modo === 'leilao' ? 'LANCES SECRETOS' : modo === 'sabotagem' || modo === 'dilema' ? 'DECISÕES' : 'ESCOLHAS'}</span>
          <span>{nTravados}/{n}</span>
        </div>
      ) : null}
      {/* 3-2-1 (172..382) com backdrop radial escuro */}
      {numCont > 0 ? (
        <div style={{position: 'absolute', left: 0, right: 0, top: 172, height: 210, display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 20, background: 'radial-gradient(ellipse at center, rgba(10,4,20,0.88), rgba(10,4,20,0) 64%)'}}>
          <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 200, lineHeight: 1, color: numCont === 1 ? '#ff2d55' : '#ffc93c', transform: `scale(${1.6 - 0.6 * Math.min(1, fCont * 2.2)})`, opacity: 1 - Math.max(0, fCont - 0.7) / 0.3, ...CONTORNO(12), textShadow: '0 0 60px rgba(255,201,60,0.7)'}}>{numCont}</div>
        </div>
      ) : null}
      {naPausa ? (
        <div style={{position: 'absolute', left: 0, right: 0, top: 166, display: 'flex', justifyContent: 'center', zIndex: 20}}>
          <div style={{fontFamily: FONTE, fontWeight: 900, fontSize: 42, lineHeight: 1.15, color: '#fff', background: '#1a0b2e', border: '4px solid #ffc93c', borderRadius: 16, padding: '6px 26px', letterSpacing: 2, transform: `scale(${1 + 0.05 * Math.sin(f / 2.2)})`, ...CONTORNO(2)}}>{pausaTxt}</div>
        </div>
      ) : null}
      {dV >= 0 && dV < 10 ? <div style={{position: 'absolute', inset: 0, background: '#fff', opacity: 0.7 * (1 - dV / 10), zIndex: 21}} /> : null}
      {venceObj && dV >= 0 && dV < 112 ? (
        <div style={{position: 'absolute', left: 80, top: 138, zIndex: 22}}>
          <CartaoVencedora id={venceObj.id} apelido={venceObj.apelido} cor={venceObj.cor} dV={dV} f={f} fps={fps} elencoMap={elencoMap} />
        </div>
      ) : null}
    </div>
  );
};
