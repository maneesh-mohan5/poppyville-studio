// GS-0004 riddle short (answer: footsteps). Pip asks, Benny guesses, countdown, reveal on a beach.
import React from 'react';
import {AbsoluteFill, Audio, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import tlJson from '../../public/GS-0004/timeline.json';
import {Benny} from '../kit/Benny';
import {Pip} from '../kit/Pip';
import {Camera, Captions, clamp, Glow, lerp, mouthFor, rnd, sceneAt, SceneIn, Sparkles, Timeline, Vignette} from '../kit/fx';

const tl = tlJson as Timeline;
type P = {t: number; l: number; d: number};
const bt = (t: number) => mouthFor(tl, t, 'BENNY');
const pt = (t: number) => mouthFor(tl, t, 'PIP');
const sp = (l: number, delay = 0, damping = 10) => spring({frame: (l - delay) * 30, fps: 30, config: {damping}});

const Stage: React.FC<{t: number; a: string; b: string}> = ({t, a, b}) => (
  <g>
    <defs><radialGradient id="stage" cx="0.5" cy="0.45" r="0.75"><stop offset="0" stopColor={a} /><stop offset="1" stopColor={b} /></radialGradient></defs>
    <rect x={-300} y={-300} width={1680} height={2520} fill="url(#stage)" />
    <g transform={`translate(540,900) rotate(${t * 8})`} opacity={0.12}>
      {Array.from({length: 16}).map((_, i) => <path key={i} d="M0,0 L-70,-1500 L70,-1500 Z" fill="#FFF" transform={`rotate(${i * 22.5})`} />)}
    </g>
    {Array.from({length: 10}).map((_, i) => {
      const y = ((rnd(i) * 2000 - t * (60 + rnd(i + 2) * 60)) % 2000 + 2000) % 2000 - 100;
      return <text key={i} x={rnd(i + 5) * 1080} y={y} fontFamily='"Arial Black", Arial' fontSize={80 + rnd(i) * 80} fill="#FFF" opacity={0.12} transform={`rotate(${rnd(i) * 40 - 20} ${rnd(i + 5) * 1080} ${y})`}>?</text>;
    })}
  </g>
);

const Ask: React.FC<P> = ({t, l, d}) => {
  const pop = sp(l, 0, 8);
  return (
    <SceneIn local={l} kind="flash">
      <Camera t={t} zoom={lerp(l, [0, d], [1.0, 1.1])} fy={1150}>
        <Stage t={t} a="#B57CFF" b="#4B1D8F" />
        <Pip t={t} x={540} y={1650} scale={2.0 * pop} talk={pt(t)} emotion="happy" armUp={l < 1 ? 1 : 0.3} look={[0, -0.3]} />
      </Camera>
    </SceneIn>
  );
};

const Guess: React.FC<P> = ({t, l}) => {
  const nope = t >= tl.scenes[1].lines[1].start;
  return (
    <Camera t={t} zoom={1.05} fy={1200} shake={nope && t - tl.scenes[1].lines[1].start < 0.3 ? 1.5 : 0}>
      <Stage t={t} a="#6FD3FF" b="#1E5FA8" />
      {!nope && Array.from({length: 12}).map((_, i) => {
        const y = ((l * (400 + rnd(i) * 300) + rnd(i + 1) * 900) % 1200) - 100;
        return <ellipse key={i} cx={rnd(i + 9) * 1080} cy={y} rx={Math.abs(Math.cos(t * 6 + i)) * 34 + 4} ry={34} fill="#FFD23F" stroke="#B8860B" strokeWidth={5} />;
      })}
      <Benny t={t} x={360} y={1780} scale={0.95} emotion={nope ? 'shock' : 'smug'} talk={bt(t)} armR={nope ? 20 : 160} elbowR={nope ? 0 : -20} look={[1, -0.5]} />
      <Pip t={t} x={830} y={1780} scale={1.0} talk={pt(t)} emotion="smug" look={[-1, 0]} />
      {nope && (
        <g transform={`translate(540,1080) scale(${sp(t - tl.scenes[1].lines[1].start, 0, 7)})`}>
          <path d="M-150,-150 L150,150 M150,-150 L-150,150" stroke="#FF3B3B" strokeWidth={60} strokeLinecap="round" />
        </g>
      )}
    </Camera>
  );
};

const Count: React.FC<P> = ({t, l}) => {
  const n = l < 0.95 ? 3 : l < 1.75 ? 2 : 1;
  const k = l < 0.95 ? l : l < 1.75 ? l - 0.95 : l - 1.75;
  const s = interpolate(k, [0, 0.15, 0.8], [1.6, 1, 0.9], clamp);
  const ring = Math.min(1, k / 0.8);
  return (
    <Camera t={t} zoom={1} shake={k < 0.1 ? 0.8 : 0}>
      <rect x={-300} y={-300} width={1680} height={2520} fill="#1B1B2F" />
      <Glow id="cg" cx={540} cy={960} r={700} color={['#FF5D5D', '#FFD23F', '#6EE7B7'][3 - n]} o={0.35} />
      <circle cx={540} cy={960} r={330} fill="none" stroke="#FFFFFF22" strokeWidth={30} />
      <circle cx={540} cy={960} r={330} fill="none" stroke="#FFF" strokeWidth={30} strokeDasharray={2073} strokeDashoffset={2073 * ring}
        transform="rotate(-90 540 960)" strokeLinecap="round" />
      <text x={540} y={1100} textAnchor="middle" fontFamily='"Arial Black", Arial' fontSize={420} fill="#FFF" transform={`translate(540,960) scale(${s}) translate(-540,-960)`}>{n}</text>
      <Pip t={t} x={880} y={1760} scale={0.8} talk={0} emotion="happy" look={[-1, -1]} />
    </Camera>
  );
};

const Answer: React.FC<P> = ({t, l, d}) => {
  const walk = l * 1.4;
  const bx = lerp(l, [0, d], [200, 860], (x) => x);
  const steps = Math.floor(walk * 2);
  return (
    <SceneIn local={l} kind="flash">
      <Camera t={t} zoom={lerp(l, [0, d], [1.2, 1.0])} fy={1250}>
        <defs><linearGradient id="beachsky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#FFB677" /><stop offset="1" stopColor="#FFE7B8" /></linearGradient></defs>
        <rect x={-300} y={-300} width={1680} height={2520} fill="url(#beachsky)" />
        <Glow id="bsun" cx={540} cy={820} r={420} color="#FFF4C0" o={0.9} />
        <circle cx={540} cy={860} r={150} fill="#FFF1C1" />
        <rect x={-300} y={980} width={1680} height={260} fill="#3FA7D6" />
        <path d={`M-300,${1240 + Math.sin(t * 2) * 10} Q0,${1200 + Math.sin(t * 2 + 1) * 20} 300,1240 T900,1240 T1500,1240 L1500,2300 L-300,2300 Z`} fill="#F4D9A6" />
        <path d={`M-300,${1240 + Math.sin(t * 2) * 10} Q0,${1200 + Math.sin(t * 2 + 1) * 20} 300,1240 T900,1240 T1500,1240`} stroke="#FFF" strokeWidth={16} fill="none" opacity={0.8} />
        {Array.from({length: steps}).map((_, i) => {
          const x = 200 + ((bx - 200) * (i + 1)) / (steps + 1) - 30;
          return <ellipse key={i} cx={x} cy={1790 + (i % 2 ? 22 : -10)} rx={30} ry={13} fill="#C9A26B" />;
        })}
        <Benny t={t} x={bx} y={1780} scale={0.85} walk={walk} emotion="happy" look={[1, 0]} />
        <Sparkles t={t} cx={540} cy={1500} r={500} n={10} />
      </Camera>
    </SceneIn>
  );
};

const End: React.FC<P> = ({t, l}) => {
  const ask = t >= tl.scenes[4].lines[1].start;
  return (
    <Camera t={t} zoom={ask ? 1.1 : 1.0} fx={ask ? 600 : 540} fy={1350}>
      <Stage t={t} a="#B57CFF" b="#4B1D8F" />
      <Benny t={t} x={360} y={1780} scale={0.95} emotion={ask ? 'sad' : 'angry'} talk={bt(t)} armL={150} armR={150} elbowL={-120} elbowR={-120} look={[1, -0.3]} />
      <Pip t={t} x={800} y={1780} scale={1.2} talk={pt(t)} emotion="happy" armUp={ask ? 0.8 : 0} look={ask ? [0, 0] : [-1, 0]} />
    </Camera>
  );
};

const SCENES: Record<string, React.FC<P>> = {ask: Ask, guess: Guess, count: Count, answer: Answer, end: End};

export const Riddle: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const s = tl.scenes[sceneAt(tl, t)];
  const C = SCENES[s.id];
  return (
    <AbsoluteFill style={{backgroundColor: '#000'}}>
      <Audio src={staticFile('GS-0004/mix.wav')} />
      <C t={t} l={t - s.start} d={s.end - s.start} />
      <Vignette strength={0.45} />
      {s.id !== 'count' && <Captions tl={tl} t={t} colors={{N: '#FFD23F', BENNY: '#7CF0FF', PIP: '#6EE7B7'}} />}
    </AbsoluteFill>
  );
};

export const riddleFrames = Math.ceil(tl.duration * 30);
