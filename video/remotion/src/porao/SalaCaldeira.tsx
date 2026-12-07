// Close da sala da CALDEIRA (1920x1080). Luz principal: fogo da caldeira + lampião fraco.
import React from 'react';
import {TRACO, LINHA, LINHA_FINA, COR, W, H, CHAO_CLOSE, ruido, chama, PropsSala} from './estilo';

export const VAGAS_CALDEIRA: number[] = [260, 520, 780, 1040, 1330, 1620];
export const ESCONDERIJO_CALDEIRA: {x: number; y: number} = {x: 1215, y: 905};

const P = 'cald-';
const Y_CHAO = 770; // linha onde o chão encontra a parede
const CX = 740; // centro da caldeira
const FOGO_Y = 720;

// ---------- peças ----------
const Parede: React.FC = () => {
  const tijolos: React.ReactNode[] = [];
  for (let r = 0; r < 9; r++) {
    for (let c = 0; c < 12; c++) {
      const x = c * 170 + (r % 2 ? -85 : 0) + (ruido(r * 17 + c) - 0.5) * 8;
      const y = 40 + r * 82;
      const t = ruido(r * 31 + c * 7);
      tijolos.push(
        <rect key={`t${r}-${c}`} x={x} y={y} width={162} height={74} rx={16}
          fill={t < 0.3 ? COR.pedraEscura : t < 0.7 ? '#665c53' : COR.pedra} stroke={TRACO} strokeWidth={LINHA_FINA} />,
      );
      if (t > 0.78) tijolos.push(<path key={`r${r}-${c}`} d={`M${x + 40} ${y + 6} l14 22 l-8 14 l18 24`} stroke={TRACO} strokeWidth={3} fill="none" />);
      if (t < 0.18) tijolos.push(<ellipse key={`m${r}-${c}`} cx={x + 80} cy={y + 60} rx={60} ry={10} fill="#3c4a2c" opacity={0.45} />);
    }
  }
  return (
    <g>
      <rect x={0} y={0} width={W} height={Y_CHAO + 10} fill={COR.pedraEscura} />
      {tijolos}
      {/* viga de madeira do teto */}
      <path d="M-10 -10 H1930 V70 Q960 100 -10 66 Z" fill={COR.madeiraEscura} stroke={TRACO} strokeWidth={LINHA} />
      {[150, 520, 900, 1260, 1620].map((x, i) => (
        <path key={`vg${i}`} d={`M${x} 6 q18 30 4 58`} stroke={TRACO} strokeWidth={4} fill="none" />
      ))}
      {/* rodapé de pedra e mancha de fuligem */}
      <path d={`M0 ${Y_CHAO - 20} Q960 ${Y_CHAO - 36} 1920 ${Y_CHAO - 20} V${Y_CHAO + 14} H0 Z`} fill="#3d352f" stroke={TRACO} strokeWidth={LINHA} />
    </g>
  );
};

const Chao: React.FC = () => {
  const lajes: React.ReactNode[] = [];
  for (let r = 0; r < 4; r++) {
    for (let c = 0; c < 9; c++) {
      const y0 = Y_CHAO + 10 + r * r * 8 + r * 40;
      const alt = 54 + r * 22;
      const x = c * 230 - 40 + (r % 2 ? 100 : 0) + (ruido(r * 9 + c) - 0.5) * 20;
      lajes.push(
        <path key={`l${r}-${c}`} d={`M${x} ${y0} q110 -10 220 0 l8 ${alt} q-120 10 -236 0 Z`}
          fill={ruido(r * 5 + c * 3) > 0.5 ? '#5a5048' : '#4b423b'} stroke={TRACO} strokeWidth={LINHA_FINA} />,
      );
    }
  }
  return (
    <g>
      <rect x={0} y={Y_CHAO + 8} width={W} height={H - Y_CHAO} fill="#4a413a" />
      {lajes}
      {/* fuligem e carvão no chão */}
      {[0, 1, 2, 3, 4, 5, 6, 7].map((i) => (
        <ellipse key={`fu${i}`} cx={120 + i * 240 + ruido(i) * 60} cy={880 + ruido(i + 9) * 150} rx={90 + ruido(i + 3) * 70} ry={16 + ruido(i + 5) * 12} fill="#14100d" opacity={0.5} />
      ))}
      {[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10].map((i) => (
        <circle key={`ca${i}`} cx={80 + ruido(i * 3) * 1700} cy={950 + ruido(i * 7) * 110} r={5 + ruido(i) * 7} fill="#1b1613" stroke={TRACO} strokeWidth={2} />
      ))}
    </g>
  );
};

