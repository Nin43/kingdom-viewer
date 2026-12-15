import React, {useEffect, useMemo, useState} from 'react';
import {
  AbsoluteFill,
  Audio,
  continueRender,
  delayRender,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import sc from './v8_scenes.json';
import meta8 from './meta8.json';

const W = 720;
const H = 1280;
const XC = 0.12;
const MOUTH_D = '#5c2026';
const OUTLINE = '#181226';

const SPR = (n: string) => staticFile(`assets8/spr_${n}.png`);
const BG = (n: string) => staticFile(`assets8/${n}.jpg`);

const FONT_CSS = `
@font-face { font-family: 'NunitoXB'; src: url('${staticFile('NunitoExtraBold.ttf')}') format('truetype'); }
@font-face { font-family: 'RubikB'; src: url('${staticFile('RubikBold.ttf')}') format('truetype'); }
`;

const clamp = (v: number, a: number, b: number) => Math.max(a, Math.min(b, v));
const popScale = (t: number, at: number, dur = 0.24) =>
  t < at ? 0 : Math.pow(1 - (1 - clamp((t - at) / dur, 0, 1)), 3) * 1;

type Slot = (typeof sc.slots)[number];
type CharDef = {spr: string; x: number; y: number; h: number; on: number; off: number; bob?: number};
type CounterDef = {x: number; y: number; val: string; on: number; off: number; tick?: boolean};
type Scene = (typeof sc.scenes)[number] & {
  chars?: CharDef[];
  counters?: CounterDef[];
  fx?: string[];
};

const meta = meta8 as unknown as Record<
  string,
  {w: number; h: number; hx: number; hy: number; R: number; mouth_y: number; eye_y: number}
>;

const heartPath = (cx: number, cy: number, s: number) => {
  const pts: string[] = [];
  for (let i = 0; i < 24; i++) {
    const a = (i / 24) * 2 * Math.PI;
    const x = 16 * Math.pow(Math.sin(a), 3);
    const y = -(13 * Math.cos(a) - 5 * Math.cos(2 * a) - 2 * Math.cos(3 * a) - Math.cos(4 * a));
    pts.push(`${cx + (x * s) / 16},${cy + (y * s) / 16}`);
  }
  return pts.join(' ');
};

const Counter: React.FC<{c: CounterDef; t: number}> = ({c, t}) => {
  const s = popScale(t, c.on);
  if (t >= c.off || s <= 0.02) return null;
  const wob = c.tick ? Math.sin((t - c.on) * 12) * 3 * Math.min(1, t - c.on) : 0;
  return (
    <div
      style={{
        position: 'absolute',
        left: c.x - 75,
        top: c.y - 33 + wob,
        width: 150,
        height: 66,
        transform: `scale(${s})`,
        background: '#FF2E63',
        border: `5px solid ${OUTLINE}`,
        borderRadius: 18,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        gap: 8,
        fontFamily: 'RubikB',
        fontSize: 40,
        color: '#fff',
      }}
    >
      <svg width={30} height={30} viewBox="0 0 32 32">
        <polygon points={heartPath(16, 16, 26)} fill="#fff" />
      </svg>
      {c.val}
    </div>
  );
};

const Mouth: React.FC<{hx: number; hy: number; R: number; t: number}> = ({hx, hy, R, t}) => {
  const cycle = ['closed', 'half', 'smile', 'half'];
  const state = cycle[Math.floor(t * 7) % 4];
  const my = hy + 0.58 * R;
  if (state === 'closed') {
    return (
      <div
        style={{
          position: 'absolute',
          left: hx - 0.15 * R,
          top: my - 0.035 * R,
          width: 0.3 * R,
          height: 0.07 * R,
          background: MOUTH_D,
          borderRadius: 0.035 * R,
        }}
      />
    );
  }
  if (state === 'half') {
    return (
      <div
        style={{
          position: 'absolute',
          left: hx - 0.13 * R,
          top: my - 0.04 * R,
          width: 0.26 * R,
          height: 0.12 * R,
          background: MOUTH_D,
          borderRadius: '50%',
        }}
      />
    );
  }
  return (
    <>
      <div
        style={{
          position: 'absolute',
          left: hx - 0.19 * R,
          top: my - 0.1 * R,
          width: 0.38 * R,
          height: 0.25 * R,
          background: MOUTH_D,
          borderRadius: '50%',
        }}
      />
      <div
        style={{
          position: 'absolute',
          left: hx - 0.15 * R,
          top: my - 0.1 * R,
          width: 0.3 * R,
          height: 0.065 * R,
          background: '#fff',
          borderRadius: 4,
        }}
      />
      <div
        style={{
          position: 'absolute',
          left: hx - 0.09 * R,
          top: my + 0.04 * R,
          width: 0.18 * R,
          height: 0.11 * R,
          background: '#fa7c82',
          borderRadius: '50%',
        }}
      />
    </>
  );
};

const Blink: React.FC<{hx: number; eyeY: number; R: number}> = ({hx, eyeY, R}) => (
  <svg width={2 * (hx + R)} height={H} style={{position: 'absolute', left: 0, top: 0}}>
    {[-1, 1].map((sgn) => (
      <path
        key={sgn}
        d={`M ${hx + sgn * 0.45 * R - 0.38 * R} ${eyeY} A ${0.38 * R} ${0.44 * R} 0 0 1 ${
          hx + sgn * 0.45 * R + 0.38 * R
        } ${eyeY}`}
        stroke={OUTLINE}
        strokeWidth={0.1 * R}
        fill="none"
      />
    ))}
  </svg>
);

const lipsCharAt = (t: number) => {
  for (const slot of sc.slots as Slot[]) {
    if ((slot as unknown as {lips?: string}).lips && t >= slot.t0 && t < slot.t1) {
      return (slot as unknown as {lips?: string}).lips;
    }
  }
  return null;
};

const blinkActive = (name: string, t: number) => {
  const phase = ((name.split('').reduce((a, c) => a + c.charCodeAt(0), 0) % 100) / 100) * 3.1;
  return ((t + phase) % 3.4) < 0.13;
};

const CharView: React.FC<{c: CharDef; t: number; lips: string | null}> = ({c, t, lips}) => {
  if (t < c.on || t >= c.off) return null;
  const bob = Math.sin((2 * Math.PI * t) / 1.15 + (c.bob ?? 0)) * 5;
  const ent = popScale(t, c.on, 0.26);
  const dyExtra = (1 - ent) * 40;
  const m = meta[c.spr];
  const k = c.h / m.h;
  const hx = c.x + m.hx * k;
  const hy = c.y + bob + dyExtra + m.hy * k;
  const R = m.R * k;
  const speaking = lips !== null && c.spr.startsWith(lips);
  return (
    <>
      <img
        src={SPR(c.spr)}
        style={{position: 'absolute', left: c.x, top: c.y + bob + dyExtra, height: c.h, width: 'auto'}}
      />
      {speaking ? <Mouth hx={hx} hy={hy} R={R} t={t} /> : null}
      {blinkActive(c.spr, t) ? <Blink hx={hx} eyeY={c.y + bob + dyExtra + m.eye_y * k} R={R} /> : null}
    </>
  );
};

const Sub: React.FC<{slot: Slot; t: number}> = ({slot, t}) => {
  const words = slot.text.toUpperCase().split(' ');
  const n = words.length;
  const prog = (t - slot.t0) / Math.max(0.2, 0.8 * (slot.t1 - slot.t0));
  const k = prog >= 1 ? n : Math.max(1, Math.floor(prog * n) + 1);
  const px = slot.text.length < 26 ? 54 : 44;
  const col = slot.who === 'n' ? '#ffffff' : '#FFD63F';
  return (
    <AbsoluteFill>
      <div
        style={{
          position: 'absolute',
          left: 30,
          right: 30,
          top: 930,
          display: 'flex',
          flexWrap: 'wrap',
          justifyContent: 'center',
          gap: '10px 16px',
          fontFamily: 'NunitoXB',
          fontSize: px,
          lineHeight: 1.12,
          color: col,
          textShadow:
            '3px 3px 0 #1a101e,-3px 3px 0 #1a101e,3px -3px 0 #1a101e,-3px -3px 0 #1a101e,0 4px 0 #1a101e,0 -4px 0 #1a101e,4px 0 0 #1a101e,-4px 0 0 #1a101e',
        }}
      >
        {words.map((wd, wi) => (
          <span key={wi} style={{visibility: wi < k ? 'visible' : 'hidden', whiteSpace: 'pre'}}>
            {wd}
          </span>
        ))}
      </div>
    </AbsoluteFill>
  );
};

const Crowd: React.FC<{t: number}> = ({t}) => {
  const crowd: Array<[string, number]> = [
    ['orange_stand_smile', 60],
    ['lika_stand_neutral', 170],
    ['nin_stand_neutral', 300],
    ['silver_stand_smile', 430],
    ['lika_stand_neutral', 555],
    ['orange_stand_smile', 660],
  ];
  const wob = t >= 25.15 ? Math.max(0, 1 - (t - 25.15) / 0.8) : 0;
  return (
    <>
      {crowd.map(([spr, cx], i) => {
        const bob = Math.sin((2 * Math.PI * t) / 1.2 + i) * 4;
        const h = 380 + (i % 3) * 22;
        return (
          <React.Fragment key={i}>
            <img
              src={SPR(spr)}
              style={{position: 'absolute', left: cx - 105, top: H - h + bob, height: h}}
            />
            {t >= 25.15 && i < 5 ? (
              <Counter
                c={{x: cx, y: H - h - 60, val: '0', on: 25.15, off: 999, tick: true}}
                t={t}
              />
            ) : null}
          </React.Fragment>
        );
      })}
    </>
  );
};

const Clock: React.FC<{t: number; scene: Scene}> = ({t, scene}) => {
  const q = (t - scene.s) / Math.max(0.1, scene.e - scene.s);
  const minAng = q * 2 * Math.PI * 1.05;
  const hrAng = minAng / 12 + Math.PI * 2 * 0.991;
  const cx = 360;
  const cy = 480;
  const r = 118;
  return (
    <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0}}>
      <line
        x1={cx}
        y1={cy}
        x2={cx + Math.sin(hrAng) * r * 0.5}
        y2={cy - Math.cos(hrAng) * r * 0.5}
        stroke={OUTLINE}
        strokeWidth={10}
      />
      <line
        x1={cx}
        y1={cy}
        x2={cx + Math.sin(minAng) * r * 0.78}
        y2={cy - Math.cos(minAng) * r * 0.78}
        stroke="#dc465a"
        strokeWidth={8}
      />
      <circle cx={cx} cy={cy} r={11} fill={OUTLINE} />
    </svg>
  );
};

