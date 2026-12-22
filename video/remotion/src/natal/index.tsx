import React from 'react';
import {Composition, registerRoot} from 'remotion';
import {Filme} from './Filme';
import {Medida} from './Medida';
import {Prancha} from './Testes';
import {DUR} from './tempo';
registerRoot(() => (
  <>
    <Composition id="Filme" component={Filme} durationInFrames={Math.round(DUR * 60)} fps={60} width={1920} height={1080} defaultProps={{guia: false}} />
    {/* folha de contato: o mesmo filme a 2 quadros por segundo, com o tempo escrito */}
    <Composition id="Contato" component={Filme} durationInFrames={Math.floor(DUR * 2)} fps={2} width={1920} height={1080} defaultProps={{guia: true}} />
    <Composition id="Contato1" component={Filme} durationInFrames={Math.floor(DUR)} fps={1} width={1920} height={1080} defaultProps={{guia: true}} />
    <Composition id="Prancha" component={Prancha} durationInFrames={600} fps={60} width={1920} height={1080} defaultProps={{tipo: 'elenco'}} />
    <Composition id="Medida" component={Medida} durationInFrames={1} fps={60} width={960} height={540} />
  </>
));
