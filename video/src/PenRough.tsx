// GX-0001 ROUGH PREVIEW: timing check for "How does a ballpoint pen work?".
// Placeholder art only. Every frame is labelled PROTOTYPE. Narration comes from public/GX-0001/narration.wav
// (made locally with Kokoro, Voice A). Beat text and timings are read from the script itself.
import React from 'react';
import {AbsoluteFill, Audio, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig, Easing} from 'remotion';
import script from '../../explainers/GX-0001-ballpoint-pen/script.json';

type Beat = {id: string; role: string; start: number; end: number; narration: string; on_screen_text: string};
const beats = script.beats as Beat[];

const C = {paper: '#FFF8EC', ink: '#1E4FD8', inkDark: '#12307F', steel: '#9AA6B2', steelDark: '#5C6873', text: '#1B1B2F', accent: '#FF7A59'};

const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

// Dot: original placeholder guide (ink droplet + pen-nib hat).
const Dot: React.FC<{t: number; x: number; y: number; scale?: number; wave?: boolean}> = ({t, x, y, scale = 1, wave}) => {
  const bob = Math.sin(t * 4) * 8;
  const blink = (t % 3) > 2.85 ? 0.15 : 1;
  const arm = wave ? Math.sin(t * 10) * 25 : 0;
  return (
    <g transform={`translate(${x},${y + bob}) scale(${scale})`}>
      <path d="M0,-120 C40,-60 90,-10 90,40 C90,95 48,130 0,130 C-48,130 -90,95 -90,40 C-90,-10 -40,-60 0,-120 Z" fill={C.ink} />
      <path d="M-30,-60 C-10,-90 0,-105 0,-120" stroke="#6E93FF" strokeWidth={10} fill="none" strokeLinecap="round" />
      <path d="M-28,-112 L28,-112 L0,-175 Z" fill={C.steel} stroke={C.steelDark} strokeWidth={5} />
      <circle cx={0} cy={-150} r={6} fill={C.steelDark} />
      {[-32, 32].map((ex) => (
        <g key={ex}>
          <ellipse cx={ex} cy={30} rx={22} ry={28 * blink} fill="white" />
          <circle cx={ex + 4} cy={34} r={12 * blink} fill={C.text} />
          <circle cx={ex + 9} cy={26} r={4 * blink} fill="white" />
        </g>
      ))}
      <path d="M-22,78 Q0,98 22,78" stroke="white" strokeWidth={7} fill="none" strokeLinecap="round" />
      <line x1={-85} y1={50} x2={-125} y2={80} stroke={C.ink} strokeWidth={14} strokeLinecap="round" />
      <line x1={85} y1={50} x2={125} y2={10 - arm} stroke={C.ink} strokeWidth={14} strokeLinecap="round" />
    </g>
  );
};

// Pen tip close-up: socket + ball, ball stripe rotates to show rolling.
const Tip: React.FC<{roll: number; inkOn: number; cx: number; cy: number; s: number}> = ({roll, inkOn, cx, cy, s}) => (
  <g transform={`translate(${cx},${cy}) scale(${s})`}>
    <path d="M-160,-520 L160,-520 L70,-40 L-70,-40 Z" fill={C.steel} stroke={C.steelDark} strokeWidth={6} />
    <rect x={-45} y={-520} width={90} height={470} fill={C.ink} opacity={inkOn} />
    <circle cx={0} cy={0} r={62} fill="#D9DEE4" stroke={C.steelDark} strokeWidth={6} />
    <circle cx={0} cy={0} r={62} fill={C.ink} opacity={inkOn * 0.55} />
    <g transform={`rotate(${roll})`}>
      <path d="M-62,0 A62,62 0 0 1 62,0" stroke="white" strokeWidth={8} fill="none" opacity={0.7} />
      <circle cx={-25} cy={-25} r={12} fill="white" opacity={0.8} />
    </g>
  </g>
);

