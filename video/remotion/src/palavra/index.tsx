import React from 'react';
import {Composition, registerRoot} from 'remotion';
import {calcPalavra, PalavraVideo} from './PalavraVideo';
registerRoot(() => <Composition id="PalavraVideo" component={PalavraVideo} durationInFrames={300} fps={30} width={1920} height={1080} defaultProps={{tl: null}} calculateMetadata={calcPalavra} />);
