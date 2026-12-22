import React from 'react';
import {Composition, registerRoot} from 'remotion';
import {Prancha} from './Testes';
registerRoot(() => (
  <>
    <Composition id="Prancha" component={Prancha} durationInFrames={600} fps={60} width={1920} height={1080} defaultProps={{tipo: 'geral'}} />
  </>
));