const Burst8: React.FC<{t: number; scene: Scene}> = ({t, scene}) => {
  const tt = t - scene.s;
  return (
    <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0}}>
      {Array.from({length: 16}).map((_, a) => {
        const ang = (a / 16) * 2 * Math.PI + tt * 1.6;
        const r1 = 130;
        const r2 = 230 + 30 * Math.sin(t * 20);
        return (
          <line
            key={a}
            x1={360 + Math.sin(ang) * r1}
            y1={350 - Math.cos(ang) * r1}
            x2={360 + Math.sin(ang) * r2}
            y2={350 - Math.cos(ang) * r2}
            stroke="#fff"
            strokeWidth={10}
          />
        );
      })}
      <text
        x={360}
        y={350}
        textAnchor="middle"
        dominantBaseline="central"
        fontFamily="NunitoXB"
        fontSize={330}
        fill="#FFE86B"
        stroke={OUTLINE}
        strokeWidth={9}
        paintOrder="stroke"
      >
        8
      </text>
    </svg>
  );
};

const Popcorn: React.FC = () => (
  <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0}}>
    {[195, 470].map((bx) => (
      <g key={bx}>
        <polygon points={`${bx - 55},950 ${bx + 55},950 ${bx + 42},1110 ${bx - 42},1110`} fill="#e63c46" stroke={OUTLINE} strokeWidth={6} />
        {[0, 1, 2, 3, 4].map((i) => (
          <line key={i} x1={bx - 44 + i * 22} y1={955} x2={bx - 38 + i * 22} y2={1105} stroke="#fff" strokeWidth={10} />
        ))}
        {[0, 1, 2, 3, 4, 5].map((i) => (
          <ellipse key={i} cx={bx - 37 + i * 18} cy={935 + (i % 2) * 12} rx={13} ry={13} fill="#ffdc82" stroke={OUTLINE} strokeWidth={4} />
        ))}
      </g>
    ))}
  </svg>
);

