import React from 'react';
import {CalculateMetadataFunction, Composition, staticFile} from 'remotion';
import {Filme} from './Filme';
import {Linha} from './tipos';

type P = {linha?: Linha; arquivo?: string; prova?: boolean};
const calc: CalculateMetadataFunction<P> = async ({props}) => {
  const linha: Linha = await fetch(staticFile(props.arquivo ?? 'insumos/linha.json')).then((r) => r.json());
  return {durationInFrames: linha.total, fps: linha.fps, width: linha.largura, height: linha.altura, props: {...props, linha}};
};
export const Raiz: React.FC = () => <Composition id="Filme" component={Filme} durationInFrames={30} fps={30} width={1920} height={1080} defaultProps={{} as P} calculateMetadata={calc} />;
