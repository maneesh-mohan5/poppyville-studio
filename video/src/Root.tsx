import React from 'react';
import {Composition} from 'remotion';
import {SmokeTest} from './SmokeTest';
import {PenRough} from './PenRough';
import {TheHole, theHoleFrames} from './shorts/TheHole';
import {NineNinetyNine, nineFrames} from './shorts/NineNinetyNine';
import {EmuWar, emuFrames} from './shorts/EmuWar';
import {Riddle, riddleFrames} from './shorts/Riddle';
import {VendingMachine, vendingFrames} from './shorts/VendingMachine';
import {Spotlight, spotlightFrames} from './shorts/Spotlight';

export const Root: React.FC = () => (
  <>
    <Composition id="SmokeTest" component={SmokeTest} durationInFrames={90} fps={30} width={1080} height={1920} />
    <Composition id="GX0001-PenRough" component={PenRough} durationInFrames={900} fps={30} width={1080} height={1920} />
    <Composition id="GS0001-TheHole" component={TheHole} durationInFrames={theHoleFrames} fps={30} width={1080} height={1920} />
    <Composition id="GS0002-NineNinetyNine" component={NineNinetyNine} durationInFrames={nineFrames} fps={30} width={1080} height={1920} />
    <Composition id="GS0003-EmuWar" component={EmuWar} durationInFrames={emuFrames} fps={30} width={1080} height={1920} />
    <Composition id="GS0004-Riddle" component={Riddle} durationInFrames={riddleFrames} fps={30} width={1080} height={1920} />
    <Composition id="GS0005-VendingMachine" component={VendingMachine} durationInFrames={vendingFrames} fps={30} width={1080} height={1920} />
    <Composition id="GS0006-Spotlight" component={Spotlight} durationInFrames={spotlightFrames} fps={30} width={1080} height={1920} />
  </>
);
