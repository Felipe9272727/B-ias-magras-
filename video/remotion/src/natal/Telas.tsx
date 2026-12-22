// (provisório) só a legenda, para a folha de contato
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {TL} from './tempo';
export const Telas: React.FC<{t: number}> = ({t}) => { const f = TL.falas.find((x) => x.k !== 'N' && t >= x.t && t < x.t + x.d); return <AbsoluteFill>{f ? <div style={{position: 'absolute', bottom: 50, left: 200, right: 200, textAlign: 'center', color: '#fff', font: '700 40px Poppins', textShadow: '0 0 8px #000'}}>{f.q}: {f.tx}</div> : null}</AbsoluteFill>; };