const Pista: React.FC<{digito: string | null}> = ({digito}) => (
  <g transform="rotate(-3 230 470)">
    {/* trecho de parede caiada */}
    <path d="M70 360 Q230 340 400 365 Q412 470 392 580 Q230 598 78 575 Q60 470 70 360 Z" fill="#b9ad98" stroke={TRACO} strokeWidth={LINHA} />
    <path d="M90 380 Q150 372 200 384" stroke="#d6ccb8" strokeWidth={8} fill="none" opacity={0.6} strokeLinecap="round" />
    <path d="M300 540 q40 -6 80 2" stroke="#8d8270" strokeWidth={6} fill="none" opacity={0.7} />
    {digito !== null ? (
      <>
        <text x={232} y={450} textAnchor="middle" fontFamily="Poppins" fontWeight={700} fontSize={50} fill="#17120f" stroke="#17120f" strokeWidth={1.5}>3º dígito:</text>
        <text x={232} y={545} textAnchor="middle" fontFamily="Bangers" fontSize={104} fill="#120d0a" stroke="#120d0a" strokeWidth={2}>{digito}</text>
        {/* dedadas de fuligem */}
        <ellipse cx={346} cy={530} rx={14} ry={9} fill="#120d0a" opacity={0.35} />
        <ellipse cx={120} cy={405} rx={12} ry={7} fill="#120d0a" opacity={0.3} />
      </>
    ) : (
      <>
        <path d="M130 440 q40 -30 90 -4 t110 -8" stroke="#2a221c" strokeWidth={12} fill="none" opacity={0.35} strokeLinecap="round" />
        <path d="M150 520 q60 14 160 -6" stroke="#2a221c" strokeWidth={14} fill="none" opacity={0.3} strokeLinecap="round" />
      </>
    )}
  </g>
);

const Grade: React.FC<{frame: number}> = ({frame}) => (
  <g>
    {/* luz fria que entra pela grade */}
    <path d="M1380 70 L1640 70 L1760 600 L1230 600 Z" fill={`url(#${P}raio)`} opacity={0.55} />
    <path d="M1360 40 Q1510 20 1660 40 L1670 100 Q1510 120 1350 100 Z" fill="#1a1411" stroke={TRACO} strokeWidth={LINHA} />
    {[0, 1, 2, 3, 4, 5, 6].map((i) => (
      <g key={`gr${i}`}>
        <rect x={1372 + i * 42} y={46} width={20} height={64} rx={9} fill="#5a606a" stroke={TRACO} strokeWidth={LINHA_FINA} />
        <rect x={1378 + i * 42} y={50} width={5} height={50} rx={2} fill={COR.ferroClaro} opacity={0.8} />
      </g>
    ))}
    <rect x={1356} y={70} width={310} height={14} rx={7} fill="#4b4f58" stroke={TRACO} strokeWidth={LINHA_FINA} />
    {/* poeira na luz */}
    {[0, 1, 2, 3, 4].map((i) => (
      <circle key={`po${i}`} cx={1450 + ruido(i) * 160 + Math.sin(frame / 20 + i) * 10} cy={150 + ((frame * 1.2 + i * 90) % 420)} r={3} fill="#e9eef2" opacity={0.5} />
    ))}
  </g>
);

const Canos: React.FC<{frame: number; apagada: boolean}> = ({frame, apagada}) => {
  const vazamentos = [
    {x: 520, y: 330, s: 0}, {x: 930, y: 250, s: 1}, {x: 1130, y: 440, s: 2},
  ];
  return (
    <g>
      {/* cano grosso vertical que atravessa o teto */}
      {[{x: 640, w: 70}, {x: 840, w: 56}, {x: 1060, w: 44}].map((c, i) => (
        <g key={`cn${i}`}>
          <rect x={c.x} y={0} width={c.w} height={i === 0 ? 400 : 300 + i * 80} fill={COR.ferro} stroke={TRACO} strokeWidth={LINHA} />
          <rect x={c.x + 8} y={0} width={c.w / 5} height={i === 0 ? 400 : 300 + i * 80} fill={COR.ferroClaro} opacity={0.6} />
          {[110, 230, 330].map((yy, j) => (
            <rect key={`fl${j}`} x={c.x - 8} y={yy} width={c.w + 16} height={20} rx={6} fill="#3a3d45" stroke={TRACO} strokeWidth={LINHA_FINA} />
          ))}
          <path d={`M${c.x + 4} 190 l${c.w - 10} 16 M${c.x + 6} 270 l${c.w - 14} -10`} stroke={COR.ferrugem} strokeWidth={7} opacity={0.75} />
        </g>
      ))}
      {/* cano horizontal que liga ao tubo */}
      <path d="M1082 330 H1330 Q1370 330 1370 370 V420" fill="none" stroke={TRACO} strokeWidth={46} strokeLinecap="round" />
      <path d="M1082 330 H1330 Q1370 330 1370 370 V420" fill="none" stroke={COR.ferro} strokeWidth={34} strokeLinecap="round" />
      <path d="M1082 322 H1330" stroke={COR.ferroClaro} strokeWidth={6} opacity={0.7} />
      <rect x={1020} y={300} width={50} height={60} rx={10} fill="#3a3d45" stroke={TRACO} strokeWidth={LINHA_FINA} />
      {/* válvula roda vermelha */}
      <g transform="translate(1250 330)">
        <rect x={-6} y={-60} width={12} height={34} fill="#3a3d45" stroke={TRACO} strokeWidth={LINHA_FINA} />
        <circle cx={0} cy={-68} r={22} fill="none" stroke={TRACO} strokeWidth={13} />
        <circle cx={0} cy={-68} r={22} fill="none" stroke="#c0392b" strokeWidth={7} />
        <path d="M-22 -68 H22 M0 -90 V-46" stroke="#c0392b" strokeWidth={5} />
      </g>
      {/* vapor dos vazamentos */}
      {!apagada && vazamentos.map((v) => (
        <g key={`va${v.s}`}>
          <ellipse cx={v.x} cy={v.y} rx={11} ry={7} fill="#2a2d33" stroke={TRACO} strokeWidth={3} />
          {[0, 1, 2, 3, 4].map((k) => {
            const t = ((frame * 1.4 + k * 18 + v.s * 7) % 90) / 90;
            return <circle key={`vp${k}`} cx={v.x + Math.sin(t * 6 + k) * 14 + t * 22} cy={v.y - 6 - t * 130} r={10 + t * 34} fill="#e9eef2" opacity={(1 - t) * 0.5} />;
          })}
        </g>
      ))}
      {/* gotas de condensação */}
      {[0, 1].map((i) => {
        const t = ((frame * 2 + i * 25) % 50) / 50;
        return <ellipse key={`gt${i}`} cx={1370 + i * 0} cy={425 + t * 330} rx={4} ry={7} fill="#9fd0ff" opacity={1 - t * 0.7} />;
      })}
    </g>
  );
};

