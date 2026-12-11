// Shared look-and-feel pieces for shorts: timeline access, karaoke captions, camera, particles, light, transitions.
import React from 'react';
import {AbsoluteFill, interpolate, Easing} from 'remotion';

export type Word = {w: string; s: number; e: number};
export type Line = {who: string; text: string; start: number; end: number; words: Word[]};
export type Scene = {id: string; start: number; end: number; lines: Line[]};
export type Timeline = {id: string; fps: number; duration: number; frames: number; scenes: Scene[]; mouth: number[]};

export const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
export const ease = Easing.bezier(0.45, 0, 0.2, 1);
export const lerp = (t: number, a: number[], b: number[], easing = ease) => interpolate(t, a, b, {...clamp, easing});

export const sceneAt = (tl: Timeline, t: number) => {
  const i = tl.scenes.findIndex((s) => t >= s.start && t < s.end);
  return i < 0 ? tl.scenes.length - 1 : i;
};

/** mouth opening for a speaker at time t (0 when someone else is talking) */
export const mouthFor = (tl: Timeline, t: number, who: string) => {
  for (const s of tl.scenes) for (const l of s.lines) if (t >= l.start && t <= l.end) return l.who === who ? tl.mouth[Math.floor(t * tl.fps)] ?? 0 : 0;
  return 0;
};

export const speaking = (tl: Timeline, t: number, who: string) => tl.scenes.some((s) => s.lines.some((l) => l.who === who && t >= l.start && t <= l.end));

/** Karaoke captions: 1-3 words at a time, big and bold, active word highlighted. */
export const Captions: React.FC<{tl: Timeline; t: number; colors?: Record<string, string>; y?: number}> = ({tl, t, colors = {}, y = 560}) => {
  let line: Line | undefined;
  for (const s of tl.scenes) for (const l of s.lines) if (t >= l.start - 0.05 && t <= l.end + 0.25) line = l;
  if (!line) return null;
  const chunks: Word[][] = [];
  let cur: Word[] = [];
  line.words.forEach((w) => {
    cur.push(w);
    if (cur.length === 3 || /[.,!?…]$/.test(w.w)) {
      chunks.push(cur);
      cur = [];
    }
  });
  if (cur.length) chunks.push(cur);
  const chunk = chunks.find((c) => t < c[c.length - 1].e + 0.02) ?? chunks[chunks.length - 1];
  const since = t - chunk[0].s;
  const pop = interpolate(since, [0, 0.08, 0.16], [0.7, 1.08, 1], clamp);
  const hi = colors[line.who] ?? '#FFD23F';
  return (
    <div style={{position: 'absolute', top: y, width: '100%', display: 'flex', justifyContent: 'center', transform: `scale(${pop})`}}>
      <div style={{display: 'flex', gap: 22, flexWrap: 'wrap', justifyContent: 'center', maxWidth: 940}}>
        {chunk.map((w, i) => {
          const active = t >= w.s && t < w.e + 0.05;
          return (
            <span key={i} style={{fontFamily: '"Arial Black", Arial, sans-serif', fontWeight: 900, fontSize: 92, letterSpacing: -1,
              color: active ? hi : '#FFFFFF', WebkitTextStroke: '14px #111', paintOrder: 'stroke fill',
              textShadow: '0 10px 0 rgba(0,0,0,0.35)', transform: active ? 'translateY(-6px) scale(1.06)' : 'none', display: 'inline-block'}}>
              {w.w.toUpperCase()}
            </span>
          );
        })}
      </div>
    </div>
  );
};

