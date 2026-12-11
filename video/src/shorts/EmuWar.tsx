// GS-0003 "The war Australia lost... to birds": true story (Emu War, 1932). Facts in shorts/GS-0003-emu-war/research.json.
// Family-friendly re-enactment: soldiers are generic cartoon figures, no animal is shown being hurt.
import React from 'react';
import {AbsoluteFill, Audio, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import tlJson from '../../public/GS-0003/timeline.json';
import {Benny} from '../kit/Benny';
import {Emu} from '../kit/Emu';
import {Camera, Captions, clamp, Dust, Glow, lerp, rnd, sceneAt, SceneIn, Timeline, Vignette} from '../kit/fx';

const tl = tlJson as Timeline;
type P = {t: number; l: number; d: number};
const sp = (l: number, delay = 0, damping = 10) => spring({frame: (l - delay) * 30, fps: 30, config: {damping}});
const line = (scene: number, i: number) => tl.scenes[scene].lines[i];

const Outback: React.FC<{t: number; pan?: number; sky?: [string, string]; wheat?: boolean}> = ({t, pan = 0, sky = ['#7EC8E3', '#FFE3A3'], wheat = true}) => (
  <g>
    <defs>
      <linearGradient id="osky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={sky[0]} /><stop offset="1" stopColor={sky[1]} /></linearGradient>
    </defs>
    <rect x={-600} y={-400} width={2400} height={2800} fill="url(#osky)" />
    <Glow id="osun" cx={820} cy={420} r={320} color="#FFF4C0" o={0.8} />
    <circle cx={820} cy={420} r={90} fill="#FFF8DA" />
    <path d={`M${-600 - pan * 0.3},1080 Q${-100 - pan * 0.3},960 ${400 - pan * 0.3},1060 T${1500 - pan * 0.3},1040 L1800,1200 L-600,1200 Z`} fill="#C97B4A" />
    <rect x={-600} y={1100} width={2400} height={1400} fill={wheat ? '#E6B85C' : '#D9A066'} />
    {wheat && Array.from({length: 60}).map((_, i) => {
      const x = ((rnd(i) * 2000 - pan) % 2000 + 2000) % 2000 - 400;
      const y = 1120 + rnd(i + 3) * 760;
      const sw = Math.sin(t * 2 + i) * 6;
      return <path key={i} d={`M${x},${y} q${sw},-40 ${sw * 1.5},-80`} stroke="#B8862E" strokeWidth={8} fill="none" strokeLinecap="round" />;
    })}
  </g>
);

const Fence: React.FC<{broken?: number}> = ({broken = 0}) => (
  <g>
    {Array.from({length: 8}).map((_, i) => {
      const x = -60 + i * 170;
      const tilt = i === 3 || i === 4 ? broken * (i === 3 ? -40 : 35) : 0;
      return <rect key={i} x={x} y={1020} width={22} height={140} fill="#7A5230" transform={`rotate(${tilt} ${x + 11} 1160)`} />;
    })}
    <path d={`M-60,1050 L${520 - broken * 60},${1050 + broken * 40} M${640 + broken * 60},${1050 + broken * 50} L1200,1050`} stroke="#9C7A50" strokeWidth={6} />
    <path d={`M-60,1100 L${520 - broken * 60},${1100 + broken * 30} M${640 + broken * 60},${1100 + broken * 40} L1200,1100`} stroke="#9C7A50" strokeWidth={6} />
  </g>
);

const Truck: React.FC<{x: number; y: number; s?: number}> = ({x, y, s = 1}) => (
  <g transform={`translate(${x},${y}) scale(${s})`}>
    <rect x={-260} y={-190} width={330} height={150} rx={10} fill="#6E7A3E" stroke="#222" strokeWidth={7} />
    <path d="M70,-160 L170,-160 L220,-90 L220,-40 L70,-40 Z" fill="#7F8C48" stroke="#222" strokeWidth={7} />
    <path d="M90,-145 L160,-145 L195,-95 L90,-95 Z" fill="#BFE3F2" />
    <circle cx={-170} cy={-30} r={44} fill="#222" /><circle cx={130} cy={-30} r={44} fill="#222" />
    <circle cx={-170} cy={-30} r={16} fill="#888" /><circle cx={130} cy={-30} r={16} fill="#888" />
  </g>
);

const Hook: React.FC<P> = ({t, l, d}) => {
  const birds = t >= line(0, 1).start;
  const emu = sp(t - line(0, 1).start, 0, 7);
  const truckX = lerp(l, [0, 3.2], [-500, 420]);
  return (
    <AbsoluteFill>
      <Camera t={t} zoom={birds ? 1.15 : lerp(l, [0, 3], [1.0, 1.08])} fy={1100} shake={birds && t - line(0, 1).start < 0.3 ? 1.5 : 0}>
        <Outback t={t} pan={l * 40} />
        <Truck x={truckX - 60} y={1350} s={1.0} />
        <Benny t={t} x={truckX + 230} y={1620} scale={0.8} army emotion={birds ? 'shock' : 'smug'} armR={birds ? 40 : 150} elbowR={birds ? 0 : -100} look={birds ? [1, 0] : [0, 0]} />
        {birds && <Emu t={t} x={950} y={1660} scale={0.85 * emu} flip look={-1} />}
      </Camera>
      <AbsoluteFill style={{background: 'rgba(120,80,30,0.18)', mixBlendMode: 'multiply'}} />
      <div style={{position: 'absolute', top: 260, width: '100%', textAlign: 'center', fontFamily: 'Georgia, serif', fontSize: 120, fontWeight: 900,
        color: '#FFF4D6', textShadow: '0 8px 0 rgba(0,0,0,0.4)', opacity: interpolate(l, [0.1, 0.5, d - 0.6, d], [0, 1, 1, 0], clamp), letterSpacing: 10}}>1932</div>
    </AbsoluteFill>
  );
};

const Farms: React.FC<P> = ({t, l, d}) => {
  const broken = lerp(l, [2.4, 3.6], [0, 1]);
  return (
    <SceneIn local={l} kind="whip">
      <Camera t={t} zoom={lerp(l, [0, d], [1.25, 1.0])} fy={1250}>
        <Outback t={t} pan={l * 30} />
        <Fence broken={broken} />
        {Array.from({length: 22}).map((_, i) => {
          const row = Math.floor(i / 6);
          const s = 0.35 + row * 0.12;
          const x = ((rnd(i) * 1400 + l * (40 + rnd(i + 1) * 120) * (i % 2 ? 1 : -1)) % 1400 + 1400) % 1400 - 160;
          const y = 1180 + row * 180;
          const pecking = (t * 0.8 + rnd(i)) % 2 < 0.6;
          return <Emu key={i} t={t + i} x={x} y={y} scale={s} flip={i % 2 === 1} run={pecking ? 0 : l * 1.5 + rnd(i)} peck={pecking ? Math.abs(Math.sin(t * 6 + i)) : 0} />;
        })}
      </Camera>
    </SceneIn>
  );
};

const Gun: React.FC<{x: number; y: number; s?: number}> = ({x, y, s = 1}) => (
  <g transform={`translate(${x},${y}) scale(${s})`}>
    <path d="M-60,0 L0,-80 L60,0 M0,-80 L0,0" stroke="#333" strokeWidth={10} />
    <rect x={-90} y={-115} width={220} height={36} rx={10} fill="#3A3A3A" />
    <rect x={120} y={-104} width={110} height={14} fill="#2A2A2A" />
    <ellipse cx={10} cy={-135} rx={60} ry={18} fill="#4A4A4A" stroke="#222" strokeWidth={4} />
  </g>
);

const Army: React.FC<P> = ({t, l, d}) => {
  const crates = Math.floor(lerp(l, [3.0, 4.6], [0, 6]));
  const gunsIn = sp(l, 2.0, 9);
  return (
    <SceneIn local={l} kind="flash">
      <Camera t={t} zoom={lerp(l, [0, d], [1.0, 1.1])} fy={1200}>
        <Outback t={t} pan={200} wheat={false} />
        <Truck x={lerp(l, [0, 1.2], [1500, 760])} y={1250} s={0.9} />
        <Benny t={t} x={260} y={1640} scale={0.8} army emotion="smug" armR={150} elbowR={-110} />
        <Benny t={t + 1} x={480} y={1660} scale={0.8} army emotion="neutral" armR={150} elbowR={-110} />
        <g opacity={gunsIn}>
          <Gun x={320} y={1820} s={0.9 * gunsIn} />
          <Gun x={700} y={1840} s={0.9 * gunsIn} />
        </g>
        {Array.from({length: crates}).map((_, i) => (
          <g key={i} transform={`translate(${760 + (i % 3) * 110},${1560 - Math.floor(i / 3) * 90})`}>
            <rect x={-50} y={-80} width={100} height={80} fill="#8B6A3E" stroke="#3A2A14" strokeWidth={6} />
            <path d="M-50,-80 L50,0 M50,-80 L-50,0" stroke="#3A2A14" strokeWidth={4} opacity={0.5} />
          </g>
        ))}
      </Camera>
    </SceneIn>
  );
};

const Battle: React.FC<P> = ({t, l, d}) => {
  const split = t >= line(3, 1).start;
  const k = split ? t - line(3, 1).start : 0;
  return (
    <Camera t={t} zoom={split ? lerp(k, [0, 1], [1.2, 0.95]) : lerp(l, [0, 2.5], [1.0, 1.2])} fy={1350} shake={split && k < 0.4 ? 1 : 0}>
      <Outback t={t} pan={300} />
      <Benny t={t} x={180} y={1780} scale={0.75} army emotion={split ? 'shock' : 'angry'} look={split ? [Math.sin(t * 6), 0] : [1, 0]} armL={split ? 120 : 20} armR={split ? 120 : 20} />
      {Array.from({length: 18}).map((_, i) => {
        const ang = rnd(i) * Math.PI - Math.PI * 0.1;
        const g = Math.floor(rnd(i + 4) * 5);
        const a2 = (g / 5) * Math.PI * 1.2 - 0.1;
        const dist = split ? k * (500 + rnd(i) * 400) : 0;
        const bx = 640 + Math.cos(ang) * 120 + Math.cos(a2) * dist;
        const by = 1400 + Math.sin(ang) * 60 - Math.sin(a2) * dist * 0.25;
        return <Emu key={i} t={t + i} x={bx} y={by} scale={0.45} run={split ? k * 3 + rnd(i) : 0} flip={Math.cos(a2) < 0} look={split ? 0 : -1} />;
      })}
      {split && <Dust t={t} n={30} color="rgba(200,150,90,0.6)" area={[300, 1250, 780, 400]} speed={60} />}
    </Camera>
  );
};

const Counter: React.FC<{x: number; y: number; label: string; value: number; color: string}> = ({x, y, label, value, color}) => (
  <g transform={`translate(${x},${y})`}>
    <rect x={-420} y={-150} width={840} height={300} rx={30} fill="#1E2A1E" stroke={color} strokeWidth={10} />
    <text y={-40} textAnchor="middle" fontFamily='"Arial Black", Arial' fontSize={60} fill="#CFE8C8">{label}</text>
    <text y={100} textAnchor="middle" fontFamily='"Arial Black", Arial' fontSize={150} fill={color}>{Math.round(value).toLocaleString('en-US')}</text>
  </g>
);

const Numbers: React.FC<P> = ({t, l}) => {
  const ln = line(4, 0);
  const b = lerp(t, [ln.start, ln.start + 2.4], [0, 9860]);
  const e = lerp(t, [ln.start + 2.6, ln.end], [0, 986]);
  const doubt = t >= line(4, 1).start;
  const q = sp(t - line(4, 1).start, 0, 6);
  return (
    <SceneIn local={l} kind="whip">
      <Camera t={t} zoom={doubt ? 1.04 : 1.0} shake={doubt && t - line(4, 1).start < 0.3 ? 1 : 0}>
        <rect x={-300} y={-300} width={1680} height={2520} fill="#2E3B2E" />
        <Counter x={540} y={1000} label="BULLETS FIRED" value={b} color="#FFD23F" />
        <Counter x={540} y={1360} label="EMUS (REPORTED)" value={e} color="#FF8A5B" />
        {doubt && (
          <g transform={`translate(860,820) rotate(14) scale(${q})`}>
            <circle r={110} fill="#FF5D5D" stroke="#FFF" strokeWidth={10} />
            <text y={60} textAnchor="middle" fontFamily='"Arial Black", Arial' fontSize={170} fill="#FFF">?</text>
          </g>
        )}
        <Emu t={t} x={220} y={1820} scale={0.6} look={1} peck={doubt ? 0 : Math.max(0, Math.sin(t * 3)) * 0.3} />
      </Camera>
    </SceneIn>
  );
};

const Quote: React.FC<P> = ({t, l, d}) => {
  const tank = sp(l, 1.6, 9);
  return (
    <SceneIn local={l} kind="flash">
      <Camera t={t} zoom={lerp(l, [0, d], [1.2, 1.0])} fy={1250}>
        <Outback t={t} pan={500} sky={['#5D7FA3', '#E8B98A']} />
        <g transform={`translate(0,0)`}>
          <Emu t={t} x={lerp(l, [0, d], [300, 620])} y={1640} scale={1.15} run={l * 1.2} tank={tank > 0.5} />
        </g>
        <Dust t={t} n={20} color="rgba(200,150,90,0.6)" area={[0, 1500, 600, 250]} speed={20} />
      </Camera>
    </SceneIn>
  );
};

const End: React.FC<P> = ({t, l, d}) => {
  const second = t >= line(6, 1).start;
  const truckX = lerp(l, [0, 3.2], [560, -700]);
  return (
    <Camera t={t} zoom={second ? lerp(t - line(6, 1).start, [0, 1.2], [1.0, 1.5]) : 1.0} fx={second ? 760 : 540} fy={second ? 1180 : 1200}>
      <Outback t={t} pan={600} sky={['#3B2D5E', '#F28C6B']} />
      <Truck x={truckX} y={1320} s={0.8} />
      <Emu t={t} x={760} y={1560} scale={1.0} flip look={second ? -1 : 0} peck={second ? 0 : Math.max(0, Math.sin(t * 2)) * 0.4} />
      {second && <Emu t={t + 3} x={980} y={1600} scale={0.8} flip look={-1} />}
      {second && <Emu t={t + 7} x={520} y={1620} scale={0.7} look={1} />}
    </Camera>
  );
};

const SCENES: Record<string, React.FC<P>> = {hook: Hook, farms: Farms, army: Army, battle: Battle, numbers: Numbers, quote: Quote, end: End};

export const EmuWar: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const s = tl.scenes[sceneAt(tl, t)];
  const C = SCENES[s.id];
  return (
    <AbsoluteFill style={{backgroundColor: '#000'}}>
      <Audio src={staticFile('GS-0003/mix.wav')} />
      <C t={t} l={t - s.start} d={s.end - s.start} />
      <Vignette strength={0.5} />
      <Captions tl={tl} t={t} colors={{N: '#FFD23F'}} y={s.id === 'numbers' ? 440 : 560} />
    </AbsoluteFill>
  );
};

export const emuFrames = Math.ceil(tl.duration * 30);
