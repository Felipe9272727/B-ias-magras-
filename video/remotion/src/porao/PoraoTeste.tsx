// Composição de teste do visual do Porão: cada bloco de 30 quadros mostra uma cena.
// 0 visão geral · 1 adega · 2 depósito (corpo escondido) · 3 caldeira (traidora disfarçada) · 4 lavanderia (apagada)
// 5 escada (porta aberta) · 6 casa da dona (enfurecida) · 7 visão geral com efeitos
import React, {useEffect, useState} from 'react';
import {AbsoluteFill, continueRender, delayRender, useCurrentFrame} from 'remotion';
import {fontsReady} from '../fonts';
import {CenarioPorao, centroArea, CHAO, Area} from './CenarioPorao';
import {Pessoa, VISUAIS, Estado, Visual} from './Pessoa';
import {CHAO_CLOSE, ALTURA_CLOSE, PropsSala} from './estilo';
import {FundoAdega, FrenteAdega, VAGAS_ADEGA} from './SalaAdega';
import {FundoDeposito, FrenteDeposito, VAGAS_DEPOSITO, ESCONDERIJO_DEPOSITO} from './SalaDeposito';
import {FundoCaldeira, FrenteCaldeira, VAGAS_CALDEIRA} from './SalaCaldeira';
import {FundoLavanderia, FrenteLavanderia, VAGAS_LAVANDERIA} from './SalaLavanderia';
import {FundoEscada, FrenteEscada, VAGAS_ESCADA} from './SalaEscada';
import {FundoCasa, FrenteCasa, VAGA_DONA} from './CasaDona';

const NOMES: Record<string, string> = {minimax: 'MiniMax', sonnet: 'Sonnet', qwen: 'Qwen', luna: 'Luna', mimo: 'MiMo', glm: 'GLM', deepseek: 'DeepSeek'};
const PROP = 220 / 400;

const Etiqueta: React.FC<{nome: string; cor: string; x: number; y: number; grande?: boolean}> = ({nome, cor, x, y, grande}) => (
  <div
    style={{
      position: 'absolute', left: x, top: y, transform: 'translateX(-50%)', background: '#f5e6c8', border: `${grande ? 6 : 4}px solid ${cor}`,
      borderRadius: 10, padding: grande ? '4px 22px' : '2px 14px', fontFamily: 'Poppins', fontWeight: 800, fontSize: grande ? 40 : 26,
      color: '#2a1a0e', whiteSpace: 'nowrap', boxShadow: '0 5px 0 rgba(0,0,0,0.45)',
    }}
  >
    {nome}
  </div>
);

type Ator = {id: string; x: number; estado: Estado; olhar?: number; mascara?: Visual | null; fala?: boolean; nome?: string};

const Atores: React.FC<{atores: Ator[]; f: number; chao: number; altura: number; etiqueta?: boolean}> = ({atores, f, chao, altura, etiqueta = true}) => (
  <>
    {atores.map((a, i) => {
      const w = altura * PROP;
      return (
        <React.Fragment key={a.id + i}>
          <div style={{position: 'absolute', left: a.x - w / 2, top: chao - altura}}>
            <Pessoa v={VISUAIS[a.id]} estado={a.estado} frame={f} semente={i * 7 + 3} altura={altura} olhar={a.olhar ?? 0} mascara={a.mascara ?? null} fala={a.fala} />
          </div>
          {etiqueta && a.estado !== 'morta' && (
            <Etiqueta nome={a.nome ?? NOMES[a.id]} cor={VISUAIS[a.id].camisa} x={a.x} y={chao - altura - (altura > 400 ? 70 : 40)} grande={altura > 400} />
          )}
        </React.Fragment>
      );
    })}
  </>
);

const Close: React.FC<{Fundo: React.FC<PropsSala>; Frente: React.FC<PropsSala>; props: PropsSala; atores: Ator[]; extra?: React.ReactNode}> = ({Fundo, Frente, props, atores, extra}) => (
  <AbsoluteFill>
    <Fundo {...props} />
    {extra}
    <Atores atores={atores} f={props.frame} chao={CHAO_CLOSE} altura={ALTURA_CLOSE} />
    <Frente {...props} />
  </AbsoluteFill>
);

