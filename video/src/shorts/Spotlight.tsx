// GS-0006 "Nobody is looking at you (and that's science)": the spotlight effect. Facts in shorts/GS-0006-spotlight-effect/research.json.
import React from 'react';
import {AbsoluteFill, Audio, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import tlJson from '../../public/GS-0006/timeline.json';
import {Benny} from '../kit/Benny';
import {Pip} from '../kit/Pip';
import {Camera, Captions, Glow, lerp, mouthFor, sceneAt, SceneIn, Sparkles, Timeline, Vignette} from '../kit/fx';

const tl = tlJson as Timeline;
type P = {t: number; l: number; d: number};
const bt = (t: number) => mouthFor(tl, t, 'BENNY');
const pt = (t: number) => mouthFor(tl, t, 'PIP');
const sp = (l: number, delay = 0, damping = 10) => spring({frame: (l - delay) * 30, fps: 30, config: {damping}});
const ln = (s: number, i: number) => tl.scenes[s].lines[i];

const CROWD = [
  {x: 120, y: 1500, s: 0.62, hood: '#4EA8DE', hair: '#1B1B1B'},
  {x: 330, y: 1460, s: 0.58, hood: '#9B5DE5', hair: '#C98A3A'},
  {x: 760, y: 1460, s: 0.58, hood: '#2EC4B6', hair: '#5A2D0C'},
  {x: 960, y: 1500, s: 0.62, hood: '#F15BB5', hair: '#E2C044'},
];

const Room: React.FC<{dark?: number}> = ({dark = 0}) => (
  <g>
    <rect x={-300} y={-300} width={1680} height={1700} fill="#F7D6A8" />
    {Array.from({length: 8}).map((_, i) => <rect key={i} x={-300 + i * 220} y={-300} width={110} height={1700} fill="#F2C994" />)}
    <rect x={-300} y={1380} width={1680} height={900} fill="#A86B4A" />
    <rect x={380} y={420} width={320} height={260} rx={10} fill="#7FC8FF" stroke="#6B4423" strokeWidth={14} />
    <path d="M150,300 Q540,380 930,300" stroke="#FF6B6B" strokeWidth={8} fill="none" />
    {Array.from({length: 7}).map((_, i) => <path key={i} d={`M${200 + i * 110},${330 + Math.sin(i) * 10} l25,50 l-50,0 Z`} fill={['#FFD23F', '#7CF0A8', '#C792EA'][i % 3]} />)}
    {dark > 0 && <rect x={-300} y={-300} width={1680} height={2600} fill="#0B0B1A" opacity={dark} />}
  </g>
);

const Crowd: React.FC<{t: number; look: (i: number) => [number, number]; emotion?: 'neutral' | 'happy' | 'shock'; phones?: boolean}> = ({t, look, emotion = 'neutral', phones}) => (
  <g>
    {CROWD.map((c, i) => (
      <g key={i}>
        <Benny t={t + i * 1.3} x={c.x} y={c.y} scale={c.s} hood={c.hood} hair={c.hair} emotion={emotion} look={look(i)}
          armR={phones ? 40 : 12} elbowR={phones ? -110 : 10} flip={c.x > 540} />
        {phones && <rect x={c.x + (c.x > 540 ? -70 : 40)} y={c.y - 260} width={36} height={60} rx={6} fill="#222" stroke="#999" strokeWidth={3} />}
      </g>
    ))}
  </g>
);

const Cone: React.FC<{x: number; o?: number}> = ({x, o = 0.55}) => (
  <g>
    <defs><linearGradient id={`cone${x}`} x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#FFF8D6" stopOpacity={o} /><stop offset="1" stopColor="#FFF8D6" stopOpacity={o * 0.4} /></linearGradient></defs>
    <path d={`M${x - 40},-200 L${x + 40},-200 L${x + 260},1720 L${x - 260},1720 Z`} fill={`url(#cone${x})`} />
    <ellipse cx={x} cy={1720} rx={260} ry={50} fill="#FFF8D6" opacity={o * 0.6} />
  </g>
);

const Enter: React.FC<P> = ({t, l, d}) => {
  const bx = lerp(l, [0, 1.4], [-150, 540]);
  const lit = l > 1.6;
  return (
    <SceneIn local={l} kind="flash">
      <Camera t={t} zoom={lit ? lerp(l, [1.6, d], [1.1, 1.35]) : 1.0} fy={lit ? 1250 : 1100}>
        <Room dark={lit ? 0.75 : 0} />
        <Crowd t={t} look={(i) => (lit ? [CROWD[i].x > 540 ? 1 : 1, -0.2] : [0, 0])} emotion={lit ? 'shock' : 'neutral'} />
        {lit && <Cone x={540} />}
        <Benny t={t} x={bx} y={1720} scale={0.95} stain walk={lit ? 0 : l * 1.6} emotion={lit ? 'scared' : 'happy'} look={lit ? [Math.sin(t * 5), 0] : [1, 0]} />
      </Camera>
    </SceneIn>
  );
};

const Nope: React.FC<P> = ({t}) => (
  <Camera t={t} zoom={1.0} fy={1100}>
    <Room />
    <Crowd t={t} look={() => [0, 1]} phones />
    <Benny t={t} x={540} y={1720} scale={0.95} stain emotion="neutral" look={[-1, 0]} armL={20} armR={20} />
  </Camera>
);

const Name: React.FC<P> = ({t, l}) => {
  const sign = sp(l, 1.0, 8);
  return (
    <SceneIn local={l} kind="whip">
      <Camera t={t} zoom={lerp(l, [0, 6], [1.0, 1.1])} fy={1150}>
        <rect x={-300} y={-300} width={1680} height={2600} fill="#141428" />
        <Cone x={420} o={0.6} />
        <Benny t={t} x={420} y={1720} scale={0.95} stain emotion="happy" armL={150} armR={150} elbowL={-20} elbowR={-20} look={[0, -0.3]} />
        <g transform="translate(900,700) rotate(-25)">
          <rect x={-70} y={-60} width={170} height={120} rx={20} fill="#3A3A50" stroke="#111" strokeWidth={6} />
          <ellipse cx={-70} cy={0} rx={24} ry={60} fill="#FFF8D6" />
        </g>
        <Pip t={t} x={930} y={1000} scale={0.7} talk={pt(t)} emotion="happy" look={[-1, 0.5]} />
        <g transform={`translate(540,420) scale(${sign})`}>
          <rect x={-380} y={-90} width={760} height={180} rx={30} fill="#FFD23F" stroke="#111" strokeWidth={10} />
          <text y={30} textAnchor="middle" fontFamily='"Arial Black", Arial' fontSize={68} fill="#111">SPOTLIGHT EFFECT</text>
        </g>
      </Camera>
    </SceneIn>
  );
};

const Shirt: React.FC<P> = ({t, l}) => {
  const second = t >= ln(3, 1).start;
  const k = second ? t - ln(3, 1).start : 0;
  const exp = lerp(k, [0, 1.2], [0, 1]);
  const act = lerp(k, [1.8, 2.6], [0, 1]);
  return (
    <Camera t={t} zoom={second ? 1.0 : lerp(l, [0, 3], [1.1, 1.0])} fy={1100}>
      <Room />
      <Crowd t={t} look={(i) => (second ? (i === 1 ? [1, 0] : [0, 1]) : [0, 0])} phones={second} />
      <Benny t={t} x={second ? 540 : lerp(l, [0, 2.5], [-150, 540])} y={1720} scale={0.95} hood="#FF8FC7" walk={second ? 0 : l * 1.6}
        emotion={second ? 'scared' : 'sad'} look={[0, 0]} />
      <g transform={`translate(${second ? 540 : lerp(l, [0, 2.5], [-150, 540])},${1720 - 0.95 * 230}) scale(0.95)`}>
        <circle r={38} fill="#FFF" stroke="#111" strokeWidth={5} />
        <circle cx={-12} cy={-8} r={6} fill="#111" /><circle cx={12} cy={-8} r={6} fill="#111" />
        <path d="M-18,10 Q0,28 18,10" stroke="#111" strokeWidth={5} fill="none" />
        <path d="M-38,-30 L-60,-56 M38,-30 L60,-56" stroke="#111" strokeWidth={6} />
      </g>
      {second && (
        <g transform="translate(540,1000)">
          <rect x={-330} y={-300} width={660} height={420} rx={30} fill="rgba(255,255,255,0.92)" stroke="#111" strokeWidth={8} />
          <rect x={-200} y={60 - 300 * exp} width={140} height={300 * exp} rx={14} fill="#FF5D5D" />
          <rect x={60} y={60 - 140 * act} width={140} height={140 * act} rx={14} fill="#6EE7B7" />
          <text x={-130} y={105} textAnchor="middle" fontFamily='"Arial Black", Arial' fontSize={34} fill="#111">EXPECTED</text>
          <text x={130} y={105} textAnchor="middle" fontFamily='"Arial Black", Arial' fontSize={34} fill="#111">ACTUAL</text>
        </g>
      )}
    </Camera>
  );
};

const Why: React.FC<P> = ({t, l}) => {
  const second = t >= ln(4, 1).start;
  const k = second ? t - ln(4, 1).start : 0;
  return (
    <SceneIn local={l} kind="whip">
      <Camera t={t} zoom={second ? lerp(k, [0, 1.2], [1.3, 1.0]) : 1.3} fy={second ? 1150 : 1300}>
        <Room dark={0.8} />
        {CROWD.map((c, i) => second && sp(k, i * 0.25, 9) > 0.05 && <Cone key={i} x={c.x} o={0.45 * sp(k, i * 0.25, 9)} />)}
        <Cone x={540} o={0.55} />
        <Crowd t={t} look={() => [0, -0.5]} emotion="happy" />
        <Benny t={t} x={540} y={1720} scale={0.95} stain emotion="happy" armL={150} armR={150} elbowL={-30} elbowR={-30} />
        <Sparkles t={t} cx={540} cy={1200} r={260} n={10} />
        {second && CROWD.map((c, i) => <Sparkles key={i} t={t + i} cx={c.x} cy={c.y - 300} r={150} n={6} />)}
      </Camera>
    </SceneIn>
  );
};

const End: React.FC<P> = ({t, l}) => {
  const see = t >= ln(5, 1).start;
  const pip = sp(t - ln(5, 2).start, 0, 8);
  return (
    <SceneIn local={l} kind="flash">
      <Camera t={t} zoom={see ? 1.35 : 1.0} fy={see ? 1350 : 1100}>
        <Room />
        <Crowd t={t} look={() => [0, 1]} phones />
        <Benny t={t} x={540} y={1720} scale={0.95} stain emotion={see ? 'shock' : 'happy'} talk={bt(t)} look={see ? [0, 1] : [0, 0]} armL={see ? 40 : 12} armR={see ? 40 : 12} elbowL={see ? -60 : 10} elbowR={see ? -60 : 10} />
        {pip > 0.02 && <Pip t={t} x={760} y={1720} scale={0.6 * pip} talk={pt(t)} emotion="smug" look={[-1, 0]} />}
        {see && <Glow id="stain" cx={540} cy={1720 - 0.95 * 230} r={160} color="#FF5D5D" o={0.35} />}
      </Camera>
    </SceneIn>
  );
};

const SCENES: Record<string, React.FC<P>> = {enter: Enter, nope: Nope, name: Name, shirt: Shirt, why: Why, end: End};

export const Spotlight: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const s = tl.scenes[sceneAt(tl, t)];
  const C = SCENES[s.id];
  return (
    <AbsoluteFill style={{backgroundColor: '#000'}}>
      <Audio src={staticFile('GS-0006/mix.wav')} />
      <C t={t} l={t - s.start} d={s.end - s.start} />
      <Vignette strength={0.45} />
      <Captions tl={tl} t={t} colors={{N: '#FFD23F', BENNY: '#7CF0FF', PIP: '#6EE7B7'}} y={s.id === 'name' ? 640 : s.id === 'shirt' ? 300 : 560} />
    </AbsoluteFill>
  );
};

export const spotlightFrames = Math.ceil(tl.duration * 30);
