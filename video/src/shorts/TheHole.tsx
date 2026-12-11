// GS-0001 "The Hole": original dream-twist comedy short. Timings, voices and lip-sync come from
// public/GS-0001/timeline.json (built by `python -m poppyville.general.shorts`).
import React from 'react';
import {AbsoluteFill, Audio, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import tlJson from '../../public/GS-0001/timeline.json';
import {Benny} from '../kit/Benny';
import {Camera, Captions, clamp, Dust, Glow, lerp, mouthFor, rnd, sceneAt, SceneIn, Sparkles, Timeline, Vignette} from '../kit/fx';

const tl = tlJson as Timeline;
type P = {t: number; l: number; d: number};
const talk = (t: number) => mouthFor(tl, t, 'BENNY');

// ---------- reusable backgrounds
const Sky: React.FC<{t: number; top: string; mid: string; bot: string}> = ({t, top, mid, bot}) => (
  <g>
    <defs>
      <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stopColor={top} /><stop offset="0.55" stopColor={mid} /><stop offset="1" stopColor={bot} />
      </linearGradient>
    </defs>
    <rect x={-600} y={-600} width={2280} height={3200} fill="url(#sky)" />
    {[0, 1, 2, 3].map((i) => (
      <g key={i} transform={`translate(${((i * 420 + t * 18) % 1700) - 300},${260 + i * 130})`} opacity={0.75}>
        <ellipse cx={0} cy={0} rx={130} ry={42} fill="#FFE3D3" /><ellipse cx={70} cy={-24} rx={90} ry={44} fill="#FFE9DD" /><ellipse cx={-60} cy={-12} rx={70} ry={34} fill="#FFEFE6" />
      </g>
    ))}
  </g>
);

const Hills: React.FC<{pan: number}> = ({pan}) => (
  <g>
    <path d={`M${-600 - pan * 0.2},1200 Q${-200 - pan * 0.2},980 ${200 - pan * 0.2},1150 T${1000 - pan * 0.2},1120 T${1800 - pan * 0.2},1150 L1800,2400 L-600,2400 Z`} fill="#8E6FB5" opacity={0.8} />
    <path d={`M${-600 - pan * 0.5},1330 Q${-100 - pan * 0.5},1150 ${400 - pan * 0.5},1300 T${1400 - pan * 0.5},1280 T${2400 - pan * 0.5},1300 L2400,2400 L-600,2400 Z`} fill="#4E8C5A" />
    {Array.from({length: 9}).map((_, i) => {
      const x = ((i * 330 - pan * 0.5) % 2600) - 400;
      return (
        <g key={i} transform={`translate(${x},${1290 + (i % 3) * 14})`}>
          <rect x={-10} y={-40} width={20} height={60} fill="#5B3A22" />
          <circle cx={0} cy={-80} r={58} fill="#2F6B3A" /><circle cx={-30} cy={-60} r={40} fill="#3A7F46" />
        </g>
      );
    })}
    <rect x={-600} y={1440} width={2400} height={1000} fill="#6FB04A" />
    <path d={`M-600,1440 L1800,1440`} stroke="#5A9A3A" strokeWidth={10} />
    <rect x={-600} y={1470} width={2400} height={60} fill="#C9A26B" />
  </g>
);

const Dirt: React.FC<{t: number; scroll?: number}> = ({t, scroll = 0}) => (
  <g>
    <defs>
      <linearGradient id="dirt" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#4A2E1C" /><stop offset="1" stopColor="#1E120B" /></linearGradient>
    </defs>
    <rect x={-800} y={-800} width={2680} height={3600} fill="url(#dirt)" />
    {Array.from({length: 46}).map((_, i) => {
      const y = ((rnd(i) * 2600 - scroll) % 2600 + 2600) % 2600 - 400;
      const x = rnd(i + 40) * 1400 - 160;
      return <ellipse key={i} cx={x} cy={y} rx={14 + rnd(i + 9) * 40} ry={8 + rnd(i + 4) * 18} fill={i % 3 ? '#5E3B24' : '#2E1D12'} opacity={0.8} />;
    })}
  </g>
);

const Beam: React.FC<{o?: number; color?: string}> = ({o = 0.5, color = '#FFF3C4'}) => (
  <g>
    <defs>
      <linearGradient id="beam" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={color} stopOpacity={o} /><stop offset="1" stopColor={color} stopOpacity={0} /></linearGradient>
    </defs>
    <path d="M430,-200 L650,-200 L900,1700 L180,1700 Z" fill="url(#beam)" />
  </g>
);

// ---------- scenes
const Walk: React.FC<P> = ({t, l, d}) => {
  const pan = l * 140;
  const z = lerp(l, [0, d], [1.0, 1.18]);
  return (
    <Camera t={t} zoom={z} fy={1100}>
      <Sky t={t} top="#5B4B9A" mid="#F28C6B" bot="#FFD08A" />
      <Glow id="sun" cx={760} cy={900} r={380} color="#FFE6A0" o={0.9} />
      <circle cx={760} cy={900} r={110} fill="#FFF1C1" />
      <Hills pan={pan} />
      <Benny t={t} x={520} y={1480} scale={0.95} walk={l * 1.6} emotion="happy" talk={talk(t)} look={[0.4, -0.2]} />
    </Camera>
  );
};

const Crack: React.FC<P> = ({t, l}) => {
  const grow = lerp(l, [0, 0.9], [0, 1]);
  const shake = l < 0.15 ? 1.6 : l > 0.65 && l < 0.85 ? 1.4 : 0.3;
  return (
    <Camera t={t} zoom={lerp(l, [0, 1.2], [1.25, 1.45])} fy={1350} shake={shake}>
      <Sky t={t} top="#5B4B9A" mid="#F28C6B" bot="#FFD08A" />
      <Hills pan={240} />
      <path d="M520,1500 L470,1560 L540,1610 L430,1700 L560,1760 L480,1880" stroke="#2A1A10" strokeWidth={18} fill="none"
        strokeDasharray={800} strokeDashoffset={800 * (1 - grow)} strokeLinecap="round" />
      <path d="M520,1500 L600,1540 L570,1600 L690,1650" stroke="#2A1A10" strokeWidth={12} fill="none" strokeDasharray={400} strokeDashoffset={400 * (1 - grow)} />
      <Benny t={t} x={520} y={1480} scale={0.95} emotion="shock" talk={talk(t)} look={[0, 1]} armL={35} armR={35} elbowL={-40} elbowR={-40} />
    </Camera>
  );
};

const Fall: React.FC<P> = ({t, l, d}) => {
  const spin = l * 220;
  return (
    <SceneIn local={l} kind="whip">
      <Camera t={t} zoom={1} shake={0.5}>
        <Dirt t={t} scroll={l * 2200} />
        {/* speed lines */}
        {Array.from({length: 16}).map((_, i) => {
          const x = rnd(i + 3) * 1080;
          const y = ((rnd(i) * 2400 - l * 4200) % 2400 + 2400) % 2400 - 200;
          return <rect key={i} x={x} y={y} width={6} height={180 + rnd(i) * 200} fill="rgba(255,230,190,0.35)" rx={3} />;
        })}
        <Glow id="hole" cx={540} cy={-60} r={lerp(l, [0, d], [700, 260])} color="#FFD9A0" o={0.9} />
        <Benny t={t} x={540 + Math.sin(l * 3) * 120} y={1200} scale={lerp(l, [0, d], [1.1, 0.75])} rot={spin} emotion="scared" talk={talk(t)}
          armL={160 + Math.sin(t * 20) * 25} armR={160 + Math.cos(t * 20) * 25} elbowL={30} elbowR={30} legSpread={30} />
      </Camera>
    </SceneIn>
  );
};

const Bottom: React.FC<P> = ({t, l}) => {
  const land = spring({frame: l * 30, fps: 30, config: {damping: 9}});
  return (
    <Camera t={t} zoom={lerp(l, [0, 4], [1.15, 1.0])} fy={1150} shake={l < 0.25 ? 2 : 0}>
      <Dirt t={t} />
      <Beam o={0.45} />
      <ellipse cx={540} cy={1560} rx={520} ry={90} fill="#2A1A10" />
      <Dust t={t} n={36} color="rgba(255,236,190,0.75)" area={[220, 0, 640, 1600]} speed={20} />
      <Benny t={t} x={540} y={1560} scale={1.0} squash={-0.18 * (1 - land)} emotion={l < 1.6 ? 'angry' : 'sad'} talk={talk(t)} look={[0, -1]} dirty={0.8}
        armL={l < 2.2 ? 70 : 20} armR={l < 2.2 ? 70 : 20} elbowL={l < 2.2 ? -60 : 10} elbowR={l < 2.2 ? -60 : 10} lit="#FFF3C4" />
    </Camera>
  );
};

const Dig: React.FC<P> = ({t, l}) => {
  const stroke = (l * 1.8) % 1;
  const sh = stroke < 0.5 ? lerp(stroke, [0, 0.5], [-60, 40]) : lerp(stroke, [0.5, 1], [40, -60]);
  const day = (l * 0.6) % 1;
  return (
    <Camera t={t} zoom={1.05} fy={1100}>
      <Dirt t={t} scroll={l * 60} />
      <Beam o={0.25 + 0.3 * Math.sin(day * Math.PI)} color={day > 0.5 ? '#9FB8FF' : '#FFF3C4'} />
      <ellipse cx={540} cy={1560} rx={520} ry={90} fill="#2A1A10" />
      {Array.from({length: 18}).map((_, i) => {
        const k = ((l * 1.8 + rnd(i)) % 1);
        const x = 640 + k * (200 + rnd(i + 2) * 300) * (i % 2 ? 1 : -1);
        const y = 1480 - Math.sin(k * Math.PI) * (300 + rnd(i) * 300);
        return <ellipse key={i} cx={x} cy={y} rx={16 + rnd(i) * 14} ry={12} fill="#5E3B24" opacity={1 - k * 0.6} />;
      })}
      <Benny t={t} x={480} y={1560} scale={1.0} emotion="angry" talk={talk(t)} armR={100 + sh} elbowR={-20} armL={60 + sh * 0.6} elbowL={-30}
        shovel={120 + sh} dirty={1} squash={Math.sin(l * 11) * 0.04} />
    </Camera>
  );
};

const Clink: React.FC<P> = ({t, l, d}) => {
  const glow = lerp(l, [0, 0.4, d], [0, 1, 1.15]);
  return (
    <Camera t={t} zoom={lerp(l, [0, d], [1.0, 1.35])} fx={540} fy={1250}>
      <Dirt t={t} />
      <Glow id="gold" cx={700} cy={1500} r={600 * glow} color="#FFC233" o={0.85} />
      <path d="M600,1520 L780,1460 L840,1520 L660,1580 Z" fill="#FFCC33" stroke="#B8860B" strokeWidth={8} />
      <path d="M620,1520 L770,1472" stroke="#FFF7C2" strokeWidth={10} opacity={0.8} />
      <Sparkles t={t} cx={720} cy={1500} r={180 * glow} n={16} />
      <Benny t={t} x={380} y={1620} scale={1.05} emotion="shock" talk={talk(t)} look={[1, 0.8]} armL={40} armR={70} elbowL={-30} elbowR={-50} dirty={1} lit="#FFCC33" />
    </Camera>
  );
};

const Rich: React.FC<P> = ({t, l, d}) => {
  const mansion = spring({frame: (l - 0.8) * 30, fps: 30, config: {damping: 11}});
  const car = lerp(l, [2.4, 3.2], [1400, 760]);
  const tiger = spring({frame: (l - 3.9) * 30, fps: 30, config: {damping: 8}});
  return (
    <SceneIn local={l} kind="flash">
      <Camera t={t} zoom={lerp(l, [0, d], [1.08, 1.0])} fy={1000}>
        <defs>
          <radialGradient id="rich" cx="0.5" cy="0.4" r="0.8"><stop offset="0" stopColor="#FFF1A8" /><stop offset="0.5" stopColor="#FFB82E" /><stop offset="1" stopColor="#C46A00" /></radialGradient>
        </defs>
        <rect x={-200} y={-200} width={1480} height={2400} fill="url(#rich)" />
        {/* light rays */}
        <g transform={`translate(540,700) rotate(${t * 10})`} opacity={0.25}>
          {Array.from({length: 12}).map((_, i) => <path key={i} d="M0,0 L-60,-1400 L60,-1400 Z" fill="#FFF" transform={`rotate(${i * 30})`} />)}
        </g>
        {/* mansion */}
        <g transform={`translate(540,1180) scale(${mansion})`}>
          <rect x={-330} y={-300} width={660} height={300} fill="#FFF8E7" stroke="#B08A3A" strokeWidth={8} />
          <path d="M-370,-300 L0,-470 L370,-300 Z" fill="#E8B923" stroke="#B08A3A" strokeWidth={8} />
          {[-240, -120, 120, 240].map((x) => <rect key={x} x={x - 30} y={-230} width={60} height={90} fill="#7FC8FF" stroke="#B08A3A" strokeWidth={5} />)}
          <rect x={-50} y={-160} width={100} height={160} fill="#8B5A2B" />
          {[-300, -180, 180, 300].map((x) => <rect key={x} x={x - 12} y={-300} width={24} height={300} fill="#FFFDF5" stroke="#D8C9A0" strokeWidth={3} />)}
        </g>
        {/* golden car */}
        <g transform={`translate(${car},1500)`}>
          <path d="M-220,0 L-200,-70 Q-140,-80 -100,-130 L80,-130 Q130,-80 200,-70 L230,0 Z" fill="#FFD23F" stroke="#9A6B00" strokeWidth={8} />
          <path d="M-80,-120 L60,-120 L100,-75 L-120,-75 Z" fill="#9FE3FF" />
          <circle cx={-130} cy={0} r={44} fill="#222" /><circle cx={140} cy={0} r={44} fill="#222" />
          <circle cx={-130} cy={0} r={18} fill="#FFD23F" /><circle cx={140} cy={0} r={18} fill="#FFD23F" />
        </g>
        {/* Steve the tiger */}
        <g transform={`translate(860,1700) scale(${tiger})`}>
          <ellipse cx={0} cy={-40} rx={110} ry={70} fill="#FF9A2E" stroke="#3A1F0A" strokeWidth={7} />
          {[-60, -20, 20, 60].map((x) => <path key={x} d={`M${x},-108 Q${x + 10},-70 ${x},-30`} stroke="#2A1608" strokeWidth={12} fill="none" />)}
          <circle cx={-90} cy={-120} r={70} fill="#FF9A2E" stroke="#3A1F0A" strokeWidth={7} />
          <circle cx={-140} cy={-178} r={22} fill="#FF9A2E" stroke="#3A1F0A" strokeWidth={6} /><circle cx={-40} cy={-178} r={22} fill="#FF9A2E" stroke="#3A1F0A" strokeWidth={6} />
          <ellipse cx={-90} cy={-95} rx={40} ry={28} fill="#FFF3E0" />
          <circle cx={-115} cy={-130} r={10} fill="#1A1A1A" /><circle cx={-65} cy={-130} r={10} fill="#1A1A1A" />
          <path d="M-100,-98 L-80,-98 L-90,-86 Z" fill="#E05A5A" />
          <path d="M-110,-75 Q-90,-62 -70,-75" stroke="#3A1F0A" strokeWidth={5} fill="none" />
        </g>
        {/* coin rain */}
        {Array.from({length: 26}).map((_, i) => {
          const y = ((l * (500 + rnd(i) * 400) + rnd(i + 1) * 2000) % 2100) - 150;
          const x = rnd(i + 20) * 1080;
          const w = Math.abs(Math.cos(t * 6 + i)) * 34 + 4;
          return <ellipse key={i} cx={x} cy={y} rx={w} ry={34} fill="#FFD23F" stroke="#B8860B" strokeWidth={5} />;
        })}
        <Benny t={t} x={360} y={1720} scale={0.95} emotion="happy" glasses talk={talk(t)} armL={150 + Math.sin(t * 8) * 15} armR={150 + Math.cos(t * 8) * 15}
          elbowL={10} elbowR={10} squash={Math.abs(Math.sin(t * 6)) * -0.06} />
        <Sparkles t={t} cx={540} cy={900} r={520} n={22} />
      </Camera>
    </SceneIn>
  );
};

const Alarm: React.FC<P> = ({t, l}) => {
  const on = l > 1.0;
  const flash = on ? (Math.floor(l * 8) % 2 === 0 ? 0.35 : 0) : 0;
  const crack = lerp(l, [1.0, 1.4], [0, 1]);
  return (
    <AbsoluteFill>
      <Camera t={t} zoom={lerp(l, [0, 1], [1.0, 1.25])} fy={1000} shake={on ? 2.2 : 0} rot={on ? Math.sin(t * 40) * 1.5 : 0}>
        <rect x={-200} y={-200} width={1480} height={2400} fill="#FFB82E" />
        <Benny t={t} x={540} y={1700} scale={1.15} emotion={on ? 'shock' : 'happy'} glasses={!on} talk={0} armL={on ? 120 : 30} armR={on ? 120 : 30} />
        <g opacity={crack} stroke="#FFF" strokeWidth={10} fill="none">
          <path d="M540,960 L380,700 L300,420 M540,960 L760,760 L900,500 M540,960 L620,1280 L560,1600 M540,960 L250,1100 L80,1060" />
        </g>
      </Camera>
      <AbsoluteFill style={{background: '#FF2D2D', opacity: flash}} />
      {on && (
        <div style={{position: 'absolute', top: 1050, width: '100%', textAlign: 'center', fontFamily: '"Arial Black", Arial', fontSize: 170, fontWeight: 900,
          color: '#FFF', WebkitTextStroke: '16px #111', paintOrder: 'stroke fill', transform: `rotate(${Math.sin(t * 30) * 4}deg) scale(${1 + 0.06 * Math.sin(t * 50)})`}}>
          BEEP BEEP
        </div>
      )}
    </AbsoluteFill>
  );
};

const Bedroom: React.FC<{t: number; pan: number; reveal?: number}> = ({t, pan, reveal = 0}) => (
  <g transform={`translate(${-pan},0)`}>
    <rect x={-400} y={-200} width={2400} height={1500} fill="#3D4A7A" />
    <rect x={-400} y={1300} width={2400} height={900} fill="#6B4F3A" />
    {Array.from({length: 12}).map((_, i) => <rect key={i} x={-400 + i * 200} y={1300} width={6} height={900} fill="#5A4130" />)}
    {/* window with morning light */}
    <rect x={120} y={380} width={360} height={440} fill="#FFD9A8" stroke="#2A2340" strokeWidth={14} />
    <path d="M300,380 L300,820 M120,600 L480,600" stroke="#2A2340" strokeWidth={10} />
    <Glow id="win" cx={300} cy={600} r={500} color="#FFD9A8" o={0.35} />
    {/* bed */}
    <rect x={180} y={1180} width={720} height={200} rx={20} fill="#8B5A2B" />
    <rect x={160} y={1000} width={70} height={380} rx={14} fill="#7A4A22" />
    <rect x={220} y={1100} width={660} height={120} rx={40} fill="#5FA8D3" />
    <ellipse cx={300} cy={1090} rx={110} ry={50} fill="#FFFFFF" />
    {/* the shovel */}
    <g transform={`translate(1180,1420) rotate(-12)`}>
      <rect x={-10} y={-640} width={20} height={520} rx={8} fill="#8B5A2B" stroke="#2A1A14" strokeWidth={5} />
      <path d="M-70,-140 L70,-140 L58,0 Q0,50 -58,0 Z" fill="#B8C2CC" stroke="#2A1A14" strokeWidth={7} />
      <g fill="#5E3B24"><ellipse cx={-20} cy={-30} rx={34} ry={20} /><ellipse cx={30} cy={-70} rx={22} ry={14} /></g>
    </g>
    <g fill="#5E3B24">
      {Array.from({length: 7}).map((_, i) => <ellipse key={i} cx={1040 + rnd(i) * 320} cy={1480 + rnd(i + 3) * 80} rx={20 + rnd(i) * 26} ry={12} />)}
    </g>
    {reveal > 0 && <Glow id="shov" cx={1150} cy={1150} r={500} color="#FFFFFF" o={0.25 * reveal} />}
  </g>
);

const Bed: React.FC<P> = ({t, l, d}) => {
  const line2 = tl.scenes.find((s) => s.id === 'bed')!.lines[1];
  const pan = lerp(t, [line2.start, line2.end], [0, 380]);
  return (
    <SceneIn local={l} kind="flash">
      <Camera t={t} zoom={lerp(l, [0, d], [1.15, 1.05])} fy={1050} fx={540}>
        <Bedroom t={t} pan={pan} />
        <g transform={`translate(${-pan},0)`}>
          <Benny t={t} x={470} y={1360} scale={0.8} emotion="sad" talk={talk(t)} armL={90} armR={20} elbowL={-80}
            look={[pan > 150 ? 1 : -0.3, 0]} />
          <rect x={240} y={1140} width={640} height={250} rx={50} fill="#4C96C6" />
        </g>
      </Camera>
    </SceneIn>
  );
};

const Shovel: React.FC<P> = ({t, l}) => {
  const z = lerp(l, [0, 0.35], [1.05, 1.6], undefined);
  return (
    <AbsoluteFill>
      <Camera t={t} zoom={z} fx={1000} fy={1150} shake={l < 0.3 ? 1.5 : 0}>
        <Bedroom t={t} pan={380} reveal={1} />
        <g transform="translate(-380,0)">
          <Benny t={t} x={470} y={1360} scale={0.8} emotion="shock" talk={0} look={[1, 0.3]} armL={60} armR={60} elbowL={-60} elbowR={-60} />
          <rect x={240} y={1140} width={640} height={250} rx={50} fill="#4C96C6" />
        </g>
      </Camera>
      <AbsoluteFill style={{background: 'white', opacity: interpolate(l, [0, 0.12], [0.9, 0], clamp)}} />
    </AbsoluteFill>
  );
};

const SCENES: Record<string, React.FC<P>> = {walk: Walk, crack: Crack, fall: Fall, bottom: Bottom, dig: Dig, clink: Clink, rich: Rich, alarm: Alarm, bed: Bed, shovel: Shovel};

export const TheHole: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const s = tl.scenes[sceneAt(tl, t)];
  const C = SCENES[s.id];
  return (
    <AbsoluteFill style={{backgroundColor: '#000'}}>
      <Audio src={staticFile('GS-0001/mix.wav')} />
      <C t={t} l={t - s.start} d={s.end - s.start} />
      <Vignette strength={s.id === 'rich' ? 0.3 : 0.55} />
      <Captions tl={tl} t={t} colors={{N: '#FFD23F', BENNY: '#7CF0FF'}} />
    </AbsoluteFill>
  );
};

export const theHoleFrames = Math.ceil(tl.duration * 30);
