import React from 'react';
import {Composition, registerRoot} from 'remotion';
import {Item, Prancha} from './Testes';
registerRoot(() => <Composition id="Prancha" component={Prancha} durationInFrames={1} fps={60} width={1920} height={1080} defaultProps={{itens: [{peca: 'geral'}] as Item[]}} calculateMetadata={({props}) => ({durationInFrames: Math.max(1, props.itens.length)})} />);