const Caldeira: React.FC<{frame: number; apagada: boolean; trancada: boolean}> = ({frame, apagada, trancada}) => {
  const f = apagada ? 0.15 : chama(frame, 1.7);
  const pulsa = apagada ? 0.12 : 0.75 + 0.25 * Math.sin(frame / 4) * Math.sin(frame / 9.3);
  const rebites: React.ReactNode[] = [];
  for (let i = 0; i < 11; i++) {
    const x = CX - 275 + i * 55;
    rebites.push(<circle key={`rb${i}`} cx={x} cy={452} r={7} fill="#5d626d" stroke={TRACO} strokeWidth={2.5} />);
    rebites.push(<circle key={`rc${i}`} cx={x} cy={600} r={7} fill="#5d626d" stroke={TRACO} strokeWidth={2.5} />);
  }
  const ponteiro = -42 + (apagada ? -20 : 0) + Math.sin(frame / 1.7) * 3 + Math.sin(frame / 5) * 5;
  return (
    <g>
      {/* base de tijolo */}
      <path d={`M${CX - 330} 770 Q${CX - 340} 690 ${CX - 300} 670 H${CX + 300} Q${CX + 340} 690 ${CX + 330} 770 Z`} fill="#6a4a3a" stroke={TRACO} strokeWidth={LINHA} />
      {[0, 1, 2, 3, 4, 5].map((i) => <path key={`bt${i}`} d={`M${CX - 310 + i * 110} 680 v80`} stroke={TRACO} strokeWidth={3} />)}
      {/* chaminé grossa para o teto */}
      <rect x={CX - 60} y={0} width={120} height={330} fill="#454a53" stroke={TRACO} strokeWidth={LINHA} />
      <rect x={CX - 48} y={0} width={20} height={330} fill={COR.ferroClaro} opacity={0.5} />
      <path d={`M${CX - 80} 330 h160 l30 40 h-220 Z`} fill="#3d4149" stroke={TRACO} strokeWidth={LINHA} />
      {/* corpo cilíndrico (tanque) */}
      <path d={`M${CX - 310} 410 Q${CX - 330} 540 ${CX - 310} 680 H${CX + 310} Q${CX + 330} 540 ${CX + 310} 410 Q${CX} 340 ${CX - 310} 410 Z`} fill={COR.ferro} stroke={TRACO} strokeWidth={LINHA + 2} />
      <path d={`M${CX + 150} 400 Q${CX + 320} 400 ${CX + 310} 680 H${CX + 160} Q${CX + 230} 540 ${CX + 150} 400 Z`} fill="#383c44" />
      <path d={`M${CX - 280} 440 Q${CX - 300} 540 ${CX - 282} 660`} stroke={COR.ferroClaro} strokeWidth={12} fill="none" opacity={0.65} strokeLinecap="round" />
      {/* reflexo laranja do fogo no ferro */}
      <ellipse cx={CX} cy={680} rx={290} ry={70} fill="#ff8a3a" opacity={0.35 * pulsa} />
      {/* cintas */}
      {[452, 600].map((y) => <path key={`ci${y}`} d={`M${CX - 318} ${y} Q${CX} ${y - 22} ${CX + 318} ${y}`} stroke={TRACO} strokeWidth={22} fill="none" />)}
      {[452, 600].map((y) => <path key={`cj${y}`} d={`M${CX - 318} ${y} Q${CX} ${y - 22} ${CX + 318} ${y}`} stroke="#5d626d" strokeWidth={13} fill="none" />)}
      {rebites}
      {/* ferrugem */}
      {[0, 1, 2, 3, 4, 5].map((i) => <ellipse key={`fe${i}`} cx={CX - 250 + ruido(i * 3) * 500} cy={500 + ruido(i * 5) * 160} rx={22 + ruido(i) * 24} ry={10 + ruido(i + 2) * 14} fill={COR.ferrugem} opacity={0.55} />)}
      {/* manômetro */}
      <g transform={`translate(${CX - 160} 355)`}>
        <rect x={-14} y={28} width={28} height={44} fill="#3a3d45" stroke={TRACO} strokeWidth={LINHA_FINA} />
        <circle r={62} fill={COR.latao} stroke={TRACO} strokeWidth={LINHA} />
        <circle r={48} fill="#efe6cf" stroke={TRACO} strokeWidth={LINHA_FINA} />
        <path d="M-38 24 A48 48 0 0 1 38 24" fill="none" stroke="#2f7d3a" strokeWidth={7} opacity={0.9} />
        <path d="M18 -38 A48 48 0 0 1 38 24" fill="none" stroke="#c0392b" strokeWidth={8} />
        {[-60, -30, 0, 30, 60].map((a) => <path key={`mq${a}`} d="M0 -48 V-38" stroke={TRACO} strokeWidth={3} transform={`rotate(${a})`} />)}
        <g transform={`rotate(${ponteiro})`}><path d="M-3 6 L0 -44 L3 6 Z" fill="#b21f1f" stroke={TRACO} strokeWidth={2} /></g>
        <circle r={7} fill={TRACO} />
        <path d="M-40 -34 Q-20 -54 6 -52" stroke="#fff" strokeWidth={6} fill="none" opacity={0.6} strokeLinecap="round" />
        <text y={36} textAnchor="middle" fontFamily="Poppins" fontWeight={700} fontSize={12} fill="#3a2a1c">PRESSÃO</text>
      </g>
      {/* placa de ferro */}
      <g transform={`translate(${CX + 135} 520)`}>
        <rect x={-70} y={-24} width={140} height={48} rx={8} fill="#2f3239" stroke={TRACO} strokeWidth={LINHA_FINA} />
        <text y={8} textAnchor="middle" fontFamily="Bangers" fontSize={30} fill="#caa65a">CALDEIRA 1938</text>
      </g>
      {/* portinhola do fogo */}
      <g transform={`translate(${CX - 20} ${FOGO_Y - 70})`}>
        <path d="M-130 80 V-20 Q-130 -100 0 -100 Q130 -100 130 -20 V80 Z" fill="#2f3239" stroke={TRACO} strokeWidth={LINHA + 2} />
        <path d="M-102 70 V-16 Q-102 -76 0 -76 Q102 -76 102 -16 V70 Z" fill="#1a0c06" stroke={TRACO} strokeWidth={LINHA_FINA} />
        {/* fogo */}
        <g opacity={apagada ? 0.0 : 1}>
          <ellipse cx={0} cy={50} rx={96} ry={22} fill="#ff4a12" opacity={pulsa} />
          <path d={`M-70 62 Q-60 ${-10 - 20 * f} -30 ${10 - 8 * f} Q-20 ${-50 - 20 * f} 6 ${-6} Q20 ${-60 * f} 40 8 Q80 ${-14 * f} 76 62 Z`} fill="#ff6a2a" stroke="#b83200" strokeWidth={3} />
          <path d={`M-40 62 Q-34 ${6 - 10 * f} -12 ${16 - 6 * f} Q0 ${-30 * f} 16 12 Q42 ${4} 44 62 Z`} fill="#ffb02e" />
          <path d={`M-14 62 Q-8 ${24 - 8 * f} 4 ${28} Q18 ${20} 20 62 Z`} fill="#fff1a8" />
        </g>
        {/* brasas */}
        <path d="M-96 66 Q0 52 96 66 V72 H-96 Z" fill={apagada ? '#4a1708' : '#ff5a1c'} opacity={apagada ? 0.9 : 0.85 * pulsa + 0.15} />
        {[-70, -44, -18, 10, 36, 62].map((x, i) => (
          <circle key={`br${i}`} cx={x} cy={64 + (i % 2) * 3} r={5} fill={apagada ? (i === 2 || i === 4 ? '#c23d12' : '#5a1d0a') : i % 2 ? '#ffd06a' : '#ff7a2a'} />
        ))}
        {/* porta de ferro aberta de lado com dobradiças */}
        <path d="M-130 -10 H-100 V60 H-130 Z" fill="#454a53" stroke={TRACO} strokeWidth={LINHA_FINA} />
        <circle cx={-115} cy={5} r={6} fill="#5d626d" stroke={TRACO} strokeWidth={2} />
        <circle cx={-115} cy={45} r={6} fill="#5d626d" stroke={TRACO} strokeWidth={2} />
        <path d="M-108 80 H108" stroke={TRACO} strokeWidth={LINHA} />
        {/* fagulhas */}
        {!apagada && [0, 1, 2, 3, 4, 5].map((k) => {
          const t = ((frame * 1.7 + k * 14) % 80) / 80;
          return <circle key={`fa${k}`} cx={-50 + k * 20 + Math.sin(t * 9 + k) * 12} cy={30 - t * 120} r={3.2 * (1 - t) + 0.6} fill="#ffc15a" opacity={1 - t} />;
        })}
      </g>
      {/* maçaneta/trinco e cinza */}
      <rect x={CX + 100} y={FOGO_Y - 40} width={50} height={14} rx={7} fill={COR.latao} stroke={TRACO} strokeWidth={3} />
      <ellipse cx={CX - 20} cy={786} rx={150} ry={20} fill="#2a2420" opacity={0.7} />
      {trancada && <Tabuas />}
    </g>
  );
};

