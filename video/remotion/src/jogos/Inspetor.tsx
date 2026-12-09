// O INSPETOR: robô-bedel de escola antiga que comanda os jogos (não fala, só apita e mostra plaquinhas).
// Corpo de armário de metal arranhado sobre rodinhas de carrinho de limpeza, cabeça de sino de escola com quepe de bedel,
// um olho de lâmpada numa gradinha, apito pendurado, braços de mangueira sanfonada com luva branca.
// Estados: normal | apitando | virando (giro 0 = de costas, 1 = de frente; o olho acende vermelho) | placa (segura uma placa).
import React, {useId} from 'react';
import {clamp, escurece, FONTE_T, ruido, TINTA} from './base';
import {fabricaForma} from './Forma';

export type EstadoInspetor = 'normal' | 'apitando' | 'virando' | 'placa';

export type PropsInspetor = {
  frame: number;
  estado?: EstadoInspetor;
  giro?: number; // 0 = de costas, 1 = de frente (vale em qualquer estado; no 'virando' é o que anima)
  olhoVermelho?: boolean; // força o olho vermelho (padrão: no 'virando', quando já está de frente)
  cantando?: boolean; // de costas cantando a música: notinhas saem do alto-falante
  texto?: string; // texto da placa
  subtexto?: string;
  x?: number; // centro (dentro de um svg)
  y?: number; // chão (rodinhas)
  altura?: number; // px na tela (desenho de 400x700)
};

export const PROPORCAO_INSPETOR = 400 / 700;

const METAL = '#6f9188';
const METAL_ESC = '#4f6d66';
const LATAO = '#d0a03e';