const Endcard: React.FC<{t: number}> = ({t}) => {
  const card = (
    x: number,
    face: string,
    letter: string,
    l1: string,
    l2: string,
    at: number,
    grad: [string, string],
  ) => {
    const s = popScale(t, at, 0.3);
    if (s <= 0.02) return null;
    return (
      <div
        style={{
          position: 'absolute',
          left: x,
          top: 300,
          width: 288,
          height: 560,
          transform: `scale(${s})`,
          background: `linear-gradient(180deg, ${grad[0]}, ${grad[1]})`,
          border: '6px solid #fff',
          borderRadius: 30,
          boxSizing: 'border-box',
        }}
      >
        {s > 0.8 ? (
          <>
            <img
              src={staticFile(`assets8/${face}`)}
              style={{position: 'absolute', left: 20, top: 100, width: 248, objectFit: 'contain'}}
            />
            <div
              style={{
                position: 'absolute',
                left: 288 / 2 - 46,
                top: -38,
                width: 92,
                height: 92,
                background: '#FF2E63',
                border: '6px solid #fff',
                borderRadius: '50%',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                fontFamily: 'RubikB',
                fontSize: 46,
                color: '#fff',
              }}
            >
              {letter}
            </div>
            <div
              style={{
                position: 'absolute',
                left: 8,
                right: 8,
                bottom: 6,
                height: 174,
                background: '#1a1022',
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                justifyContent: 'center',
                gap: 10,
                fontFamily: 'NunitoXB',
                fontSize: 46,
                lineHeight: 1.1,
                whiteSpace: 'nowrap',
              }}
            >
              <div style={{color: '#fff'}}>{l1}</div>
              <div style={{color: '#FFE86B'}}>{l2}</div>
            </div>
          </>
        ) : null}
      </div>
    );
  };
  const sCta = popScale(t, 35.7, 0.3);
  const pulse = 1 + 0.025 * Math.sin(2 * Math.PI * 1.4 * t);
  return (
    <>
      {card(52, 'card_lika8.png', 'А', 'ВЕРНУТЬ', 'ЛИКУ', 34.95, ['#FF96B4', '#F05082'])}
      {card(380, 'card_silver8.png', 'Б', 'УЗНАТЬ,', 'ЗАЧЕМ ЕЙ ∞', 35.25, ['#9682DC', '#503CB0'])}
      {sCta > 0.02 ? (
        <div
          style={{
            position: 'absolute',
            left: 360 - (520 * sCta * pulse) / 2,
            top: 946,
            width: 520 * sCta * pulse,
            height: 96,
            background: '#FFD23F',
            border: `5px solid ${OUTLINE}`,
            borderRadius: 48,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            overflow: 'hidden',
            fontFamily: 'RubikB',
            fontSize: 46,
            color: '#1c1022',
            whiteSpace: 'nowrap',
          }}
        >
          ПИШИ: А ИЛИ Б
        </div>
      ) : null}
    </>
  );
};