// tábuas pregadas atravessando a portinhola + corrente
const Tabuas: React.FC = () => (
  <g>
    {[{y: FOGO_Y - 90, r: -6}, {y: FOGO_Y - 22, r: 5}, {y: FOGO_Y + 44, r: -3}].map((t, i) => (
      <g key={`tb${i}`} transform={`rotate(${t.r} ${CX - 20} ${t.y})`}>
        <rect x={CX - 215} y={t.y - 28} width={390} height={56} rx={10} fill={i % 2 ? COR.madeira : COR.madeiraClara} stroke={TRACO} strokeWidth={LINHA} />
        <path d={`M${CX - 200} ${t.y - 8} h350 M${CX - 190} ${t.y + 12} h300`} stroke={COR.madeiraEscura} strokeWidth={3} />
        <ellipse cx={CX + 20} cy={t.y} rx={14} ry={9} fill={COR.madeiraEscura} stroke={TRACO} strokeWidth={2} />
        {[CX - 190, CX + 150].map((x) => <g key={`pr${x}`}><circle cx={x} cy={t.y} r={8} fill="#8a8f99" stroke={TRACO} strokeWidth={3} /><path d={`M${x - 4} ${t.y - 3} h8`} stroke={TRACO} strokeWidth={2} /></g>)}
      </g>
    ))}
    {/* corrente e cadeado */}
    <path d={`M${CX - 240} ${FOGO_Y - 40} Q${CX - 20} ${FOGO_Y + 70} ${CX + 200} ${FOGO_Y - 40}`} fill="none" stroke={TRACO} strokeWidth={16} strokeDasharray="22 6" />
    <path d={`M${CX - 240} ${FOGO_Y - 40} Q${CX - 20} ${FOGO_Y + 70} ${CX + 200} ${FOGO_Y - 40}`} fill="none" stroke="#9aa0ab" strokeWidth={9} strokeDasharray="20 8" />
    <g transform={`translate(${CX - 20} ${FOGO_Y + 22})`}>
      <path d="M-14 -4 V-22 Q-14 -40 0 -40 Q14 -40 14 -22 V-4" fill="none" stroke={TRACO} strokeWidth={10} />
      <rect x={-26} y={-6} width={52} height={44} rx={9} fill={COR.latao} stroke={TRACO} strokeWidth={LINHA_FINA + 1} />
      <circle cx={0} cy={14} r={6} fill={TRACO} />
    </g>
  </g>
);

