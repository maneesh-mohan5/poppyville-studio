// Benny: original Poppyville Studio character for general-audience shorts (not based on any existing character).
// Fully code-rigged SVG: walk cycle, arm angles, emotions, blink, look direction and lip-sync from the voice curve.
import React from 'react';

export type Emotion = 'neutral' | 'happy' | 'sad' | 'shock' | 'angry' | 'smug' | 'scared';

export type BennyProps = {
  t: number; // seconds (for blink, idle)
  x: number; y: number; scale?: number; rot?: number; flip?: boolean;
  emotion?: Emotion;
  talk?: number; // 0..1 mouth open
  armL?: number; armR?: number; // degrees, 0 = hanging down, 90 = out sideways, 180 = straight up
  elbowL?: number; elbowR?: number;
  walk?: number; // walk phase in cycles (0 = standing)
  legSpread?: number; // degrees, for falling / jumping
  look?: [number, number]; // pupils offset -1..1
  glasses?: boolean; // gold sunglasses
  dirty?: number; // 0..1 dirt smudges
  shovel?: number | null; // shovel angle when holding, null = no shovel
  lit?: string; // optional rim light colour
  squash?: number; // body squash -0.2..0.2
  army?: boolean; // khaki uniform + slouch hat (generic 1930s soldier)
  hood?: string; hair?: string; // recolour for background characters
  stain?: boolean; // ketchup stain on the hoodie
};

const SKIN = '#F2B98C', SKIN_D = '#D9946A', HAIR = '#3A2418', HOOD = '#FF6B35', HOOD_D = '#D9481A', JEANS = '#2F5DA8', JEANS_D = '#1F4280', SHOE = '#F4F4F4', OUT = '#2A1A14';

const limb = (len: number, a: number) => [Math.sin((a * Math.PI) / 180) * len, Math.cos((a * Math.PI) / 180) * len];

const Arm: React.FC<{side: 1 | -1; a: number; e: number; shovel?: number | null; c?: string}> = ({side, a, e, shovel, c = HOOD}) => {
  const [ux, uy] = limb(75, a * side);
  const [lx, ly] = limb(70, (a + e) * side);
  const sx = 72 * side, sy = -282;
  const ex = sx + ux, ey = sy + uy, hx = ex + lx, hy = ey + ly;
  return (
    <g>
      <path d={`M${sx},${sy} L${ex},${ey} L${hx},${hy}`} stroke={OUT} strokeWidth={46} fill="none" strokeLinecap="round" strokeLinejoin="round" />
      <path d={`M${sx},${sy} L${ex},${ey} L${hx},${hy}`} stroke={c} strokeWidth={36} fill="none" strokeLinecap="round" strokeLinejoin="round" />
      {shovel != null && side === 1 && (
        <g transform={`translate(${hx},${hy}) rotate(${shovel})`}>
          <rect x={-7} y={-150} width={14} height={260} rx={6} fill="#8B5A2B" stroke={OUT} strokeWidth={5} />
          <path d="M-42,105 L42,105 L34,185 Q0,215 -34,185 Z" fill="#B8C2CC" stroke={OUT} strokeWidth={6} />
        </g>
      )}
      <circle cx={hx} cy={hy} r={24} fill={SKIN} stroke={OUT} strokeWidth={5} />
    </g>
  );
};

const Leg: React.FC<{side: 1 | -1; a: number; knee: number; c?: string}> = ({side, a, knee, c = JEANS}) => {
  const [ux, uy] = limb(70, a);
  const [lx, ly] = limb(68, a - knee);
  const hx = 34 * side, hy = -138;
  const kx = hx + ux, ky = hy + uy, fx = kx + lx, fy = ky + ly;
  return (
    <g>
      <path d={`M${hx},${hy} L${kx},${ky} L${fx},${fy}`} stroke={OUT} strokeWidth={50} fill="none" strokeLinecap="round" strokeLinejoin="round" />
      <path d={`M${hx},${hy} L${kx},${ky} L${fx},${fy}`} stroke={c} strokeWidth={40} fill="none" strokeLinecap="round" strokeLinejoin="round" />
      <ellipse cx={fx + 14} cy={fy + 8} rx={36} ry={20} fill={SHOE} stroke={OUT} strokeWidth={6} />
      <rect x={fx - 20} y={fy + 10} width={70} height={9} rx={4} fill="#E0473C" />
    </g>
  );
};