export const Inspetor: React.FC<PropsInspetor> = ({frame, estado = 'normal', giro = 1, olhoVermelho, cantando = false, texto = '', subtexto, x = 960, y = 1040, altura = 640}) => {
  const base = 'insp' + useId().replace(/[^a-zA-Z0-9]/g, '');
  const {F, ret, eli} = fabricaForma(base);
  const g = clamp(giro, 0, 1);
  const frente = g >= 0.5;
  const sx = Math.max(0.06, Math.abs(Math.cos(g * Math.PI)));
  const girando = g > 0.02 && g < 0.98;
  const vermelho = olhoVermelho ?? (estado === 'virando' && frente);
  const apitando = estado === 'apitando';
  const placa = estado === 'placa';
  const bob = Math.sin(frame / 9) * 3 + (apitando ? Math.abs(Math.sin(frame / 2.2)) * -6 : 0);
  const tremeApito = apitando ? Math.sin(frame * 2.3) * 2.2 : 0;
  const pisca = !vermelho && frame % 113 < 4;
  const k = altura / 700;
  const w = 400 * k;

  // ---------- partes ----------
  const rodinhas = (
    <g>
      {[130, 270].map((rx, i) => (
        <g key={rx}>
          <rect x={rx - 8} y={640} width={16} height={22} fill="#3a3f47" stroke={TINTA} strokeWidth={4} />
          <circle cx={rx} cy={670} r={20} fill="#2b2f36" stroke={TINTA} strokeWidth={5} />
          <circle cx={rx} cy={670} r={8} fill="#9aa1ab" stroke={TINTA} strokeWidth={3} />
          <path d={`M${rx} 670 l${Math.cos(frame / 6 + i) * 14} ${Math.sin(frame / 6 + i) * 14}`} stroke="#9aa1ab" strokeWidth={3} strokeLinecap="round" />
        </g>
      ))}
      <rect x={110} y={636} width={180} height={14} rx={5} fill="#3a3f47" stroke={TINTA} strokeWidth={4} />
    </g>
  );

  const corpoD = 'M96 318 Q98 300 118 298 L284 296 Q304 298 306 318 L312 626 Q312 644 294 644 L108 646 Q90 646 90 628 Z';
  const corpoFrente = (
    <g>
      {F(corpoD, METAL, {rim: 250, sh: METAL_ESC, dx: 16})}
      {/* porta do armário */}
      {F(ret(120, 322, 160, 300, 10), '#7ea39a', {rim: 262, sh: '#5d7f77', dx: 8, sw: 4.5})}
      {/* frestas de ventilação */}
      {[0, 1, 2, 3, 4].map((i) => (
        <g key={i}>
          <path d={`M140 ${342 + i * 15} L230 ${342 + i * 15}`} stroke={TINTA} strokeWidth={8} strokeLinecap="round" />
          <path d={`M142 ${344 + i * 15} L228 ${344 + i * 15}`} stroke="#32453f" strokeWidth={3} strokeLinecap="round" />
        </g>
      ))}
      {/* plaquinha de identificação */}
      <rect x={146} y={424} width={108} height={34} rx={4} fill="#efe3c2" stroke={TINTA} strokeWidth={4} />
      <text x={200} y={450} fontFamily={FONTE_T} fontSize={24} textAnchor="middle" fill="#7a1f1f" letterSpacing={1.5}>INSPETOR</text>
      {[150, 250].map((px) => <circle key={px} cx={px} cy={441} r={2.6} fill="#8a7a5a" />)}
      {/* trinco e cadeado */}
      <rect x={252} y={488} width={18} height={56} rx={5} fill="#a9b0ba" stroke={TINTA} strokeWidth={4} />
      <path d="M254 520 q-12 0 -12 14 q0 14 12 14" fill="none" stroke={TINTA} strokeWidth={8} />
      <path d="M254 520 q-12 0 -12 14 q0 14 12 14" fill="none" stroke="#c8ccd2" strokeWidth={4} />
      <rect x={232} y={536} width={28} height={26} rx={5} fill={LATAO} stroke={TINTA} strokeWidth={4} />
      <circle cx={246} cy={547} r={3.4} fill={TINTA} />
      {/* amassados, arranhões, ferrugem, adesivos de criança */}
      <path d="M134 560 q16 -10 30 4 q-14 8 -30 -4 Z" fill="#5d7f77" stroke={TINTA} strokeWidth={2.4} />
      <path d="M150 478 l30 10 M156 488 l22 6 M210 590 l40 -14 M214 598 l20 -6" stroke="#cfe0da" strokeWidth={2.4} strokeLinecap="round" opacity={0.85} />
      <path d="M124 600 q10 -6 18 0 q6 10 -6 14 q-12 2 -12 -14 Z M278 334 q8 -2 10 6 q-2 8 -10 4 Z" fill="#a4532a" opacity={0.8} />
      <g transform="translate(176 512) rotate(-14)">
        <path d="M0 -18 L5 -6 L18 -6 L8 2 L12 15 L0 7 L-12 15 L-8 2 L-18 -6 L-5 -6 Z" fill="#ffd23f" stroke={TINTA} strokeWidth={3} strokeLinejoin="round" />
      </g>
      <g transform="translate(196 600) rotate(8)">
        <rect x={-30} y={-12} width={60} height={24} rx={5} fill="#f8fafc" stroke={TINTA} strokeWidth={3} />
        <text x={0} y={7} fontFamily={FONTE_T} fontSize={15} textAnchor="middle" fill="#dc2626">NÃO CORRA</text>
      </g>
      <circle cx={142} cy={392} r={6} fill="#f472b6" stroke={TINTA} strokeWidth={2.2} />
      {/* parafusos */}
      {[[104, 312], [298, 312], [104, 630], [298, 630]].map(([px, py], i) => (
        <g key={i}>
          <circle cx={px} cy={py} r={5} fill="#c8ccd2" stroke={TINTA} strokeWidth={2.4} />
          <path d={`M${px - 3} ${py} L${px + 3} ${py}`} stroke={TINTA} strokeWidth={1.8} />
        </g>
      ))}
    </g>
  );

  const chaveRot = (frame * 6) % 360;
  const corpoCostas = (
    <g>
      {F(corpoD, METAL_ESC, {rim: 250, sh: '#3d5752', dx: 16})}
      {[0, 1, 2, 3, 4, 5].map((i) => (
        <path key={i} d={`M112 ${352 + i * 46} L292 ${350 + i * 46}`} stroke="#3d5752" strokeWidth={4} strokeLinecap="round" />
      ))}
      {/* tomada com o fio enrolado */}
      <rect x={118} y={560} width={46} height={40} rx={6} fill="#e5e7eb" stroke={TINTA} strokeWidth={4} />
      <circle cx={133} cy={580} r={4} fill={TINTA} /><circle cx={149} cy={580} r={4} fill={TINTA} />
      <path d="M140 600 q-30 30 0 40 q30 10 10 30" stroke={TINTA} strokeWidth={9} fill="none" strokeLinecap="round" />
      <path d="M140 600 q-30 30 0 40 q30 10 10 30" stroke="#3f3f46" strokeWidth={5} fill="none" strokeLinecap="round" />
      {/* chave de corda girando */}
      <rect x={192} y={420} width={16} height={36} fill="#a9b0ba" stroke={TINTA} strokeWidth={4} />
      <g transform={`translate(200 418) scale(${Math.cos((chaveRot * Math.PI) / 180)} 1)`}>
        <path d="M-6 0 Q-40 -10 -44 -34 Q-40 -56 -14 -46 L-6 -16 L6 -16 L14 -46 Q40 -56 44 -34 Q40 -10 6 0 Z" fill={LATAO} stroke={TINTA} strokeWidth={4.5} strokeLinejoin="round" />
        <circle cx={-28} cy={-32} r={6} fill="#8a6a22" /><circle cx={28} cy={-32} r={6} fill="#8a6a22" />
      </g>
      <text x={232} y={520} fontFamily={FONTE_T} fontSize={19} fill="#d8e6e0" opacity={0.75} transform="rotate(-6 232 520)">NÃO MEXA</text>
      {[[104, 312], [298, 312], [104, 630], [298, 630]].map(([px, py], i) => (
        <circle key={i} cx={px} cy={py} r={5} fill="#c8ccd2" stroke={TINTA} strokeWidth={2.4} />
      ))}
    </g>
  );

  // braço de mangueira sanfonada com luva
  const braco = (pts: [number, number][], key: string, luva: 'aberta' | 'segura' | 'apito') => {
    const d = `M${pts[0][0]} ${pts[0][1]} Q${pts[1][0]} ${pts[1][1]} ${pts[2][0]} ${pts[2][1]}`;
    const [hx, hy] = pts[2];
    const ang = (Math.atan2(pts[2][1] - pts[1][1], pts[2][0] - pts[1][0]) * 180) / Math.PI - 90;
    return (
      <g key={key}>
        <path d={d} stroke={TINTA} strokeWidth={34} fill="none" strokeLinecap="round" />
        <path d={d} stroke="#9aa1ab" strokeWidth={24} fill="none" strokeLinecap="round" />
        <path d={d} stroke="#6b7280" strokeWidth={24} fill="none" strokeDasharray="3 7" />
        <path d={d} stroke="#ffffff" strokeWidth={4} fill="none" opacity={0.35} transform="translate(5 -3)" />
        <g transform={`translate(${hx} ${hy}) rotate(${ang})`}>
          <rect x={-18} y={-6} width={36} height={16} rx={5} fill="#f8fafc" stroke={TINTA} strokeWidth={4.5} />
          {luva === 'aberta' && (
            <g fill="#ffffff" stroke={TINTA} strokeWidth={4.5} strokeLinejoin="round">
              <path d="M-20 10 Q-26 34 -10 44 L12 44 Q26 34 20 10 Z" />
              <path d="M-12 40 L-14 58 Q-8 64 -4 58 L-2 44 M0 44 L0 62 Q6 66 10 60 L10 44 M12 40 L18 54 Q24 56 24 48 L18 30" />
              <path d="M-20 20 Q-36 22 -36 32 Q-30 38 -18 32" />
            </g>
          )}
          {luva !== 'aberta' && (
            <g fill="#ffffff" stroke={TINTA} strokeWidth={4.5} strokeLinejoin="round">
              <path d="M-22 10 Q-28 40 -4 46 Q24 46 22 10 Z" />
              <path d="M-16 24 L16 24 M-16 34 L14 34" fill="none" strokeWidth={3} />
            </g>
          )}
        </g>
      </g>
    );
  };

  // ---------- cabeça de sino ----------
  const olhoCor = vermelho ? '#ff2a2a' : '#ffe27a';
  const olhoMiolo = vermelho ? '#ffd0c0' : '#fffbe6';
  const pulsoVerm = vermelho ? 0.75 + 0.25 * Math.sin(frame / 2.5) : 0;
  const sinoD = 'M120 268 Q116 190 150 150 Q170 128 200 126 Q230 128 250 150 Q284 190 280 268 Q300 276 300 288 Q200 302 100 288 Q100 276 120 268 Z';
  const cabeca = (
    <g transform={`translate(0 ${bob}) rotate(${tremeApito} 200 290) translate(200 300) scale(1.32) translate(-200 -300)`}>
      {/* pescoço sanfonado */}
      {[0, 1, 2].map((i) => (
        <ellipse key={i} cx={200} cy={290 + i * 7} rx={34 - i * 2} ry={8} fill="#9aa1ab" stroke={TINTA} strokeWidth={4} />
      ))}
      {F(sinoD, LATAO, {rim: 238, sh: '#9a7426', dx: 18})}
      <path d="M118 272 Q200 286 282 272" stroke="#8a6a22" strokeWidth={5} fill="none" />
      <path d="M150 170 Q140 210 142 252" stroke="#ffe9a8" strokeWidth={7} fill="none" strokeLinecap="round" opacity={frente ? 0.35 : 0.6} />
      <path d="M232 160 q16 10 22 30" stroke="#fff3c4" strokeWidth={5} fill="none" strokeLinecap="round" opacity={0.7} />
      {/* amassadinho e mancha de oxidação */}
      <path d="M248 236 q10 4 12 16" stroke="#8a6a22" strokeWidth={3} fill="none" strokeLinecap="round" />
      <circle cx={160} cy={238} r={7} fill="#6f8f6a" opacity={0.55} />
      {frente && (
        <g>
          {/* brilho do olho no chão/rosto */}
          <ellipse cx={200} cy={206} rx={62} ry={58} fill={olhoCor} opacity={0.22 + pulsoVerm * 0.3} />
          {/* bocal do olho */}
          <circle cx={200} cy={206} r={44} fill="#3a3f47" stroke={TINTA} strokeWidth={5} />
          <circle cx={200} cy={206} r={34} fill={olhoCor} stroke={TINTA} strokeWidth={4} />
          <circle cx={200} cy={206} r={20} fill={olhoMiolo} />
          <path d="M192 214 q8 -14 16 0" stroke={vermelho ? '#b91c1c' : '#c08a1a'} strokeWidth={3} fill="none" strokeLinecap="round" />
          <circle cx={188} cy={194} r={7} fill="#ffffff" opacity={0.9} />
          {/* gradinha de proteção */}
          <g stroke={TINTA} strokeWidth={4} fill="none">
            <path d="M166 206 L234 206 M200 172 L200 240" />
            <path d="M176 182 Q200 196 224 182 M176 230 Q200 216 224 230" />
          </g>
          {/* pálpebra-persiana (pisca / aperta ao apitar) */}
          {(pisca || apitando) && (
            <path d={`M160 ${apitando ? 196 : 210} L240 ${apitando ? 196 : 210} L240 162 L160 162 Z`} fill="#3a3f47" stroke={TINTA} strokeWidth={4} />
          )}
          {/* alto-falante (boca) */}
          <rect x={170} y={252} width={60} height={22} rx={8} fill="#2b2f36" stroke={TINTA} strokeWidth={4} />
          {[180, 192, 204, 216].map((px) => <path key={px} d={`M${px} 256 L${px} 270`} stroke="#6b7280" strokeWidth={3} strokeLinecap="round" />)}
        </g>
      )}
      {/* quepe de bedel */}
      <g transform={`rotate(${frente ? -4 : 4} 200 130)`}>
        {F('M138 132 Q136 96 200 92 Q264 96 262 132 Z', '#24345a', {rim: 236, sh: '#162240', dx: 10, sw: 5})}
        <path d="M136 128 L264 128 L264 140 L136 140 Z" fill="#111a33" stroke={TINTA} strokeWidth={4.5} />
        {frente && F('M144 138 Q200 132 256 138 Q246 160 200 158 Q154 160 144 138 Z', '#111a33', {sh: '#0a1022', dx: 6, sw: 4.5})}
        {frente && (
          <g>
            <path d="M200 98 l7 10 l12 2 l-9 8 l2 12 l-12 -6 l-12 6 l2 -12 l-9 -8 l12 -2 Z" fill={LATAO} stroke={TINTA} strokeWidth={3} strokeLinejoin="round" />
          </g>
        )}
        {!frente && <path d="M150 116 Q200 106 250 116" stroke="#3a4c7a" strokeWidth={4} fill="none" strokeLinecap="round" />}
      </g>
    </g>
  );

  // apito pendurado no pescoço (ou na boca, apitando)
  const apitoEm = (px: number, py: number, rot: number) => (
    <g transform={`translate(${px} ${py}) rotate(${rot})`}>
      <path d="M-26 -12 L14 -12 Q30 -12 30 6 Q30 24 12 24 Q-2 24 -4 10 L-26 10 Z" fill="#cfd4da" stroke={TINTA} strokeWidth={4.5} strokeLinejoin="round" />
      <circle cx={12} cy={6} r={9} fill="#8b929c" stroke={TINTA} strokeWidth={3} />
      <rect x={-14} y={-12} width={10} height={6} fill={TINTA} />
      <path d="M-20 -6 L6 -6" stroke="#ffffff" strokeWidth={3} strokeLinecap="round" opacity={0.7} />
    </g>
  );

  // placa
  const placaW = 330;
  const placaH = subtexto ? 170 : 140;
  const tamTxt = clamp(560 / Math.max(4, texto.length), 26, 74);
  const placaEl = (
    <g transform={`translate(-150 ${-40 + Math.sin(frame / 7) * 6}) rotate(${-6 + Math.sin(frame / 11) * 2.5} 120 120)`}>
      <rect x={112} y={140} width={18} height={200} rx={6} fill="#a86d3c" stroke={TINTA} strokeWidth={5} />
      {F(ret(120 - placaW / 2, 140 - placaH, placaW, placaH, 14), '#fff4d6', {sh: '#e2cfa0', dx: 10, sw: 6})}
      <rect x={120 - placaW / 2 + 12} y={140 - placaH + 12} width={placaW - 24} height={placaH - 24} rx={8} fill="none" stroke="#dc2626" strokeWidth={5} />
      <text x={120} y={140 - placaH / 2 + (subtexto ? -6 : tamTxt * 0.36)} fontFamily={FONTE_T} fontSize={tamTxt} textAnchor="middle" fill="#24140a" letterSpacing={1}>{texto}</text>
      {subtexto && <text x={120} y={140 - 28} fontFamily={FONTE_T} fontSize={30} textAnchor="middle" fill="#b91c1c" letterSpacing={1}>{subtexto}</text>}
      {[[120 - placaW / 2 + 8, 140 - placaH + 8], [120 + placaW / 2 - 8, 140 - placaH + 8]].map(([px, py], i) => <circle key={i} cx={px} cy={py} r={4} fill="#8a7a5a" stroke={TINTA} strokeWidth={2} />)}
    </g>
  );

  // braços conforme o estado
  const balR = Math.sin(frame / 13) * 6;
  const bracoEsq = placa
    ? braco([[104, 340], [40, 300], [-10, 236 + Math.sin(frame / 7) * 6]], 'be', 'segura')
    : braco([[104, 340], [66, 420], [72 - balR, 520]], 'be', 'aberta');
  const bracoDir = apitando
    ? braco([[296, 340], [340, 330], [276, 262 + bob]], 'bd', 'apito')
    : braco([[296, 340], [334, 420], [328 + balR, 520]], 'bd', 'aberta');

  // ondas de som do apito / notas da música
  const fx = apitando ? (
    <g stroke={TINTA} strokeWidth={6} fill="none" strokeLinecap="round">
      {[0, 1, 2].map((i) => {
        const f = ((frame + i * 6) % 18) / 18;
        return (
          <g key={i} opacity={1 - f}>
            <path d={`M${300 + f * 60} ${200 - 30 - f * 20} q${20 + f * 10} 40 0 ${80 + f * 40}`} />
            <path d={`M${300 + f * 60} ${200 - 30 - f * 20} q${20 + f * 10} 40 0 ${80 + f * 40}`} stroke="#ffe27a" strokeWidth={3} />
            <path d={`M${100 - f * 60} ${200 - 30 - f * 20} q${-20 - f * 10} 40 0 ${80 + f * 40}`} />
            <path d={`M${100 - f * 60} ${200 - 30 - f * 20} q${-20 - f * 10} 40 0 ${80 + f * 40}`} stroke="#ffe27a" strokeWidth={3} />
          </g>
        );
      })}
      <path d="M200 40 l0 -34 M150 54 l-16 -28 M250 54 l16 -28" stroke="#ffe27a" strokeWidth={5} opacity={0.5 + 0.5 * Math.sin(frame / 1.5)} />
    </g>
  ) : null;
  const notas = cantando ? (
    <g>
      {[0, 1, 2, 3].map((i) => {
        const f = ((frame + i * 14) % 56) / 56;
        const nx = 200 + (i % 2 ? 1 : -1) * (30 + f * 90) + Math.sin(frame / 6 + i) * 10;
        const ny = 90 - f * 170;
        return (
          <g key={i} transform={`translate(${nx} ${ny}) rotate(${Math.sin(frame / 5 + i) * 14}) scale(${1.3 + 0.5 * ruido(i)})`} opacity={f < 0.15 ? f / 0.15 : 1 - Math.max(0, f - 0.7) / 0.3}>
            <path d="M0 0 L0 -40 L22 -48 L22 -10" fill="none" stroke={TINTA} strokeWidth={9} strokeLinejoin="round" />
            <path d="M0 0 L0 -40 L22 -48 L22 -10" fill="none" stroke="#fff4d6" strokeWidth={4} strokeLinejoin="round" />
            <ellipse cx={-7} cy={2} rx={11} ry={8} fill="#fff4d6" stroke={TINTA} strokeWidth={4} transform="rotate(-20 -7 2)" />
            <ellipse cx={15} cy={-8} rx={11} ry={8} fill="#fff4d6" stroke={TINTA} strokeWidth={4} transform="rotate(-20 15 -8)" />
          </g>
        );
      })}
    </g>
  ) : null;
  const alarme = vermelho ? (
    <g opacity={pulsoVerm}>
      {[0, 1, 2, 3, 4, 5, 6, 7].map((i) => {
        const a = (i / 8) * Math.PI * 2 + frame / 20;
        return <path key={i} d={`M${200 + Math.cos(a) * 86} ${176 + bob + Math.sin(a) * 86} L${200 + Math.cos(a) * 136} ${176 + bob + Math.sin(a) * 136}`} stroke="#ff2a2a" strokeWidth={8} strokeLinecap="round" />;
      })}
    </g>
  ) : null;

  return (
    <svg x={x - w / 2} y={y - altura} width={w} height={altura} viewBox="0 0 400 700" overflow="visible" style={{overflow: 'visible'}}>
      <ellipse cx={200} cy={690} rx={150} ry={16} fill="rgba(40,10,40,0.35)" />
      <g transform={`translate(200 0) scale(${sx} ${girando ? 1 + (1 - sx) * 0.04 : 1}) translate(-200 0)`}>
        {rodinhas}
        {frente && bracoEsq}
        {!frente && braco([[104, 340], [66, 420], [72 - balR, 520]], 'bc1', 'aberta')}
        {!frente && braco([[296, 340], [334, 420], [328 + balR, 520]], 'bc2', 'aberta')}
        {frente ? corpoFrente : corpoCostas}
        {frente && !apitando && apitoEm(200, 330, Math.sin(frame / 10) * 8)}
        {frente && !apitando && <path d="M180 300 Q200 330 220 300" stroke={TINTA} strokeWidth={3} fill="none" />}
        {cabeca}
        {frente && bracoDir}
        {frente && apitando && apitoEm(236 + tremeApito, 254 + bob, -10)}
        {frente && placa && placaEl}
        {frente && fx}
        {frente && alarme}
      </g>
      {notas}
      {girando && (
        <g stroke={TINTA} strokeWidth={6} strokeLinecap="round" opacity={0.7}>
          <path d="M40 200 q-20 60 0 120 M360 200 q20 60 0 120" fill="none" />
        </g>
      )}
      <path d="M0 0" stroke={escurece(METAL)} />
    </svg>
  );
};
