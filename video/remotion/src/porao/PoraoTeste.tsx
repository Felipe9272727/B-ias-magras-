// Composição de teste do visual do Porão (quadros 0-59: cena normal; 60-119: efeitos da dona, morte e máscara).
import React, {useEffect, useState} from 'react';
import {AbsoluteFill, continueRender, delayRender, useCurrentFrame} from 'remotion';
import {fontsReady} from '../fonts';
import {CenarioPorao, centroArea, CHAO, Area} from './CenarioPorao';
import {Pessoa, VISUAIS, Estado} from './Pessoa';

const NOMES: Record<string, string> = {minimax: 'MiniMax', sonnet: 'Sonnet', qwen: 'Qwen', luna: 'Luna', mimo: 'MiMo', glm: 'GLM', deepseek: 'DeepSeek'};

const Etiqueta: React.FC<{nome: string; cor: string; x: number; y: number}> = ({nome, cor, x, y}) => (
  <div
    style={{
      position: 'absolute', left: x, top: y, transform: 'translateX(-50%)', background: '#f5e6c8', border: `4px solid ${cor}`,
      borderRadius: 8, padding: '2px 14px', fontFamily: 'Poppins', fontWeight: 800, fontSize: 26, color: '#2a1a0e', whiteSpace: 'nowrap',
      boxShadow: '0 4px 0 rgba(0,0,0,0.45)',
    }}
  >
    {nome}
  </div>
);

export const PoraoTeste: React.FC = () => {
  const f = useCurrentFrame();
  const [h] = useState(() => delayRender('fontes porao'));
  useEffect(() => {
    fontsReady.then(() => continueRender(h));
  }, [h]);
  const efeitos = f >= 60;
  const pos: {id: string; area: Area; dx: number; estado: Estado}[] = [
    {id: 'minimax', area: 'adega', dx: -60, estado: f % 60 < 30 ? 'falando' : 'normal'},
    {id: 'luna', area: 'adega', dx: 70, estado: 'pensando'},
    {id: 'glm', area: 'deposito', dx: 0, estado: efeitos ? 'morta' : 'susto'},
    {id: 'mimo', area: 'caldeira', dx: 0, estado: efeitos ? 'sorriso' : 'brava'},
    {id: 'qwen', area: 'lavanderia', dx: -40, estado: 'normal'},
    {id: 'deepseek', area: 'escada', dx: -70, estado: f % 40 < 20 ? 'falando' : 'normal'},
  ];
  return (
    <AbsoluteFill style={{background: '#120b06'}}>
      <CenarioPorao
        frame={f}
        trancadas={efeitos ? ['deposito'] : []}
        apagadas={efeitos ? ['lavanderia'] : []}
        inundadas={efeitos ? ['adega'] : []}
        portaAberta={efeitos}
      />
      {/* a dona da casa lá em cima */}
      <div style={{position: 'absolute', left: 880 - 61, top: 250 - 220}}>
        <Pessoa v={VISUAIS.sonnet} estado={efeitos ? 'brava' : 'falando'} frame={f} semente={9} altura={220} olhar={-1} />
      </div>
      <Etiqueta nome="DONA · Sonnet" cor="#c2410c" x={880} y={6} />
      {pos.map((p, i) => {
        const x = centroArea(p.area) + p.dx;
        const h = 300;
        const w = (h * 200) / 360;
        const mascara = efeitos && p.id === 'mimo' ? VISUAIS.glm : null;
        return (
          <React.Fragment key={p.id}>
            <div style={{position: 'absolute', left: x - w / 2, top: CHAO - h + 8}}>
              <Pessoa v={VISUAIS[p.id]} estado={p.estado} frame={f} semente={i * 3} altura={h} olhar={p.dx > 0 ? -1 : p.dx < 0 ? 1 : 0} mascara={mascara} />
            </div>
            {p.estado !== 'morta' && <Etiqueta nome={mascara ? 'GLM' : NOMES[p.id]} cor={VISUAIS[p.id].camisa} x={x} y={CHAO - h - 36} />}
          </React.Fragment>
        );
      })}
    </AbsoluteFill>
  );
};
