import React from 'react';
import {Composition, registerRoot} from 'remotion';
import {Medida} from './Medida';
import {Prancha} from './Testes';
registerRoot(() => (
  <>
    <Composition id="Prancha" component={Prancha} durationInFrames={600} fps={60} width={1920} height={1080} defaultProps={{tipo: 'elenco'}} />
    <Composition id="Medida" component={Medida} durationInFrames={1} fps={60} width={960} height={540} />
  </>
));
