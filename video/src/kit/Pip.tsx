// Pip: original tiny blob sidekick (mint green, antenna, two big eyes). Lives in Benny's brain and says the quiet part loud.
import React from 'react';
import type {Emotion} from './Benny';

export const Pip: React.FC<{t: number; x: number; y: number; scale?: number; talk?: number; emotion?: Emotion; armUp?: number; look?: [number, number]}> = ({
  t, x, y, scale = 1, talk = 0, emotion = 'happy', armUp = 0, look = [0, 0]}) => {
  const wob = Math.sin(t * 7) * 0.04;
  const blink = (t + 1.3) % 2.9 < 0.1 ? 0.1 : 1;
  const big = emotion === 'shock' || emotion === 'scared' ? 1.2 : 1;
  const m = Math.min(1, talk) * 30;
  return (
    <g transform={`translate(${x},${y}) scale(${scale * (1 + wob)},${scale * (1 - wob)})`}>
      <ellipse cx={0} cy={4} rx={90} ry={16} fill="rgba(0,0,0,0.2)" />
      <path d={`M0,-210 Q${8 + Math.sin(t * 5) * 12},-250 ${Math.sin(t * 5) * 18},-280`} stroke="#2B4A3A" strokeWidth={8} fill="none" strokeLinecap="round" />
      <circle cx={Math.sin(t * 5) * 18} cy={-284} r={16} fill="#FF5DA2" stroke="#2B4A3A" strokeWidth={5} />
      <path d="M-100,-20 Q-110,-200 0,-210 Q110,-200 100,-20 Q90,6 0,6 Q-90,6 -100,-20 Z" fill="#6EE7B7" stroke="#2B4A3A" strokeWidth={8} />
      <path d="M-60,-170 Q-30,-195 10,-190" stroke="#B8F5DA" strokeWidth={12} fill="none" strokeLinecap="round" />
      {[-38, 38].map((ex) => (
        <g key={ex}>
          <ellipse cx={ex} cy={-115} rx={30 * big} ry={36 * blink * big} fill="#FFF" stroke="#2B4A3A" strokeWidth={6} />
          {blink > 0.5 && <circle cx={ex + look[0] * 10} cy={-110 + look[1] * 10} r={15} fill="#1B1B1B" />}
          {blink > 0.5 && <circle cx={ex + look[0] * 10 + 6} cy={-117 + look[1] * 10} r={5} fill="#FFF" />}
        </g>
      ))}
      {m > 3 ? (
        <path d={`M-28,-58 Q0,-50 28,-58 Q18,${-50 + m} 0,${-48 + m} Q-18,${-50 + m} -28,-58 Z`} fill="#6B1F3A" stroke="#2B4A3A" strokeWidth={5} />
      ) : (
        <path d="M-26,-60 Q0,-38 26,-60" stroke="#2B4A3A" strokeWidth={7} fill="none" strokeLinecap="round" />
      )}
      <path d={`M-96,-70 Q-140,${-80 - armUp * 90} -150,${-60 - armUp * 120}`} stroke="#2B4A3A" strokeWidth={22} fill="none" strokeLinecap="round" />
      <path d={`M-96,-70 Q-140,${-80 - armUp * 90} -150,${-60 - armUp * 120}`} stroke="#6EE7B7" strokeWidth={12} fill="none" strokeLinecap="round" />
      <path d={`M96,-70 Q140,${-80 - armUp * 90} 150,${-60 - armUp * 120}`} stroke="#2B4A3A" strokeWidth={22} fill="none" strokeLinecap="round" />
      <path d={`M96,-70 Q140,${-80 - armUp * 90} 150,${-60 - armUp * 120}`} stroke="#6EE7B7" strokeWidth={12} fill="none" strokeLinecap="round" />
    </g>
  );
};
