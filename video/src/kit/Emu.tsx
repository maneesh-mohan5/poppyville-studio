// Original cartoon emu: shaggy body, long neck, run cycle, head bob, blink.
import React from 'react';

export const Emu: React.FC<{t: number; x: number; y: number; scale?: number; run?: number; flip?: boolean; peck?: number; look?: number; tank?: boolean}> = ({
  t, x, y, scale = 1, run = 0, flip = false, peck = 0, look = 0, tank = false}) => {
  const ph = run * Math.PI * 2;
  const legA = run ? Math.sin(ph) * 38 : 0;
  const bob = run ? Math.abs(Math.sin(ph)) * -16 : Math.sin(t * 2) * 3;
  const headDip = peck * 150;
  const blink = (t * 0.9 + x * 0.001) % 2.7 < 0.1;
  const leg = (a: number, dx: number) => {
    const r = (a * Math.PI) / 180;
    const kx = dx + Math.sin(r) * 70, ky = -150 + Math.cos(r) * 70;
    const fx = kx - Math.sin(r * 0.5) * 70, fy = ky + 75;
    return (
      <g key={dx}>
        <path d={`M${dx},-170 L${kx},${ky} L${fx},${fy}`} stroke="#3A2C22" strokeWidth={16} fill="none" strokeLinecap="round" strokeLinejoin="round" />
        <path d={`M${fx},${fy} l34,4 M${fx},${fy} l22,-14 M${fx},${fy} l-16,8`} stroke="#3A2C22" strokeWidth={9} strokeLinecap="round" />
      </g>
    );
  };
  return (
    <g transform={`translate(${x},${y}) scale(${(flip ? -1 : 1) * scale},${scale})`}>
      <ellipse cx={0} cy={6} rx={110} ry={16} fill="rgba(0,0,0,0.22)" />
      <g transform={`translate(0,${bob})`}>
        {leg(legA, -24)}
        {leg(-legA, 24)}
        {tank && (
          <g>
            <rect x={-150} y={-190} width={300} height={70} rx={35} fill="#556B2F" stroke="#222" strokeWidth={7} />
            {[-110, -55, 0, 55, 110].map((cx) => <circle key={cx} cx={cx} cy={-155} r={22} fill="#333" stroke="#111" strokeWidth={4} />)}
          </g>
        )}
        {/* shaggy body */}
        <path d="M-130,-250 Q-150,-340 -40,-360 Q60,-380 120,-310 Q150,-260 120,-210 L105,-190 L90,-210 L72,-182 L55,-206 L36,-176 L18,-204 L0,-174 L-20,-204 L-40,-178 L-58,-206 L-80,-182 L-96,-210 L-118,-190 Z"
          fill={tank ? '#6B7F3A' : '#6E5A48'} stroke="#2A2018" strokeWidth={7} />
        <path d="M-90,-320 Q-20,-350 60,-320" stroke={tank ? '#8AA050' : '#8C7560'} strokeWidth={14} fill="none" strokeLinecap="round" />
        {tank && <rect x={-60} y={-400} width={120} height={50} rx={10} fill="#556B2F" stroke="#222" strokeWidth={6} />}
        {tank && <rect x={50} y={-390} width={130} height={22} rx={8} fill="#445522" stroke="#222" strokeWidth={5} />}
        {/* neck + head */}
        <g transform={`translate(95,-320) rotate(${headDip * 0.4 + look * 10})`}>
          <path d={`M0,0 Q30,-120 10,-${230 - headDip * 0.3}`} stroke="#2A2018" strokeWidth={46} fill="none" strokeLinecap="round" />
          <path d={`M0,0 Q30,-120 10,-${230 - headDip * 0.3}`} stroke="#7F9CB8" strokeWidth={34} fill="none" strokeLinecap="round" />
          <g transform={`translate(10,${-240 + headDip * 0.3})`}>
            <ellipse cx={0} cy={0} rx={46} ry={38} fill="#5C6E80" stroke="#2A2018" strokeWidth={6} />
            <path d="M30,-6 L92,8 L30,22 Z" fill="#3A2C22" stroke="#2A2018" strokeWidth={4} />
            <ellipse cx={8} cy={-8} rx={16} ry={blink ? 2 : 17} fill="#FFF" stroke="#2A2018" strokeWidth={4} />
            {!blink && <circle cx={12 + look * 4} cy={-6} r={9} fill="#D9480F" />}
            {!blink && <circle cx={13 + look * 4} cy={-6} r={4} fill="#111" />}
            <path d="M-30,-30 L-50,-56 M-14,-36 L-20,-64 M2,-38 L8,-62" stroke="#4A3C30" strokeWidth={7} strokeLinecap="round" />
          </g>
        </g>
      </g>
    </g>
  );
};