const Lenha: React.FC = () => {
  const toras: React.ReactNode[] = [];
  const fileiras = [{n: 6, y: 760}, {n: 5, y: 706}, {n: 4, y: 652}, {n: 3, y: 598}];
  fileiras.forEach((fl, r) => {
    for (let i = 0; i < fl.n; i++) {
      const x = 1465 + r * 28 + i * 58;
      const y = fl.y + (ruido(r * 9 + i) - 0.5) * 8;
      toras.push(
        <g key={`to${r}-${i}`}>
          <rect x={x - 6} y={y - 28} width={150 - r * 6} height={54} rx={24} fill={ruido(r + i * 5) > 0.5 ? COR.madeira : COR.madeiraClara} stroke={TRACO} strokeWidth={LINHA_FINA + 1} />
          <ellipse cx={x + 6} cy={y - 1} rx={21} ry={26} fill={COR.madeiraRealce} stroke={TRACO} strokeWidth={LINHA_FINA} />
          <ellipse cx={x + 6} cy={y - 1} rx={12} ry={15} fill="none" stroke={COR.madeira} strokeWidth={3} />
          <circle cx={x + 6} cy={y - 1} r={3} fill={COR.madeiraEscura} />
        </g>,
      );
    }
  });
  return (
    <g>
      <ellipse cx={1600} cy={790} rx={230} ry={24} fill="#0f0a07" opacity={0.55} />
      {toras}
      {/* pilha de carvão */}
      <path d="M1150 780 Q1175 700 1235 706 Q1260 690 1290 730 Q1330 740 1346 784 Z" fill="#1d1916" stroke={TRACO} strokeWidth={LINHA} />
      {[0, 1, 2, 3, 4, 5, 6].map((i) => <path key={`cv${i}`} d={`M${1175 + i * 24} ${760 - (i % 3) * 14} l9 -9 l9 10 l-8 8 Z`} fill="#3b3430" stroke={TRACO} strokeWidth={2} />)}
      {/* carrinho de mão / sacos de carvão */}
      <g transform="translate(1850 760)">
        <path d="M-80 20 Q-90 -90 -50 -110 Q0 -130 50 -110 Q80 -90 70 20 Z" fill="#a89572" stroke={TRACO} strokeWidth={LINHA} />
        <path d="M-46 -108 q46 -22 92 0" fill="none" stroke={TRACO} strokeWidth={5} />
        <text y={-30} textAnchor="middle" fontFamily="Bangers" fontSize={34} fill="#3a2a1c" transform="rotate(-4)">CARVÃO</text>
      </g>
    </g>
  );
};