const FX: React.FC<{scene: Scene; t: number}> = ({scene, t}) => {
  const fx = scene.fx ?? [];
  const tt = t - scene.s;
  return (
    <>
      {fx.includes('hearts') ? (
        <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0}}>
          {Array.from({length: 10}).map((_, i) => {
            const hx = 50 + ((i * 71 + (i * 37) % 60) % 620);
            const speed = 70 + ((i * 41) % 100);
            const hy = H - (((t - scene.s) * speed + i * 123) % (H + 140));
            const s = 14 + ((i * 11) % 24);
            return <polygon key={i} points={heartPath(hx, hy, s)} fill="#FF6996" />;
          })}
        </svg>
      ) : null}
      {fx.includes('sparkle') ? (
        <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0}}>
          {Array.from({length: 8}).map((_, i) => {
            const sx = ((i * 97 + 31) % 660) + 30;
            const sy = ((i * 173 + 47) % 1140) + 30;
            const ph = (t * 2.2 + i * 0.7) % 2.0;
            const s = 6 + 10 * Math.abs(Math.sin((ph * Math.PI) / 2));
            const pts = [
              [sx, sy - s], [sx + s * 0.3, sy - s * 0.3], [sx + s, sy], [sx + s * 0.3, sy + s * 0.3],
              [sx, sy + s], [sx - s * 0.3, sy + s * 0.3], [sx - s, sy], [sx - s * 0.3, sy - s * 0.3],
            ]
              .map((p) => p.join(','))
              .join(' ');
            return <polygon key={i} points={pts} fill="#fff" />;
          })}
        </svg>
      ) : null}
      {fx.includes('flash') && tt < 0.18 ? (
        <AbsoluteFill style={{background: '#fff', opacity: 0.55 * (1 - tt / 0.18)}} />
      ) : null}
      {fx.includes('drop') && t >= 25 ? (
        <AbsoluteFill style={{background: '#0a0818', opacity: Math.max(0, 0.5 - (t - 25) * 1.8)}} />
      ) : null}
    </>
  );
};

