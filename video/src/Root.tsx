import React from 'react';
import {Composition} from 'remotion';
import {SmokeTest} from './SmokeTest';
import {PenRough} from './PenRough';

export const Root: React.FC = () => (
  <>
    <Composition id="SmokeTest" component={SmokeTest} durationInFrames={90} fps={30} width={1080} height={1920} />
    <Composition id="GX0001-PenRough" component={PenRough} durationInFrames={900} fps={30} width={1080} height={1920} />
  </>
);
