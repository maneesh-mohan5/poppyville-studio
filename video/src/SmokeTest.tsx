import React from 'react';
import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';

// A 3-second install check: a pen tip zooms in and a ball rolls. Not part of any video.
export const SmokeTest: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const zoom = spring({frame, fps, config: {damping: 14}});
  const roll = interpolate(frame, [0, 90], [0, 720]);
  return (
    <AbsoluteFill style={{background: 'linear-gradient(#FFE9C7, #F7B267)', alignItems: 'center', justifyContent: 'center'}}>
      <div style={{transform: `scale(${0.6 + zoom * 0.6})`, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
        <div style={{width: 120, height: 700, borderRadius: 60, background: '#3D6FB6'}} />
        <div style={{width: 0, height: 0, borderLeft: '60px solid transparent', borderRight: '60px solid transparent', borderTop: '140px solid #C9CED6'}} />
        <div style={{width: 40, height: 40, marginTop: -6, borderRadius: 20, background: 'radial-gradient(circle at 35% 35%, #fff, #8A929C)', transform: `rotate(${roll}deg)`}} />
      </div>
      <div style={{position: 'absolute', top: 120, fontFamily: 'Arial', fontSize: 64, fontWeight: 800, color: '#1F2A44'}}>Remotion works!</div>
      <div style={{position: 'absolute', bottom: 80, fontFamily: 'Arial', fontSize: 40, color: '#1F2A44'}}>PROTOTYPE · install check</div>
    </AbsoluteFill>
  );
};