const SceneView: React.FC<{scene: Scene; t: number}> = ({scene, t}) => {
  const fx = scene.fx ?? [];
  const lips = lipsCharAt(t);
  let shake = 0;
  if (fx.includes('drop') && t >= 25 && t <= 25.4) shake = (1 - (t - 25) / 0.4) * 12;
  if (fx.includes('angry_shake')) shake = 3.5;
  const sdx = shake ? Math.sin(t * 157) * shake : 0;
  return (
    <AbsoluteFill>
      <img src={BG(scene.bg)} style={{position: 'absolute', width: W, height: H, objectFit: 'cover'}} />
      {fx.includes('title') && t < 13.3 ? (
        <div
          style={{
            position: 'absolute',
            left: 24,
            top: 24,
            background: '#fff',
            border: `5px solid ${OUTLINE}`,
            borderRadius: 24,
            padding: '10px 26px',
            fontFamily: 'RubikB',
            fontSize: 34,
            color: OUTLINE,
          }}
        >
          КТО О ТЕБЕ ДУМАЕТ?
        </div>
      ) : null}
      {fx.includes('crowd') ? <Crowd t={t} /> : null}
      {fx.includes('clock') ? <Clock t={t} scene={scene} /> : null}
      {fx.includes('burst8') ? <Burst8 t={t} scene={scene} /> : null}
      {fx.includes('popcorn') ? <Popcorn /> : null}
      <AbsoluteFill style={{transform: `translateX(${sdx}px)`}}>
        {(scene.chars ?? []).map((c, i) => (
          <CharView key={i} c={c} t={t} lips={lips} />
        ))}
      </AbsoluteFill>
      {(scene.counters ?? []).map((c, i) => (
        <Counter key={i} c={c} t={t} />
      ))}
      <FX scene={scene} t={t} />
      {fx.includes('endcard') ? <Endcard t={t} /> : null}
    </AbsoluteFill>
  );
};

const findScene = (t: number) => {
  for (let i = 0; i < sc.scenes.length; i++) {
    const s = sc.scenes[i];
    if (t >= s.s && t < s.e + 1e-6) return i;
  }
  return sc.scenes.length - 1;
};

export const V8: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const [handle] = useState(() => delayRender('fonts'));
  useEffect(() => {
    document.fonts.ready.then(() => continueRender(handle));
  }, [handle]);

  const si = findScene(t);
  const scene = sc.scenes[si] as Scene;
  const ent = clamp((t - scene.s) / 0.22, 0, 1);
  const zoom = 1 + 0.05 * (1 - ent) + 0.045 * ((t - scene.s) / Math.max(0.1, scene.e - scene.s));
  const inXf = si > 0 && t - scene.s < XC;
  const xfA = inXf ? clamp((t - scene.s) / XC, 0, 1) : 1;

  return (
    <AbsoluteFill style={{background: '#000'}}>
      <style>{FONT_CSS}</style>
      <Audio src={staticFile('audio9.wav')} />
      <AbsoluteFill style={{transform: `scale(${zoom})`}}>
        <SceneView scene={scene} t={t} />
        {inXf ? (
          <AbsoluteFill style={{opacity: 1 - xfA}}>
            <SceneView scene={sc.scenes[si - 1] as Scene} t={t} />
          </AbsoluteFill>
        ) : null}
        {sc.slots
          .filter((s) => t >= s.t0 && t < s.t1)
          .map((s) => (
            <Sub key={s.i} slot={s} t={t} />
          ))}
        <div
          style={{
            position: 'absolute',
            right: 14,
            bottom: 12,
            fontFamily: 'RubikB',
            fontSize: 26,
            color: 'rgba(255,255,255,0.75)',
          }}
        >
          [Nin]
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