const Ferramentas: React.FC<{frame: number}> = ({frame}) => (
  <g>
    {/* pá encostada na caldeira */}
    <g transform="translate(395 520) rotate(-7)">
      <rect x={-6} y={-30} width={12} height={300} rx={6} fill={COR.madeira} stroke={TRACO} strokeWidth={LINHA_FINA + 1} />
      <path d="M-50 270 Q-52 340 0 360 Q52 340 50 270 Q0 290 -50 270 Z" fill={COR.ferro} stroke={TRACO} strokeWidth={LINHA} />
      <path d="M-30 290 q4 36 12 52" stroke={COR.ferroClaro} strokeWidth={5} fill="none" />
      <path d="M-14 -34 h28" stroke={TRACO} strokeWidth={10} strokeLinecap="round" />
    </g>
    {/* atiçador pendurado em gancho */}
    <path d="M1020 500 v30 h24" stroke={TRACO} strokeWidth={5} fill="none" />
    <path d="M1048 500 v240 q0 18 -20 18" stroke={TRACO} strokeWidth={13} fill="none" strokeLinecap="round" />
    <path d="M1048 500 v240 q0 18 -20 18" stroke={COR.ferro} strokeWidth={7} fill="none" strokeLinecap="round" />
    {/* balde de zinco */}
    <g transform="translate(260 770)">
      <ellipse cx={0} cy={14} rx={80} ry={14} fill="#0f0a07" opacity={0.5} />
      <path d="M-60 -70 L-48 10 Q0 24 48 10 L60 -70 Z" fill="#8b9199" stroke={TRACO} strokeWidth={LINHA} />
      <path d="M-60 -70 Q0 -50 60 -70" fill="#2a2d33" stroke={TRACO} strokeWidth={LINHA_FINA} />
      <path d="M-56 -90 Q0 -150 56 -90" fill="none" stroke={TRACO} strokeWidth={5} />
      <path d="M-40 -56 L-34 0" stroke="#d6dae0" strokeWidth={8} strokeLinecap="round" opacity={0.75} />
      <path d="M-30 -20 q8 20 -2 34" stroke={COR.ferrugem} strokeWidth={5} fill="none" />
      <text y={-2} textAnchor="middle" fontFamily="Poppins" fontWeight={700} fontSize={16} fill="#2a2d33">ÁGUA?</text>
    </g>
    {/* lampião fraco pendurado */}
    <g transform="translate(1260 120)">
      <path d="M0 -60 V0" stroke={TRACO} strokeWidth={5} />
      <g transform={`rotate(${Math.sin(frame / 17) * 1.5})`}>
        <path d="M-22 0 H22 L28 60 H-28 Z" fill="#3a2e1f" stroke={TRACO} strokeWidth={LINHA_FINA + 1} />
        <rect x={-18} y={10} width={36} height={44} rx={8} fill={COR.luz} opacity={0.5 + 0.2 * chama(frame, 4)} stroke={TRACO} strokeWidth={3} />
        <ellipse cx={0} cy={36} rx={6} ry={11} fill="#ffe29a" />
        <path d="M-26 62 H26" stroke={TRACO} strokeWidth={6} />
      </g>
    </g>
  </g>
);

const Detalhes: React.FC<{frame: number}> = ({frame}) => (
  <g>
    {/* teia no canto */}
    <path d="M0 70 Q70 90 180 70 M0 70 Q40 130 20 200 M0 70 L130 140 M0 70 Q30 90 90 110" stroke="#d9d2c5" strokeWidth={2.2} fill="none" opacity={0.6} />
    {/* rato espiando atrás da lenha */}
    <g transform={`translate(1425 755) scale(${1})`}>
      <ellipse cx={0} cy={0} rx={22} ry={15} fill="#7a7068" stroke={TRACO} strokeWidth={3} />
      <circle cx={-14} cy={-12} r={8} fill="#8c8278" stroke={TRACO} strokeWidth={3} />
      <circle cx={-14} cy={-12} r={4} fill="#d9a3a0" />
      <circle cx={-16} cy={-2} r={3} fill={frame % 90 > 84 ? '#7a7068' : '#fff'} stroke={TRACO} strokeWidth={1.5} />
      <circle cx={-17} cy={-2} r={1.4} fill={TRACO} />
      <path d="M-26 2 l-12 3 M-26 5 l-12 7" stroke={TRACO} strokeWidth={1.5} />
    </g>
    {/* rabisco SOCORRO quase apagado */}
    <text x={1530} y={330} fontFamily="Bangers" fontSize={30} fill="#2a221c" opacity={0.28} transform="rotate(-5 1530 330)">SOCORRO</text>
    <text x={1220} y={575} fontFamily="Poppins" fontWeight={700} fontSize={19} fill="#d9cfa8" opacity={0.7} transform="rotate(2 1220 575)">NÃO TOQUE</text>
    <rect x={1190} y={545} width={140} height={44} rx={6} fill="none" stroke="#d9cfa8" strokeWidth={2} opacity={0.5} />
    {/* aranha */}
    <g>
      <path d="M96 100 V150" stroke="#d9d2c5" strokeWidth={1.5} opacity={0.7} />
      <circle cx={96} cy={158 + Math.sin(frame / 25) * 6} r={7} fill="#1b1613" />
    </g>
  </g>
);

