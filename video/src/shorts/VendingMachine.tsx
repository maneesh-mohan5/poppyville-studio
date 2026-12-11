// GS-0005 "Never press the REFUND button": original absurd comedy loop.
import React from 'react';
import {AbsoluteFill, Audio, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import tlJson from '../../public/GS-0005/timeline.json';
import {Benny} from '../kit/Benny';
import {Pip} from '../kit/Pip';
import {Camera, Captions, clamp, Glow, lerp, mouthFor, rnd, sceneAt, SceneIn, Sparkles, Timeline, Vignette} from '../kit/fx';

const tl = tlJson as Timeline;
type P = {t: number; l: number; d: number};
const bt = (t: number) => mouthFor(tl, t, 'BENNY');
const pt = (t: number) => mouthFor(tl, t, 'PIP');
const sp = (l: number, delay = 0, damping = 10) => spring({frame: (l - delay) * 30, fps: 30, config: {damping}});
const ln = (s: number, i: number) => tl.scenes[s].lines[i];

const Street: React.FC<{t: number; dusk?: number}> = ({t, dusk = 0}) => (
  <g>
    <defs>
      <linearGradient id="st" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stopColor={dusk ? '#3B2D5E' : '#8FD3FF'} /><stop offset="1" stopColor={dusk ? '#F28C6B' : '#E6F6FF'} />
      </linearGradient>
    </defs>
    <rect x={-600} y={-400} width={2400} height={2800} fill="url(#st)" />
    {Array.from({length: 9}).map((_, i) => {
      const w = 180 + rnd(i) * 120, h = 500 + rnd(i + 3) * 500, x = -200 + i * 170;
      return (
        <g key={i}>
          <rect x={x} y={1300 - h} width={w} height={h} fill={['#7B8FB5', '#9AA8C8', '#6C7FA8'][i % 3]} />
          {Array.from({length: Math.floor(h / 90)}).map((_, k) => (
            <rect key={k} x={x + 24} y={1300 - h + 30 + k * 90} width={w - 48} height={40} fill={(i + k) % 3 ? '#DDEBFF' : '#FFE9A8'} opacity={0.7} />
          ))}
        </g>
      );
    })}
    <rect x={-600} y={1300} width={2400} height={1200} fill="#B9C1CC" />
    <rect x={-600} y={1300} width={2400} height={24} fill="#8D96A3" />
  </g>
);

const Machine: React.FC<{x: number; y: number; s?: number; blink?: boolean; t: number; refundGlow?: number}> = ({x, y, s = 1, blink, t, refundGlow = 0}) => (
  <g transform={`translate(${x},${y}) scale(${s})`}>
    <rect x={-210} y={-760} width={420} height={760} rx={26} fill="#E53946" stroke="#3A0E12" strokeWidth={10} />
    <rect x={-170} y={-700} width={250} height={480} rx={12} fill="#BFE6FF" stroke="#3A0E12" strokeWidth={8} />
    {Array.from({length: 4}).map((_, r) => Array.from({length: 3}).map((_, c) => (
      <rect key={`${r}${c}`} x={-150 + c * 76} y={-680 + r * 115} width={56} height={80} rx={8} fill={['#FFD23F', '#7CF0A8', '#FF9F43', '#C792EA'][(r + c) % 4]} />
    )))}
    <rect x={100} y={-700} width={80} height={250} rx={10} fill="#2B2D42" />
    {Array.from({length: 6}).map((_, i) => <circle key={i} cx={125 + (i % 2) * 32} cy={-660 + Math.floor(i / 2) * 50} r={12} fill={blink && Math.floor(t * 6) % 6 === i ? '#FFF46B' : '#8D99AE'} />)}
    <rect x={110} y={-420} width={60} height={14} rx={6} fill="#111" />
    <g>
      <rect x={95} y={-370} width={90} height={60} rx={10} fill="#FFD23F" stroke="#3A0E12" strokeWidth={6} />
      <text x={140} y={-332} textAnchor="middle" fontFamily='"Arial Black", Arial' fontSize={22} fill="#3A0E12">REFUND</text>
      {refundGlow > 0 && <Glow id="rg" cx={140} cy={-340} r={160} color="#FFF46B" o={refundGlow} />}
    </g>
    <rect x={-170} y={-170} width={250} height={90} rx={10} fill="#2B2D42" />
  </g>
);

const Coin: React.FC<P> = ({t, l, d}) => {
  const cx = lerp(l, [1.6, 2.4], [380, 640]);
  const cy = lerp(l, [1.6, 2.4], [1180, 1110]);
  return (
    <SceneIn local={l} kind="flash">
      <Camera t={t} zoom={lerp(l, [0, d], [1.0, 1.3])} fx={600} fy={1150}>
        <Street t={t} />
        <Machine x={680} y={1560} t={t} />
        <Benny t={t} x={330} y={1720} scale={0.9} emotion="neutral" armR={l > 1.4 && l < 2.6 ? 95 : 15} elbowR={-10} look={[1, -0.4]} />
        {l > 1.4 && l < 2.5 && <ellipse cx={cx} cy={cy} rx={Math.abs(Math.cos(t * 10)) * 18 + 4} ry={18} fill="#FFD23F" stroke="#B8860B" strokeWidth={4} />}
      </Camera>
    </SceneIn>
  );
};

const Drop: React.FC<P> = ({t, l}) => {
  const hi = t >= ln(1, 1).start;
  const pop = sp(t - ln(1, 1).start, 0, 7);
  return (
    <Camera t={t} zoom={hi ? 1.45 : 1.25} fx={hi ? 560 : 600} fy={1500}>
      <Street t={t} />
      <Machine x={680} y={1560} t={t} blink />
      <Benny t={t} x={330} y={1720} scale={0.9} emotion={hi ? 'shock' : 'neutral'} talk={bt(t)} look={[1, 0.6]} />
      {hi && <Pip t={t} x={600} y={1440} scale={0.35 * pop} talk={pt(t)} emotion="happy" armUp={0.8} look={[-1, 0]} />}
    </Camera>
  );
};

const Grow: React.FC<P> = ({t, l, d}) => {
  const s1 = lerp(t, [ln(2, 0).start + 1.0, ln(2, 0).start + 1.5], [0.6, 1.0]);
  const s2 = lerp(t, [ln(2, 1).start + 1.0, ln(2, 1).start + 1.5], [0, 0.9]);
  const scale = s1 + s2;
  return (
    <SceneIn local={l} kind="whip">
      <Camera t={t} zoom={lerp(l, [0, d], [1.2, 0.95])} fy={1350}>
        <Street t={t} />
        {t < ln(2, 0).start + 0.9 && <g transform="translate(700,1520)"><path d="M-60,0 L60,0 L50,-40 L-50,-40 Z" fill="#F4D9A6" stroke="#7A5530" strokeWidth={5} /><rect x={-55} y={-30} width={110} height={12} fill="#7CF0A8" /></g>}
        {t < ln(2, 1).start + 0.9 && <g transform="translate(850,1600)"><rect x={-130} y={-90} width={260} height={24} fill="#8B5A2B" /><rect x={-120} y={-66} width={14} height={66} fill="#555" /><rect x={106} y={-66} width={14} height={66} fill="#555" /></g>}
        <Benny t={t} x={250} y={1760} scale={0.85} emotion="shock" look={[1, -0.5]} armL={30} armR={30} />
        <Pip t={t} x={680} y={1680} scale={scale} talk={pt(t)} emotion="happy" armUp={t > ln(2, 2).start ? 1 : 0.2} look={[-0.6, 0]} />
      </Camera>
    </SceneIn>
  );
};

const Giant: React.FC<P> = ({t, l}) => {
  const step = Math.floor(l * 1.25);
  const btn = t >= ln(3, 1).start;
  return (
    <Camera t={t} zoom={btn ? 1.1 : 0.9} fy={btn ? 1400 : 1100} shake={(l * 1.25) % 1 < 0.15 ? 1.6 : 0.2}>
      <Street t={t} dusk={1} />
      <Glow id="gg" cx={540} cy={700} r={700} color="#FF7A59" o={0.25} />
      <Pip t={t} x={560} y={1330} scale={6.5} talk={pt(t)} emotion="happy" look={[0, 0.6]} armUp={0.5 + 0.3 * Math.sin(t * 3)} />
      {Array.from({length: 8}).map((_, i) => {
        const k = ((l * 0.8 + rnd(i)) % 1);
        return <rect key={i} x={200 + rnd(i) * 700} y={1250 - k * 800} width={40 + rnd(i + 3) * 40} height={30} fill="#7B8FB5" transform={`rotate(${k * 300} ${200 + rnd(i) * 700} ${1250 - k * 800})`} opacity={1 - k} />;
      })}
      <Benny t={t} x={190} y={1800} scale={0.6} emotion={btn ? 'angry' : 'scared'} talk={bt(t)} armL={btn ? 120 : 160} armR={btn ? 120 : 160} elbowL={-30} elbowR={-30} look={[1, -1]} />
      <Machine x={900} y={1820} s={0.5} t={t} refundGlow={btn ? 0.5 + 0.4 * Math.sin(t * 10) : 0} />
      {step < 0 && null}
    </Camera>
  );
};

const Refund: React.FC<P> = ({t, l}) => {
  const press = sp(l, 1.4, 8);
  return (
    <AbsoluteFill>
      <Camera t={t} zoom={lerp(l, [0, 1.4], [1.6, 2.6])} fx={1040} fy={1480} shake={l > 1.4 && l < 1.7 ? 1.2 : 0}>
        <Street t={t} dusk={1} />
        <Machine x={900} y={1820} s={1.0} t={t} refundGlow={0.6 + 0.3 * Math.sin(t * 12)} />
        <g transform={`translate(${lerp(l, [0.6, 1.4], [1460, 1290])},1490) rotate(-90)`}>
          <rect x={-22} y={-200} width={44} height={200} rx={20} fill="#F2B98C" stroke="#2A1A14" strokeWidth={6} />
        </g>
      </Camera>
      <AbsoluteFill style={{background: 'white', opacity: interpolate(l, [1.6, 1.9, 2.4], [0, 0.85, 0], clamp)}} />
      {press > 0 && l > 1.6 && Array.from({length: 12}).map((_, i) => (
        <div key={i} style={{position: 'absolute', left: 0, right: 0, top: ((i * 173 + l * 900) % 1920), height: 10 + (i % 3) * 8, background: 'rgba(255,255,255,0.25)'}} />
      ))}
    </AbsoluteFill>
  );
};

const Rewind: React.FC<P> = ({t, l, d}) => {
  const k = lerp(l, [0.2, 3.6], [1, 0], (x) => x);
  const scale = 0.35 + k * 6;
  return (
    <AbsoluteFill>
      <Camera t={t} zoom={0.95} fy={1300} rot={Math.sin(t * 25) * (k > 0.05 ? 0.8 : 0)}>
        <Street t={t} dusk={k > 0.5 ? 1 : 0} />
        <Pip t={t} x={lerp(k, [0, 1], [700, 560], (x) => x)} y={lerp(k, [0, 1], [1550, 1330], (x) => x)} scale={scale} talk={0} emotion="shock" look={[0, 0]} />
        <Machine x={760} y={1700} s={0.7} t={t} />
        <Benny t={t} x={260} y={1780} scale={0.85} emotion={k < 0.05 ? 'happy' : 'shock'} talk={bt(t)} look={[1, -0.3]} />
      </Camera>
      {k > 0.02 && (
        <AbsoluteFill style={{background: 'repeating-linear-gradient(0deg, rgba(0,0,0,0.12) 0 4px, transparent 4px 9px)'}} />
      )}
      {k > 0.02 && <div style={{position: 'absolute', top: 120, left: 60, fontFamily: '"Arial Black", Arial', fontSize: 80, color: '#FFF', WebkitTextStroke: '8px #111', paintOrder: 'stroke fill'}}>◀◀</div>}
      {d < 0 && null}
    </AbsoluteFill>
  );
};

const Again: React.FC<P> = ({t, l, d}) => {
  const c1 = sp(l, 1.1, 9), c2 = sp(l, 2.3, 9);
  const whisper = t >= ln(6, 1).start;
  return (
    <Camera t={t} zoom={whisper ? lerp(t - ln(6, 1).start, [0, 1.5], [1.3, 1.6]) : lerp(l, [0, 3], [1.0, 1.3])} fx={420} fy={1350}>
      <Street t={t} />
      <Machine x={700} y={1600} t={t} blink />
      <Benny t={t} x={330} y={1740} scale={0.9} emotion={whisper ? 'scared' : 'smug'} talk={bt(t)} armR={60} elbowR={-50} look={[0.3, -1]} />
      {[c1, c2].map((c, i) => (
        <ellipse key={i} cx={440 + i * 50} cy={1500 - c * 40} rx={c * 26} ry={c * 26} fill="#FFD23F" stroke="#B8860B" strokeWidth={5} />
      ))}
      {c2 > 0.5 && <Sparkles t={t} cx={465} cy={1460} r={110} n={8} />}
      {d < 0 && null}
    </Camera>
  );
};

const SCENES: Record<string, React.FC<P>> = {coin: Coin, drop: Drop, grow: Grow, giant: Giant, refund: Refund, rewind: Rewind, again: Again};

export const VendingMachine: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const s = tl.scenes[sceneAt(tl, t)];
  const C = SCENES[s.id];
  return (
    <AbsoluteFill style={{backgroundColor: '#000'}}>
      <Audio src={staticFile('GS-0005/mix.wav')} />
      <C t={t} l={t - s.start} d={s.end - s.start} />
      <Vignette strength={0.45} />
      <Captions tl={tl} t={t} colors={{N: '#FFD23F', BENNY: '#7CF0FF', PIP: '#6EE7B7'}} />
    </AbsoluteFill>
  );
};

export const vendingFrames = Math.ceil(tl.duration * 30);