export const Benny: React.FC<BennyProps> = (p) => {
  const {t, x, y, scale = 1, rot = 0, flip = false, emotion = 'neutral', talk = 0, walk = 0, legSpread = 0, look = [0, 0],
    glasses = false, dirty = 0, shovel = null, lit, squash = 0, army = false, stain = false} = p;
  const hairC = p.hair ?? HAIR;
  const top = army ? '#8A8452' : p.hood ?? HOOD, topD = army ? '#6E6A3E' : p.hood ? 'rgba(0,0,0,0.18)' : HOOD_D, legs = army ? '#7A7446' : JEANS;
  const swing = walk ? Math.sin(walk * Math.PI * 2) : 0;
  const bob = walk ? Math.abs(Math.cos(walk * Math.PI * 2)) * -14 : Math.sin(t * 2.2) * 3;
  const armL = p.armL ?? (walk ? 15 - swing * 30 : 12);
  const armR = p.armR ?? (walk ? 15 + swing * 30 : 12);
  const elbowL = p.elbowL ?? (walk ? 20 : 10);
  const elbowR = p.elbowR ?? (walk ? 20 : 10);
  const legA = walk ? swing * 28 : legSpread;
  const blinkPhase = (t + 0.7) % 3.4;
  const blink = blinkPhase < 0.12 ? 0.1 : 1;
  const eyeOpen = emotion === 'shock' || emotion === 'scared' ? 1.25 : emotion === 'smug' ? 0.55 : emotion === 'sad' ? 0.8 : 1;
  const brow = {neutral: [0, 0], happy: [-8, 0], sad: [4, 16], shock: [-22, 0], angry: [6, -20], smug: [-2, -8], scared: [-16, 14]}[emotion];
  const mouthOpen = Math.min(1, talk) * 34;
  const smile = emotion === 'happy' || emotion === 'smug' ? 1 : emotion === 'sad' || emotion === 'scared' ? -1 : emotion === 'angry' ? -0.5 : 0.2;
  const sy = 1 + squash, sx = 1 - squash * 0.6;
  const hx = 0, hy = -415;
  return (
    <g transform={`translate(${x},${y}) rotate(${rot}) scale(${(flip ? -1 : 1) * scale * sx},${scale * sy})`}>
      <ellipse cx={0} cy={6} rx={110} ry={20} fill="rgba(0,0,0,0.22)" />
      <g transform={`translate(0,${bob})`}>
        <Leg c={legs} side={-1} a={legA} knee={walk ? Math.max(0, -swing) * 35 : legSpread ? 20 : 0} />
        <Leg c={legs} side={1} a={walk ? -legA : -legSpread} knee={walk ? Math.max(0, swing) * 35 : legSpread ? -20 : 0} />
        <Arm c={top} side={-1} a={armL} e={elbowL} />
        {/* torso (hoodie) */}
        <path d="M-82,-300 Q-96,-210 -78,-128 L78,-128 Q96,-210 82,-300 Q0,-330 -82,-300 Z" fill={top} stroke={OUT} strokeWidth={7} />
        <path d="M-78,-150 L78,-150 L78,-128 L-78,-128 Z" fill={topD} />
        <path d="M-40,-215 L40,-215 L46,-168 L-46,-168 Z" fill={topD} opacity={0.6} />
        <path d="M-20,-300 L-14,-250 M20,-300 L14,-250" stroke={army ? topD : "#FFF"} strokeWidth={6} strokeLinecap="round" />
        {stain && <path d="M-30,-230 q20,-26 40,-6 q26,4 12,26 q10,24 -18,22 q-20,16 -30,-6 q-26,-6 -4,-36 Z" fill="#D62828" stroke="#8A1010" strokeWidth={3} />}
        {dirty > 0 && <g opacity={dirty} fill="#6B4A2E"><circle cx={-40} cy={-240} r={14} /><circle cx={30} cy={-180} r={10} /><circle cx={50} cy={-260} r={8} /></g>}
        {lit && <path d="M70,-295 Q92,-210 76,-130" stroke={lit} strokeWidth={10} fill="none" opacity={0.8} />}
        {/* neck + head */}
        <rect x={-22} y={-328} width={44} height={36} fill={SKIN_D} />
        <g transform={`translate(${hx},${hy})`}>
          <ellipse cx={-112} cy={10} rx={22} ry={30} fill={SKIN} stroke={OUT} strokeWidth={6} />
          <ellipse cx={112} cy={10} rx={22} ry={30} fill={SKIN} stroke={OUT} strokeWidth={6} />
          <path d="M-112,-20 Q-118,-118 0,-122 Q118,-118 112,-20 Q118,80 0,108 Q-118,80 -112,-20 Z" fill={SKIN} stroke={OUT} strokeWidth={7} />
          {dirty > 0 && <g opacity={dirty * 0.8} fill="#7A5535"><circle cx={-58} cy={52} r={11} /><circle cx={70} cy={-40} r={8} /></g>}
          {/* hair */}
          <path d="M-114,-18 Q-128,-104 -60,-128 Q-20,-160 30,-138 Q60,-162 92,-128 Q132,-100 114,-20 Q100,-70 62,-82 Q40,-56 6,-84 Q-30,-56 -60,-86 Q-96,-70 -114,-18 Z" fill={hairC} stroke={OUT} strokeWidth={6} />
          <path d="M10,-138 Q22,-176 50,-176 Q32,-160 34,-140" fill={hairC} stroke={OUT} strokeWidth={5} />
          {army && (
            <g>
              <ellipse cx={0} cy={-92} rx={190} ry={34} fill="#8A7A4A" stroke={OUT} strokeWidth={6} />
              <path d="M-110,-96 Q-100,-196 0,-200 Q100,-196 110,-96 Z" fill="#9A8A58" stroke={OUT} strokeWidth={6} />
              <rect x={-108} y={-120} width={216} height={22} fill="#5A4A2A" />
              <path d="M110,-92 Q190,-130 186,-200 Q150,-130 104,-118 Z" fill="#9A8A58" stroke={OUT} strokeWidth={5} />
            </g>
          )}
          {/* eyes */}
          {[-44, 44].map((ex) => (
            <g key={ex}>
              <ellipse cx={ex} cy={-4} rx={30} ry={36 * blink * eyeOpen} fill="#FFF" stroke={OUT} strokeWidth={5} />
              {blink > 0.5 && !glasses && (
                <g>
                  <circle cx={ex + look[0] * 10} cy={2 + look[1] * 10} r={emotion === 'shock' || emotion === 'scared' ? 11 : 15} fill="#3B2A20" />
                  <circle cx={ex + look[0] * 10} cy={2 + look[1] * 10} r={emotion === 'shock' || emotion === 'scared' ? 6 : 8} fill="#111" />
                  <circle cx={ex + look[0] * 10 + 6} cy={-5 + look[1] * 10} r={5} fill="#FFF" />
                </g>
              )}
              <path d={`M${ex + (ex < 0 ? -30 : 30)},${-56 + brow[0]} Q${ex},${-68 + brow[0] - brow[1] / 2} ${ex + (ex < 0 ? 30 : -30)},${-56 + brow[0] - brow[1]}`}
                stroke={HAIR} strokeWidth={13} fill="none" strokeLinecap="round" />
            </g>
          ))}
          {glasses && (
            <g>
              <path d="M-86,-28 L86,-28 L80,18 Q44,34 10,16 L0,-4 L-10,16 Q-44,34 -80,18 Z" fill="#1A1A1A" stroke="#E8B923" strokeWidth={6} />
              <path d="M-66,-16 L-40,-16" stroke="#FFF" strokeWidth={6} opacity={0.6} />
            </g>
          )}
          {/* nose */}
          <path d="M-4,10 Q16,30 -2,42" stroke={SKIN_D} strokeWidth={8} fill="none" strokeLinecap="round" />
          {/* mouth */}
          {mouthOpen > 3 ? (
            <g>
              <path d={`M-34,${62 - smile * 6} Q0,${62 + smile * 8} 34,${62 - smile * 6} Q22,${70 + mouthOpen} 0,${72 + mouthOpen} Q-22,${70 + mouthOpen} -34,${62 - smile * 6} Z`}
                fill="#5A1E1E" stroke={OUT} strokeWidth={6} />
              <ellipse cx={0} cy={66 + mouthOpen * 0.8} rx={14} ry={Math.min(10, mouthOpen * 0.35)} fill="#E86A6A" />
              <path d={`M-26,${63 - smile * 5} L26,${63 - smile * 5}`} stroke="#FFF" strokeWidth={8} opacity={mouthOpen > 12 ? 1 : 0} />
            </g>
          ) : emotion === 'shock' || emotion === 'scared' ? (
            <ellipse cx={0} cy={70} rx={16} ry={20} fill="#5A1E1E" stroke={OUT} strokeWidth={6} />
          ) : (
            <path d={`M-34,${66 - smile * 10} Q0,${66 + smile * 22} 34,${66 - smile * 10}`} stroke={OUT} strokeWidth={8} fill="none" strokeLinecap="round" />
          )}
          {(emotion === 'happy' || emotion === 'smug') && <g fill="#FF8A80" opacity={0.45}><ellipse cx={-74} cy={42} rx={20} ry={12} /><ellipse cx={74} cy={42} rx={20} ry={12} /></g>}
          {emotion === 'scared' && <path d="M92,-60 Q100,-40 92,-28 Q84,-40 92,-60 Z" fill="#7FC8FF" stroke={OUT} strokeWidth={3} />}
        </g>
        <Arm c={top} side={1} a={armR} e={elbowR} shovel={shovel} />
      </g>
    </g>
  );
};