/** Camera: zoom/pan around a focus point plus optional shake. Wrap an SVG scene drawn in 1080x1920 space. */
export const Camera: React.FC<{zoom?: number; fx?: number; fy?: number; rot?: number; shake?: number; t: number; children: React.ReactNode}> = ({
  zoom = 1, fx = 540, fy = 960, rot = 0, shake = 0, t, children}) => {
  const sx = shake * (Math.sin(t * 91) + Math.sin(t * 53)) * 9;
  const sy = shake * (Math.cos(t * 77) + Math.sin(t * 61)) * 9;
  return (
    <svg viewBox="0 0 1080 1920" width={1080} height={1920} style={{position: 'absolute'}}>
      <g transform={`translate(${540 + sx},${960 + sy}) rotate(${rot}) scale(${zoom}) translate(${-fx},${-fy})`}>{children}</g>
    </svg>
  );
};

/** deterministic pseudo-random */
export const rnd = (i: number) => {
  const x = Math.sin(i * 127.1 + 311.7) * 43758.5453;
  return x - Math.floor(x);
};

export const Dust: React.FC<{t: number; n?: number; color?: string; area?: [number, number, number, number]; speed?: number}> = ({
  t, n = 40, color = 'rgba(255,240,200,0.7)', area = [0, 0, 1080, 1920], speed = 30}) => (
  <g>
    {Array.from({length: n}).map((_, i) => {
      const [x0, y0, w, h] = area;
      const x = x0 + ((rnd(i) * w + Math.sin(t * 0.6 + i) * 30) % w);
      const y = y0 + ((rnd(i + 99) * h - t * speed * (0.5 + rnd(i + 7))) % h + h) % h;
      return <circle key={i} cx={x} cy={y} r={2 + rnd(i + 3) * 5} fill={color} opacity={0.3 + 0.7 * Math.abs(Math.sin(t * 2 + i))} />;
    })}
  </g>
);

export const Sparkles: React.FC<{t: number; cx: number; cy: number; r: number; n?: number; color?: string}> = ({t, cx, cy, r, n = 14, color = '#FFF6C2'}) => (
  <g>
    {Array.from({length: n}).map((_, i) => {
      const a = rnd(i) * Math.PI * 2;
      const d = r * (0.3 + rnd(i + 5) * 0.7);
      const s = Math.max(0, Math.sin(t * 5 + i * 1.7)) * (14 + rnd(i + 2) * 22);
      const x = cx + Math.cos(a) * d, y = cy + Math.sin(a) * d;
      return <path key={i} d={`M${x},${y - s} L${x + s * 0.25},${y} L${x},${y + s} L${x - s * 0.25},${y} Z M${x - s},${y} L${x},${y + s * 0.25} L${x + s},${y} L${x},${y - s * 0.25} Z`} fill={color} />;
    })}
  </g>
);

export const Glow: React.FC<{id: string; cx: number; cy: number; r: number; color: string; o?: number}> = ({id, cx, cy, r, color, o = 1}) => (
  <g>
    <defs>
      <radialGradient id={id}>
        <stop offset="0%" stopColor={color} stopOpacity={o} />
        <stop offset="100%" stopColor={color} stopOpacity={0} />
      </radialGradient>
    </defs>
    <circle cx={cx} cy={cy} r={r} fill={`url(#${id})`} />
  </g>
);

export const Vignette: React.FC<{strength?: number}> = ({strength = 0.55}) => (
  <AbsoluteFill style={{background: `radial-gradient(ellipse at center, rgba(0,0,0,0) 55%, rgba(0,0,0,${strength}) 100%)`, pointerEvents: 'none'}} />
);

/** Quick flash + zoom-blur at the start of a scene (whip feel). */
export const SceneIn: React.FC<{local: number; kind?: 'flash' | 'whip' | 'none'; children: React.ReactNode}> = ({local, kind = 'whip', children}) => {
  const k = interpolate(local, [0, 0.22], [1, 0], clamp);
  return (
    <AbsoluteFill style={{transform: kind === 'whip' ? `scale(${1 + 0.12 * k})` : undefined, filter: kind === 'whip' && k > 0.02 ? `blur(${k * 14}px)` : undefined}}>
      {children}
      {kind === 'flash' && <AbsoluteFill style={{background: 'white', opacity: k}} />}
    </AbsoluteFill>
  );
};