export const PoraoTeste: React.FC = () => {
  const f = useCurrentFrame();
  const [h] = useState(() => delayRender('fontes porao'));
  useEffect(() => {
    fontsReady.then(() => continueRender(h));
  }, [h]);
  const cena = Math.floor(f / 30);
  const fala = f % 20 < 12;

  if (cena === 1)
    return (
      <Close Fundo={FundoAdega} Frente={FrenteAdega} props={{frame: f, digito: '5', bilhete: true}}
        atores={[
          {id: 'qwen', x: VAGAS_ADEGA[0], estado: 'apontando', olhar: 1, fala: true},
          {id: 'luna', x: VAGAS_ADEGA[3], estado: 'susto', olhar: -1},
          {id: 'mimo', x: VAGAS_ADEGA[5], estado: 'desconfiada', olhar: -1},
        ]} />
    );
  if (cena === 2)
    return (
      <Close Fundo={FundoDeposito} Frente={FrenteDeposito} props={{frame: f, digito: '2', trancada: true}}
        extra={
          <div style={{position: 'absolute', left: ESCONDERIJO_DEPOSITO.x - (420 * PROP) / 2, top: ESCONDERIJO_DEPOSITO.y - 420}}>
            <Pessoa v={VISUAIS.glm} estado="morta" frame={f} altura={420} />
          </div>
        }
        atores={[
          {id: 'deepseek', x: VAGAS_DEPOSITO[1], estado: 'cochichando', olhar: 1, fala},
          {id: 'minimax', x: VAGAS_DEPOSITO[3], estado: 'pensando', olhar: -1},
        ]} />
    );
  if (cena === 3)
    return (
      <Close Fundo={FundoCaldeira} Frente={FrenteCaldeira} props={{frame: f, digito: '6', armadilha: true}}
        atores={[
          {id: 'mimo', x: VAGAS_CALDEIRA[1], estado: 'sorriso', olhar: 1, mascara: VISUAIS.glm, nome: 'GLM', fala},
          {id: 'luna', x: VAGAS_CALDEIRA[3], estado: 'desconfiada', olhar: -1},
        ]} />
    );
  if (cena === 4)
    return (
      <Close Fundo={FundoLavanderia} Frente={FrenteLavanderia} props={{frame: f, digito: '0', apagada: true}}
        atores={[
          {id: 'qwen', x: VAGAS_LAVANDERIA[1], estado: 'susto', olhar: 1},
          {id: 'deepseek', x: VAGAS_LAVANDERIA[4], estado: 'brava', olhar: -1, fala},
        ]} />
    );
  if (cena === 5)
    return (
      <AbsoluteFill>
        <FundoEscada frame={f} portaAberta codigo="5260" passaram={2} />
        <Atores f={f} chao={CHAO_CLOSE} altura={ALTURA_CLOSE}
          atores={[
            {id: 'luna', x: VAGAS_ESCADA[0], estado: 'sorriso', olhar: 1, fala},
            {id: 'glm', x: VAGAS_ESCADA[2], estado: 'susto', olhar: 1},
            {id: 'deepseek', x: VAGAS_ESCADA[4], estado: 'chorando', olhar: -1},
          ]} />
        <FrenteEscada frame={f} portaAberta codigo="5260" passaram={2} />
      </AbsoluteFill>
    );
  if (cena === 6)
    return (
      <AbsoluteFill>
        <FundoCasa frame={f} radioAtivo enfurecida trancadas={['escada']} apagadas={['adega']} jogandoBilhete />
        <div style={{position: 'absolute', left: VAGA_DONA.x - (VAGA_DONA.altura * PROP) / 2, top: VAGA_DONA.y - VAGA_DONA.altura}}>
          <Pessoa v={VISUAIS.sonnet} estado="brava" frame={f} altura={VAGA_DONA.altura} sentada fala olhar={-1} />
        </div>
        <FrenteCasa frame={f} radioAtivo enfurecida trancadas={['escada']} apagadas={['adega']} jogandoBilhete />
        <Etiqueta nome="A DONA · Sonnet" cor="#c2410c" x={VAGA_DONA.x} y={VAGA_DONA.y - VAGA_DONA.altura - 80} grande />
      </AbsoluteFill>
    );

  // visão geral
  const efeitos = cena >= 7;
  const pos: {id: string; area: Area; dx: number; estado: Estado}[] = [
    {id: 'minimax', area: 'adega', dx: -60, estado: fala ? 'falando' : 'normal'},
    {id: 'luna', area: 'adega', dx: 70, estado: 'pensando'},
    {id: 'glm', area: 'deposito', dx: 0, estado: efeitos ? 'morta' : 'susto'},
    {id: 'mimo', area: 'caldeira', dx: 0, estado: efeitos ? 'sorriso' : 'desconfiada'},
    {id: 'qwen', area: 'lavanderia', dx: -40, estado: 'normal'},
    {id: 'deepseek', area: 'escada', dx: -70, estado: fala ? 'falando' : 'normal'},
  ];
  return (
    <AbsoluteFill style={{background: '#120b06'}}>
      <CenarioPorao frame={f} trancadas={efeitos ? ['deposito'] : []} apagadas={efeitos ? ['lavanderia'] : []} inundadas={efeitos ? ['adega'] : []} portaAberta={efeitos} />
      <Atores f={f} chao={CHAO} altura={300}
        atores={pos.map((p) => ({id: p.id, x: centroArea(p.area) + p.dx, estado: p.estado, olhar: p.dx > 0 ? -1 : p.dx < 0 ? 1 : 0,
          mascara: efeitos && p.id === 'mimo' ? VISUAIS.glm : null, nome: efeitos && p.id === 'mimo' ? 'GLM' : undefined}))} />
    </AbsoluteFill>
  );
};
