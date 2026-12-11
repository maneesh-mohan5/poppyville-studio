// GS-0002 "Why $9.99 tricks your brain": money-psychology short. Facts in shorts/GS-0002-nine-ninety-nine/research.json.
import React from 'react';
import {AbsoluteFill, Audio, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import tlJson from '../../public/GS-0002/timeline.json';
import {Benny} from '../kit/Benny';
import {Pip} from '../kit/Pip';
import {Camera, Captions, clamp, Glow, lerp, mouthFor, rnd, sceneAt, SceneIn, Sparkles, Timeline, Vignette} from '../kit/fx';

const tl = tlJson as Timeline;
type P = {t: number; l: number; d: number};
const bt = (t: number) => mouthFor(tl, t, 'BENNY');
const pt = (t: number) => mouthFor(tl, t, 'PIP');
const sp = (l: number, delay = 0, damping = 10) => spring({frame: (l - delay) * 30, fps: 30, config: {damping}});

const Shop: React.FC<{t: number}> = ({t}) => (
  <g>
    <defs>
      <linearGradient id="shop" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#5EC8F2" /><stop offset="1" stopColor="#2F7FD8" /></linearGradient>
    </defs>
    <rect x={-300} y={-300} width={1680} height={2520} fill="url(#shop)" />
    {[300, 640, 980].map((y, k) => (
      <g key={y}>
        <rect x={-300} y={y} width={1680} height={26} fill="#1E4E8C" />
        {Array.from({length: 9}).map((_, i) => (
          <rect key={i} x={-260 + i * 180 + (k % 2) * 60} y={y - 120 - rnd(i + k * 9) * 60} width={110} height={120 + rnd(i + k * 9) * 60} rx={12}
            fill={['#FF6B6B', '#FFD23F', '#7CF0A8', '#C792EA', '#FF9F43'][(i + k) % 5]} opacity={0.85} />
        ))}
      </g>
    ))}
    <rect x={-300} y={1480} width={1680} height={800} fill="#E8EEF5" />
    <Glow id="shopg" cx={540} cy={900} r={800} color="#FFFFFF" o={0.25} />
  </g>
);

const Tag: React.FC<{x: number; y: number; s: number; rot: number; price: string; color: string; fade?: number}> = ({x, y, s, rot, price, color, fade = 1}) => (
  <g transform={`translate(${x},${y}) rotate(${rot}) scale(${s})`}>
    <path d="M-190,-110 L150,-110 L230,0 L150,110 L-190,110 Z" fill={color} stroke="#1B1B2F" strokeWidth={10} />
    <circle cx={160} cy={0} r={18} fill="#1B1B2F" />
    <text x={-20} y={38} textAnchor="middle" fontFamily='"Arial Black", Arial' fontSize={110} fontWeight={900} fill="#1B1B2F">
      <tspan>{price[0]}</tspan><tspan opacity={fade}>{price.slice(1)}</tspan>
    </text>
  </g>
);

const Tags: React.FC<P> = ({t, l}) => {
  const a = sp(l, 0.35, 8), b = sp(l, 0.75, 8);
  return (
    <SceneIn local={l} kind="flash">
      <Camera t={t} zoom={lerp(l, [0, 3.5], [1.0, 1.1])}>
        <Shop t={t} />
        <Tag x={300} y={1050} s={a} rot={-8 + Math.sin(t * 3) * 4} price="$9.99" color="#FFD23F" />
        <Tag x={790} y={1170} s={b} rot={7 + Math.cos(t * 3) * 4} price="$10" color="#7CF0A8" />
        <Benny t={t} x={540} y={1760} scale={0.75} emotion="neutral" talk={bt(t)} look={[Math.sin(t * 2), -0.6]} />
      </Camera>
    </SceneIn>
  );
};

const Smug: React.FC<P> = ({t, l}) => {
  const oneCent = tl.scenes[1].lines[1];
  const drop = interpolate(t, [oneCent.start - 0.1, oneCent.start + 0.25], [-400, 980], clamp);
  const sad = t > oneCent.start + 0.4;
  return (
    <Camera t={t} zoom={sad ? 1.15 : 1.0} fy={1200} shake={t > oneCent.start + 0.2 && t < oneCent.start + 0.4 ? 1.5 : 0}>
      <Shop t={t} />
      <Tag x={380} y={920} s={0.85} rot={-8} price="$9.99" color="#FFD23F" />
      <Benny t={t} x={620} y={1700} scale={1.0} emotion={sad ? 'sad' : 'smug'} talk={bt(t)} armL={sad ? 10 : 120} elbowL={sad ? 10 : 20} look={sad ? [0, 1] : [-1, -0.5]} />
      <g transform={`translate(840,${drop}) rotate(${l * 300})`}>
        <circle r={90} fill="#D98E3A" stroke="#7A4A12" strokeWidth={10} />
        <text y={35} textAnchor="middle" fontFamily='"Arial Black", Arial' fontSize={100} fill="#7A4A12">1¢</text>
      </g>
    </Camera>
  );
};

const Head: React.FC<{t: number}> = ({t}) => (
  <g>
    <defs>
      <radialGradient id="brainbg"><stop offset="0" stopColor="#FFB3D1" /><stop offset="1" stopColor="#B0306A" /></radialGradient>
    </defs>
    <rect x={-300} y={-300} width={1680} height={2520} fill="url(#brainbg)" />
    {Array.from({length: 14}).map((_, i) => (
      <path key={i} d={`M${rnd(i) * 1080},${rnd(i + 5) * 1920} q60,-80 120,0 t120,0 t120,0`} stroke="#FF8CC0" strokeWidth={22} fill="none" opacity={0.5}
        transform={`rotate(${rnd(i + 9) * 60 - 30} ${rnd(i) * 1080} ${rnd(i + 5) * 1920})`} />
    ))}
  </g>
);

const Screen: React.FC<{t: number; scan: number; dim: number}> = ({scan, dim}) => (
  <g transform="translate(540,760)">
    <rect x={-420} y={-200} width={840} height={400} rx={40} fill="#1B1B2F" stroke="#FFF" strokeWidth={12} />
    <text x={0} y={70} textAnchor="middle" fontFamily='"Arial Black", Arial' fontSize={210} fill="#7CF0FF">
      <tspan>$</tspan><tspan fill="#FFD23F" fontSize={260}>9</tspan><tspan opacity={1 - dim * 0.8}>.99</tspan>
    </text>
    <rect x={-400 + scan * 760} y={-180} width={40} height={360} fill="#FFF" opacity={0.35} />
  </g>
);

const Brain: React.FC<P> = ({t, l, d}) => {
  const scan = lerp(l, [0.6, 2.2], [0, 0.45]);
  const dim = lerp(l, [2.2, 2.8], [0, 1]);
  const pipLine = tl.scenes[2].lines[1];
  const shout = t >= pipLine.start;
  return (
    <SceneIn local={l} kind="whip">
      <Camera t={t} zoom={shout ? 1.12 : lerp(l, [0, d], [1.0, 1.06])} shake={shout ? 0.8 : 0}>
        <Head t={t} />
        <Screen t={t} scan={scan} dim={dim} />
        <Pip t={t} x={540} y={1650} scale={shout ? 1.9 : 1.6} talk={pt(t)} emotion={shout ? 'shock' : 'happy'} armUp={shout ? 1 : 0.2} look={[0, -1]} />
        {shout && <Sparkles t={t} cx={540} cy={1400} r={420} n={14} color="#FFF" />}
      </Camera>
    </SceneIn>
  );
};

const Name: React.FC<P> = ({t, l}) => {
  const stamp = sp(l, 1.05, 7);
  return (
    <Camera t={t} zoom={1.0} shake={l > 1.05 && l < 1.3 ? 1.6 : 0}>
      <rect x={-300} y={-300} width={1680} height={2520} fill="#1B1B2F" />
      <g transform="translate(540,1000)" opacity={0.25}>
        {Array.from({length: 10}).map((_, i) => <circle key={i} r={120 + i * 90} fill="none" stroke="#7CF0FF" strokeWidth={4} />)}
      </g>
      <g transform={`translate(540,1100) rotate(-6) scale(${0.4 + stamp * 0.6})`} opacity={stamp}>
        <rect x={-430} y={-160} width={860} height={320} rx={30} fill="none" stroke="#FF5D5D" strokeWidth={18} />
        <text y={-20} textAnchor="middle" fontFamily='"Arial Black", Arial' fontSize={110} fill="#FF5D5D">LEFT-DIGIT</text>
        <text y={105} textAnchor="middle" fontFamily='"Arial Black", Arial' fontSize={110} fill="#FF5D5D">EFFECT</text>
      </g>
      <Pip t={t} x={880} y={1700} scale={0.9} talk={0} emotion="happy" look={[-1, -1]} />
    </Camera>
  );
};

const Study: React.FC<P> = ({t, l, d}) => {
  const n = 30;
  const shown = Math.floor(lerp(l, [0.2, 2.4], [0, n]));
  const pct = Math.round(lerp(l, [0.4, 2.6], [0, 60]));
  return (
    <SceneIn local={l} kind="whip">
      <Camera t={t} zoom={lerp(l, [0, d], [1.15, 1.0])}>
        <rect x={-300} y={-300} width={1680} height={2520} fill="#FFF4D6" />
        {Array.from({length: n}).map((_, i) => {
          const nine = rnd(i + 2) < 0.6;
          const x = 120 + (i % 5) * 210, y = 340 + Math.floor(i / 5) * 190;
          const on = i < shown;
          return (
            <g key={i} transform={`translate(${x},${y}) scale(${on ? 1 : 0}) rotate(${rnd(i) * 16 - 8})`}>
              <rect x={-85} y={-55} width={170} height={110} rx={16} fill={nine ? '#FFD23F' : '#E0E0E0'} stroke="#1B1B2F" strokeWidth={6} />
              <text y={22} textAnchor="middle" fontFamily='"Arial Black", Arial' fontSize={56} fill="#1B1B2F">{nine ? `$${1 + Math.floor(rnd(i) * 9)}.99` : `$${1 + Math.floor(rnd(i) * 9)}.50`}</text>
            </g>
          );
        })}
        <g transform="translate(540,1760)">
          <text textAnchor="middle" fontFamily='"Arial Black", Arial' fontSize={230} fill="#1B1B2F" stroke="#FFF" strokeWidth={8} paintOrder="stroke">~{pct}%</text>
        </g>
      </Camera>
    </SceneIn>
  );
};

const Gas: React.FC<P> = ({t, l}) => {
  const line2 = tl.scenes[5].lines[1];
  const z = t > line2.start ? 1.0 : lerp(l, [0, 2.5], [1.0, 1.5]);
  return (
    <Camera t={t} zoom={z} fx={540} fy={700}>
      <defs><linearGradient id="dusk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#2B2D6E" /><stop offset="1" stopColor="#F28C6B" /></linearGradient></defs>
      <rect x={-300} y={-300} width={1680} height={2520} fill="url(#dusk)" />
      <rect x={-300} y={1500} width={1680} height={800} fill="#3A3A48" />
      <rect x={500} y={560} width={80} height={960} fill="#C9CED6" />
      <g transform="translate(540,640)">
        <rect x={-360} y={-200} width={720} height={330} rx={24} fill="#1B1B2F" stroke="#FFD23F" strokeWidth={12} />
        <text x={-60} y={70} textAnchor="middle" fontFamily='"Arial Black", Arial' fontSize={200} fill="#FF5D5D">3.59</text>
        <text x={240} y={-10} textAnchor="middle" fontFamily='"Arial Black", Arial' fontSize={110} fill="#FFD23F">9</text>
        <path d="M200,20 L280,20" stroke="#FFD23F" strokeWidth={8} />
        <text x={240} y={90} textAnchor="middle" fontFamily='"Arial Black", Arial' fontSize={70} fill="#FFD23F">10</text>
      </g>
      <Glow id="gasg" cx={780} cy={630} r={260} color="#FFD23F" o={0.4 + 0.3 * Math.sin(t * 8)} />
      <Benny t={t} x={300} y={1760} scale={0.95} emotion={t > line2.start ? 'angry' : 'neutral'} talk={bt(t)} armR={t > line2.start ? 140 : 15} elbowR={20} look={[1, -1]} />
    </Camera>
  );
};

const End: React.FC<P> = ({t, l}) => {
  const ln = tl.scenes[6].lines;
  const rounded = t > ln[1].start;
  const flip = sp(t - ln[0].start, 1.2, 9);
  return (
    <SceneIn local={l} kind="flash">
      <Camera t={t} zoom={lerp(l, [0, 6], [1.05, 1.0])}>
        <Shop t={t} />
        <g transform={`translate(540,880) scale(${1 + 0.15 * flip})`}>
          <Tag x={0} y={0} s={1.05} rot={-4} price={rounded ? '$10' : '$9.99'} color={rounded ? '#7CF0A8' : '#FFD23F'} />
        </g>
        {rounded && <Sparkles t={t} cx={540} cy={880} r={330} n={12} />}
        <Benny t={t} x={380} y={1760} scale={0.95} emotion={rounded ? 'smug' : 'neutral'} talk={bt(t)} armR={rounded ? 160 : 15} elbowR={rounded ? -30 : 10} look={[0.6, -1]} />
        <Pip t={t} x={820} y={1760} scale={0.9} talk={pt(t)} emotion="happy" look={[-1, -0.3]} armUp={t > ln[2].start ? 0.6 : 0} />
      </Camera>
    </SceneIn>
  );
};

const SCENES: Record<string, React.FC<P>> = {tags: Tags, smug: Smug, brain: Brain, name: Name, study: Study, gas: Gas, end: End};

export const NineNinetyNine: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const s = tl.scenes[sceneAt(tl, t)];
  const C = SCENES[s.id];
  return (
    <AbsoluteFill style={{backgroundColor: '#000'}}>
      <Audio src={staticFile('GS-0002/mix.wav')} />
      <C t={t} l={t - s.start} d={s.end - s.start} />
      <Vignette strength={0.4} />
      <Captions tl={tl} t={t} colors={{N: '#FFD23F', BENNY: '#7CF0FF', PIP: '#6EE7B7'}} y={s.id === 'study' ? 1340 : s.id === 'brain' || s.id === 'gas' || s.id === 'end' ? 1180 : 560} />
    </AbsoluteFill>
  );
};

export const nineFrames = Math.ceil(tl.duration * 30);