const Armadilha: React.FC = () => (
  <g transform="translate(1000 905)">
    <ellipse cx={0} cy={26} rx={125} ry={20} fill="#0f0a07" opacity={0.5} />
    <ellipse cx={0} cy={0} rx={62} ry={24} fill="none" stroke={TRACO} strokeWidth={14} />
    <ellipse cx={0} cy={0} rx={62} ry={24} fill="none" stroke="#7a5a3a" strokeWidth={7} />
    {/* mandíbulas abertas com dentes */}
    <path d="M-62 0 Q-70 -110 -10 -128 Q-6 -70 -22 -4 Z" fill="#8b6a48" stroke={TRACO} strokeWidth={LINHA_FINA + 1} />
    <path d="M62 0 Q70 -110 10 -128 Q6 -70 22 -4 Z" fill="#8b6a48" stroke={TRACO} strokeWidth={LINHA_FINA + 1} />
    {[-48, -38, -28, -18].map((x, i) => <path key={`dl${i}`} d={`M${x} ${-30 - i * 22} l12 ${-8} l-3 16 Z`} fill="#b9bec6" stroke={TRACO} strokeWidth={2} />)}
    {[48, 38, 28, 18].map((x, i) => <path key={`dr${i}`} d={`M${x} ${-30 - i * 22} l-12 ${-8} l3 16 Z`} fill="#b9bec6" stroke={TRACO} strokeWidth={2} />)}
    <ellipse cx={0} cy={4} rx={24} ry={10} fill="#a4532a" stroke={TRACO} strokeWidth={3} />
    <path d="M62 8 Q120 30 170 14" stroke={TRACO} strokeWidth={9} fill="none" strokeDasharray="10 4" />
    <path d="M-50 -40 q10 -30 24 -60" stroke="#c8b99a" strokeWidth={4} fill="none" opacity={0.6} />
    <ellipse cx={-30} cy={-20} rx={9} ry={5} fill={COR.ferrugem} opacity={0.8} />
  </g>
);

const Bilhete: React.FC<{frame: number}> = ({frame}) => {
  const br = 0.45 + 0.25 * Math.sin(frame / 6);
  return (
    <g transform="translate(1525 920) rotate(-8)">
      <ellipse cx={0} cy={0} rx={110} ry={40} fill={COR.luzForte} opacity={br * 0.45} />
      <path d="M-46 -26 L44 -34 L50 24 L-40 30 Z" fill={COR.papel} stroke={TRACO} strokeWidth={LINHA_FINA} />
      <path d="M-46 -26 L-34 -24 L-40 -12 Z M40 22 L50 24 L44 8 Z" fill="#6a4426" />
      <path d="M-36 -10 h66 M-34 2 h56 M-34 14 h62" stroke="#6a5a45" strokeWidth={3} strokeLinecap="round" />
      <path d="M-46 -26 L-40 30" stroke="#8a5a2e" strokeWidth={5} opacity={0.6} />
    </g>
  );
};

// ---------- exports ----------
export const FundoCaldeira: React.FC<PropsSala> = ({frame, apagada = false, inundada = false, trancada = false, armadilha = false, bilhete = false, digito = null}) => {
  void inundada;
  const f = apagada ? 0.12 : chama(frame, 1.7);
  return (
    <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0}}>
      <defs>
        <radialGradient id={`${P}fogo`} cx="50%" cy="50%" r="50%">
          <stop offset="0%" stopColor="#ff7a2a" stopOpacity={0.85} />
          <stop offset="45%" stopColor="#d9461a" stopOpacity={0.4} />
          <stop offset="100%" stopColor="#8a1a08" stopOpacity={0} />
        </radialGradient>
        <radialGradient id={`${P}lamp`} cx="50%" cy="50%" r="50%">
          <stop offset="0%" stopColor="#ffd37a" stopOpacity={0.5} />
          <stop offset="100%" stopColor="#ffd37a" stopOpacity={0} />
        </radialGradient>
        <linearGradient id={`${P}raio`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#cfe0ff" stopOpacity={0.55} />
          <stop offset="100%" stopColor="#cfe0ff" stopOpacity={0} />
        </linearGradient>
      </defs>
      <Parede />
      <Pista digito={digito} />
      <Canos frame={frame} apagada={apagada} />
      <Grade frame={frame} />
      <Chao />
      <Lenha />
      {/* nicho escuro onde o corpo é escondido */}
      <ellipse cx={ESCONDERIJO_CALDEIRA.x} cy={800} rx={80} ry={26} fill="#0a0604" opacity={0.85} />
      <Caldeira frame={frame} apagada={apagada} trancada={trancada} />
      <Ferramentas frame={frame} />
      <Detalhes frame={frame} />
      {armadilha && <Armadilha />}
      {bilhete && <Bilhete frame={frame} />}
      {/* poças de luz (fogo no chão) e do lampião */}
      <ellipse cx={CX - 20} cy={860} rx={720 * (0.9 + 0.1 * f)} ry={230} fill={`url(#${P}fogo)`} opacity={apagada ? 0.15 : 1} />
      <ellipse cx={1260} cy={190} rx={230} ry={230} fill={`url(#${P}lamp)`} opacity={0.35 + 0.15 * chama(frame, 4)} />
    </svg>
  );
};