const BeatArt: React.FC<{b: Beat; t: number; local: number; dur: number}> = ({b, t, local, dur}) => {
  const p = Math.min(1, local / dur);
  switch (b.id) {
    case 'b1': {
      const draw = interpolate(local, [0, 2], [1, 0], clamp);
      const zoom = interpolate(local, [2, 3.6], [1, 2.2], {...clamp, easing: Easing.inOut(Easing.cubic)});
      const penX = interpolate(local, [0, 2], [260, 820], clamp);
      return (
        <g transform={`translate(540,1000) scale(${zoom}) translate(${-penX},-1080)`}>
          <path d="M240,1100 C320,1020 380,1180 460,1100 S600,1020 680,1100 S800,1180 840,1100" stroke={C.ink} strokeWidth={10} fill="none"
            strokeDasharray={1000} strokeDashoffset={1000 * draw} strokeLinecap="round" />
          <g transform={`translate(${penX},1095) rotate(-30)`}>
            <rect x={-28} y={-560} width={56} height={460} rx={20} fill={C.accent} />
            <path d="M-28,-100 L28,-100 L8,-8 L-8,-8 Z" fill={C.steel} />
            <circle cx={0} cy={-4} r={7} fill="#D9DEE4" stroke={C.steelDark} strokeWidth={2} />
          </g>
        </g>
      );
    }
    case 'b2': {
      const s = interpolate(local, [0, dur], [1.0, 1.25], clamp);
      const lab = spring({frame: local * 30 - 30, fps: 30});
      return (
        <g>
          <Tip roll={local * 40} inkOn={0} cx={540} cy={1150} s={s} />
          <g opacity={lab} transform={`translate(${540 + 150 * s},${1150})`}>
            <line x1={0} y1={0} x2={120} y2={-120} stroke={C.text} strokeWidth={5} />
            <text x={130} y={-130} fontSize={56} fontWeight={800} fill={C.text}>&lt; 2 mm</text>
          </g>
        </g>
      );
    }
    case 'b3': {
      const pan = interpolate(local, [0, dur], [-260, 120], {...clamp, easing: Easing.inOut(Easing.quad)});
      const fill = interpolate(local, [0.5, dur - 0.5], [0, 1], clamp);
      return (
        <g transform={`translate(0,${pan})`}>
          <Tip roll={0} inkOn={fill} cx={540} cy={1250} s={1.2} />
          {[0, 1, 2].map((i) => {
            const y = ((local * 220 + i * 140) % 420) + 650;
            return <path key={i} d={`M540,${y} l-22,-36 l44,0 Z`} fill="white" opacity={0.85} />;
          })}
          <text x={790} y={900} fontSize={54} fontWeight={800} fill={C.inkDark}>gravity</text>
          <line x1={860} y1={930} x2={860} y2={1060} stroke={C.inkDark} strokeWidth={8} />
          <path d="M836,1050 L860,1090 L884,1050 Z" fill={C.inkDark} />
        </g>
      );
    }
    case 'b4': {
      const track = interpolate(local, [0, dur], [0, 1], clamp);
      return (
        <g>
          <rect x={0} y={1200} width={1080} height={220} fill="white" />
          <path d={`M60,1210 L${60 + 960 * track},1210`} stroke={C.ink} strokeWidth={18} strokeLinecap="round" />
          <Tip roll={local * 260} inkOn={1} cx={60 + 960 * track} cy={1145} s={1.0} />
        </g>
      );
    }
    case 'b5': {
      const pull = interpolate(local, [0, dur], [1.3, 1.0], clamp);
      return (
        <g>
          <Tip roll={local * 60} inkOn={1} cx={540} cy={1100} s={pull} />
          {[0, 1, 2, 3].map((i) => {
            const k = (local * 0.9 + i * 0.25) % 1;
            const x = 540 + (i % 2 ? 1 : -1) * (300 - 180 * Math.sin(k * Math.PI));
            return <circle key={i} cx={x} cy={1180 + i * 40} r={26} fill="none" stroke={C.steelDark} strokeWidth={5} opacity={0.8} />;
          })}
          <text x={540} y={1460} fontSize={52} fontWeight={800} fill={C.inkDark} textAnchor="middle">air stays out</text>
        </g>
      );
    }
    default: {
      const pop = spring({frame: local * 30, fps: 30});
      return (
        <g>
          <g transform={`translate(540,1000) scale(${pop})`}>
            <circle r={130} fill="#D9DEE4" stroke={C.steelDark} strokeWidth={8} />
            <path d="M-130,0 A130,130 0 0 1 130,0" stroke="white" strokeWidth={12} fill="none" opacity={0.7} transform={`rotate(${t * 90})`} />
          </g>
          <text x={540} y={1300} fontSize={70} fontWeight={900} fill={C.text} textAnchor="middle" opacity={pop}>One tiny ball</text>
        </g>
      );
    }
  }
};

export const PenRough: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const idx = Math.max(0, beats.findIndex((b) => t >= b.start && t < b.end));
  const b = beats[idx] ?? beats[beats.length - 1];
  const local = t - b.start;
  const dur = b.end - b.start;
  const fadeIn = interpolate(local, [0, 0.25], [0, 1], clamp);
  const fadeOut = interpolate(local, [dur - 0.2, dur], [1, 0], clamp);
  const fade = idx === beats.length - 1 ? fadeIn : Math.min(fadeIn, fadeOut);
  const textPop = spring({frame: (local - 0.2) * fps, fps, config: {damping: 12}});

  return (
    <AbsoluteFill style={{backgroundColor: C.paper, fontFamily: 'Arial, Helvetica, sans-serif'}}>
      <Audio src={staticFile('GX-0001/narration.wav')} />
      <svg viewBox="0 0 1080 1920" width={1080} height={1920} style={{position: 'absolute', opacity: fade}}>
        <BeatArt b={b} t={t} local={local} dur={dur} />
      </svg>
      <svg viewBox="0 0 1080 1920" width={1080} height={1920} style={{position: 'absolute'}}>
        <Dot t={t} x={b.id === 'b6' ? 540 : 900} y={b.id === 'b6' ? 620 : 1700} scale={b.id === 'b6' ? 1.2 : 0.7} wave={b.id === 'b6' || b.id === 'b1'} />
      </svg>
      {/* on-screen headline */}
      <div style={{position: 'absolute', top: 250, width: '100%', textAlign: 'center', transform: `scale(${textPop})`}}>
        <span style={{background: C.text, color: 'white', fontSize: 64, fontWeight: 900, padding: '18px 34px', borderRadius: 24}}>{b.on_screen_text}</span>
      </div>
      {/* caption = narration of this beat */}
      <div style={{position: 'absolute', bottom: 110, left: 70, right: 230, color: C.text, fontSize: 46, fontWeight: 700, lineHeight: 1.25,
        background: 'rgba(255,255,255,0.85)', padding: '18px 26px', borderRadius: 18, opacity: fadeIn}}>{b.narration}</div>
      {/* prototype label + beat marker */}
      <div style={{position: 'absolute', top: 60, left: 50, background: '#D62828', color: 'white', fontSize: 40, fontWeight: 900, padding: '10px 22px', borderRadius: 10, letterSpacing: 3}}>PROTOTYPE · ROUGH</div>
      <div style={{position: 'absolute', top: 70, right: 50, color: C.steelDark, fontSize: 34, fontWeight: 700}}>{b.id} {b.role} · {t.toFixed(1)}s</div>
    </AbsoluteFill>
  );
};