export const FrenteCaldeira: React.FC<PropsSala> = ({frame, apagada = false, inundada = false}) => {
  const f = apagada ? 0.1 : chama(frame, 1.7);
  const onda = (y: number, amp: number, fase: number) => {
    let d = `M-20 ${y}`;
    for (let x = -20; x <= 1960; x += 40) d += ` L${x} ${y + Math.sin(x / 90 + frame / 9 + fase) * amp}`;
    return d + ` V${H + 10} H-20 Z`;
  };
  return (
    <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0}}>
      <defs>
        <radialGradient id={`${P}vin`} cx="50%" cy="58%" r="75%">
          <stop offset="45%" stopColor="#000" stopOpacity={0} />
          <stop offset="100%" stopColor="#000" stopOpacity={0.8} />
        </radialGradient>
        <radialGradient id={`${P}breu`} cx="38%" cy="68%" r="65%">
          <stop offset="0%" stopColor="#050203" stopOpacity={0.35} />
          <stop offset="35%" stopColor="#050203" stopOpacity={0.9} />
          <stop offset="100%" stopColor="#020102" stopOpacity={0.97} />
        </radialGradient>
        <linearGradient id={`${P}agua`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#5a8fc4" stopOpacity={0.75} />
          <stop offset="100%" stopColor="#1d3550" stopOpacity={0.93} />
        </linearGradient>
        <radialGradient id={`${P}reflexo`} cx="50%" cy="50%" r="50%">
          <stop offset="0%" stopColor="#ff8a3a" stopOpacity={0.7} />
          <stop offset="100%" stopColor="#ff8a3a" stopOpacity={0} />
        </radialGradient>
      </defs>
      {inundada && (
        <g>
          <path d={onda(840, 5, 0)} fill={`url(#${P}agua)`} />
          <ellipse cx={CX - 20} cy={880} rx={330} ry={46} fill={`url(#${P}reflexo)`} opacity={apagada ? 0.2 : 0.9 * f} />
          {/* ondas claras */}
          {[0, 1, 2].map((k) => (
            <path key={`ok${k}`} d={(() => { let d = `M0 ${860 + k * 55}`; for (let x = 0; x <= 1920; x += 40) d += ` L${x} ${860 + k * 55 + Math.sin(x / 70 + frame / 7 + k * 2) * 5}`; return d; })()} stroke="#bfe0ff" strokeWidth={3} fill="none" opacity={0.4} />
          ))}
          {/* vapor onde a água toca a caldeira */}
          {[0, 1, 2, 3, 4, 5, 6, 7].map((k) => {
            const t = ((frame * 1.2 + k * 11) % 88) / 88;
            return <circle key={`vv${k}`} cx={CX - 270 + k * 76 + Math.sin(t * 5 + k) * 22} cy={830 - t * 170} r={20 + t * 46} fill="#eaf0f4" opacity={(1 - t) * 0.5} />;
          })}
          {/* objetos boiando */}
          <ellipse cx={1030 + Math.sin(frame / 20) * 10} cy={868} rx={42} ry={10} fill="#5a3620" stroke={TRACO} strokeWidth={3} />
        </g>
      )}
      {/* cano em primeiro plano na borda esquerda */}
      <g>
        <rect x={-10} y={-10} width={96} height={1100} fill="#3a3d45" stroke={TRACO} strokeWidth={LINHA + 2} />
        <rect x={14} y={-10} width={18} height={1100} fill={COR.ferroClaro} opacity={0.45} />
        <rect x={60} y={-10} width={26} height={1100} fill="#101216" opacity={0.5} />
        {[160, 560].map((y) => <rect key={`fq${y}`} x={-22} y={y} width={132} height={30} rx={8} fill="#2b2e35" stroke={TRACO} strokeWidth={LINHA} />)}
        <path d="M20 310 l60 34 M16 700 l66 -14" stroke={COR.ferrugem} strokeWidth={9} opacity={0.7} />
        {!apagada && [0, 1, 2].map((k) => { const t = ((frame * 1.3 + k * 25) % 75) / 75; return <circle key={`vc${k}`} cx={90 + t * 30} cy={560 - t * 100} r={14 + t * 36} fill="#eaf0f4" opacity={(1 - t) * 0.45} />; })}
      </g>
      {/* fumaça e fagulhas em primeiro plano */}
      {!apagada && [0, 1, 2, 3, 4, 5].map((k) => {
        const t = ((frame * 0.9 + k * 22) % 130) / 130;
        return <circle key={`fm${k}`} cx={400 + k * 230 + Math.sin(t * 6 + k) * 40} cy={1000 - t * 700} r={40 + t * 80} fill="#18130f" opacity={(1 - t) * 0.16} />;
      })}
      {!apagada && [0, 1, 2, 3, 4, 5, 6, 7, 8].map((k) => {
        const t = ((frame * 1.5 + k * 13) % 110) / 110;
        return <circle key={`ff${k}`} cx={500 + k * 120 + Math.sin(t * 8 + k * 2) * 30} cy={1040 - t * 640} r={3 + ruido(k) * 2.5} fill="#ffb347" opacity={(1 - t) * 0.9} />;
      })}
      {/* escuridão e vinheta */}
      {apagada && <rect width={W} height={H} fill={`url(#${P}breu)`} />}
      <rect width={W} height={H} fill={`url(#${P}vin)`} />
      <rect width={W} height={H} fill="#1a0a04" opacity={apagada ? 0.15 : 0.1} />
    </svg>
  );
};
