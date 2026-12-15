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
import sc from './v7_scenes.json';
import lipsJson from './lips.json';

const W = 720;
const H = 1280;
const XC = 0.12;

const SPR = (n: string) => staticFile(`assets7/${n}.png`);
const MOUTH_FRAC: Record<string, number> = {
  lika7: 0.124,
  nin7: 0.14,
  silver7: 0.12,
  orange7: 0.13,
};
const mouthFrac = (spr: string) =>
  MOUTH_FRAC[Object.keys(MOUTH_FRAC).find((k) => spr.startsWith(k)) ?? 'lika7'];

const FONT_CSS = `
@font-face { font-family: 'NunitoXB'; src: url('${staticFile('NunitoExtraBold.ttf')}') format('truetype'); }
@font-face { font-family: 'RubikB'; src: url('${staticFile('RubikBold.ttf')}') format('truetype'); }
`;

const clamp = (v: number, a: number, b: number) => Math.max(a, Math.min(b, v));
const easeOut = (p: number) => 1 - Math.pow(1 - clamp(p, 0, 1), 3);

type Slot = (typeof sc.slots)[number];
type Char = {spr: string; x: number; y: number; h: number; on: number; off: number};
type Counter = {x: number; y: number; val: string; on: number; off: number};
type Scene = (typeof sc.scenes)[number];

// ---- text measurement (canvas) for subtitle layout ----
let ctx: CanvasRenderingContext2D | null = null;
const measure = (text: string, px: number, fam: string) => {
  if (!ctx) {
    ctx = document.createElement('canvas').getContext('2d');
  }
  if (!ctx) return text.length * px * 0.55;
  ctx.font = `${px}px ${fam}`;
  return ctx.measureText(text).width;
};

const Sub: React.FC<{slot: Slot; t: number}> = ({slot, t}) => {
  const words = slot.text.split(' ');
  const n = words.length;
  const prog = (t - slot.t0) / Math.max(0.2, 0.82 * (slot.t1 - slot.t0));
  const k = prog >= 1 ? n : Math.max(1, Math.floor(prog * n) + 1);
  const px = slot.text.length < 30 ? 44 : 36;
  const fam = 'NunitoXB';
  const layout = useMemo(() => {
    const lines: string[][] = [];
    let cur: string[] = [];
    for (const w of words) {
      const trial = [...cur, w].join(' ');
      if (measure(trial, px, fam) > W - 80 && cur.length) {
        lines.push(cur);
        cur = [w];
      } else {
        cur.push(w);
      }
    }
    if (cur.length) lines.push(cur);
    return lines;
  }, [slot.text]);
  const y0 = 1188 - (layout.length - 1) * 58;
  let idx = 0;
  return (
    <AbsoluteFill>
      {layout.map((line, li) => {
        const widths = line.map((w) => measure(w, px, fam));
        const total = widths.reduce((a, b) => a + b, 0) + 14 * (line.length - 1);
        let x = (W - total) / 2;
        const els = line.map((wd, wi) => {
          const shown = idx < k;
          const el = shown ? (
            <div
              key={`${li}-${wi}`}
              style={{
                position: 'absolute',
                left: x,
                top: y0 + li * 58,
                fontFamily: fam,
                fontSize: px,
                color: '#FFD23F',
                textShadow:
                  '3px 3px 0 #1e0c12,-3px 3px 0 #1e0c12,3px -3px 0 #1e0c12,-3px -3px 0 #1e0c12,0 4px 0 #1e0c12,0 -4px 0 #1e0c12,4px 0 0 #1e0c12,-4px 0 0 #1e0c12',
                whiteSpace: 'pre',
              }}
            >
              {wd}
            </div>
          ) : null;
          x += widths[wi] + 14;
          idx += 1;
          return el;
        });
        return <React.Fragment key={li}>{els}</React.Fragment>;
      })}
    </AbsoluteFill>
  );
};

const CounterPill: React.FC<{c: Counter; t: number; dx: number; dy: number}> = ({c, t, dx, dy}) => {
  const pop = t >= c.on ? easeOut((t - c.on) / 0.22) : 0;
  if (t >= c.off || pop <= 0.01) return null;
  return (
    <div
      style={{
        position: 'absolute',
        left: c.x + dx * 0.6 - 64,
        top: c.y + dy * 0.6 - 29,
        width: 128,
        height: 58,
        transform: `scale(${pop})`,
        background: '#FF2E63',
        border: '3px solid #140a0e',
        borderRadius: 16,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        gap: 8,
        fontFamily: 'RubikB',
        fontSize: 38,
        color: '#fff',
      }}
    >
      <HeartSvg size={15} color="#fff" />
      {c.val}
    </div>
  );
};

const Lips: React.FC<{spr: string; x: number; y: number; h: number; t: number}> = ({
  spr,
  x,
  y,
  h,
  t,
}) => {
  const L = (lipsJson as Record<string, {rx: number; ry: number}>)[spr] ?? {
    rx: 0.235,
    ry: 0.145,
  };
  const flap = Math.abs(Math.sin(2 * Math.PI * 6 * t));
  const mw = h * 0.03;
  const mh = h * (0.004 + 0.013 * flap);
  return (
    <div
      style={{
        position: 'absolute',
        left: x + h * L.rx - mw,
        top: y + h * L.ry - mh,
        width: mw * 2,
        height: mh * 2,
        background: '#56201c',
        borderRadius: '50%',
      }}
    />
  );
};

const HeartSvg: React.FC<{size: number; color: string}> = ({size, color}) => (
  <svg width={size * 2} height={size * 2} viewBox="0 0 24 24" style={{display: 'block'}}>
    <path
      d="M12 21s-8-5.3-8-11a4.5 4.5 0 0 1 8-2.8A4.5 4.5 0 0 1 20 10c0 5.7-8 11-8 11z"
      fill={color}
    />
  </svg>
);

const Sprite: React.FC<{c: Char; t: number; dx: number; dy: number; speaking: Slot[]}> = ({
  c,
  t,
  dx,
  dy,
  speaking,
}) => {
  if (t < c.on || t >= c.off) return null;
  return (
    <>
      <img
        src={SPR(c.spr)}
        style={{
          position: 'absolute',
          left: c.x + dx,
          top: c.y + dy,
          height: c.h,
          width: 'auto',
        }}
      />
      {speaking
        .filter((s) => s.lips_sprite === c.spr && t >= s.t0 && t < s.t1)
        .map((s) => (
          <Lips key={s.i} spr={c.spr} x={c.x + dx} y={c.y + dy} h={c.h} t={t} />
        ))}
    </>
  );
};

const SceneView: React.FC<{scene: Scene; t: number}> = ({scene, t}) => {
  const dur = scene.e - scene.s;
  const p = (t - scene.s) / Math.max(0.1, dur);
  const dx = Math.sin(p * Math.PI) * 7;
  const dy = Math.cos(p * Math.PI * 0.7) * 5;
  const fx: string[] = (scene as unknown as {fx?: string[]}).fx ?? [];
  const speaking = sc.slots as Slot[];
  return (
    <AbsoluteFill>
      <img
        src={SPR(scene.bg)}
        style={{position: 'absolute', width: W, height: H, objectFit: 'cover'}}
      />
      {fx.includes('title') && t < 13.3 ? (
        <div
          style={{
            position: 'absolute',
            left: 22,
            top: 22,
            background: '#fff',
            border: '3px solid #1e0c12',
            borderRadius: 22,
            padding: '8px 22px',
            fontFamily: 'RubikB',
            fontSize: 30,
            color: '#1c0c12',
          }}
        >
          КТО О ТЕБЕ ДУМАЕТ?
        </div>
      ) : null}
      {fx.includes('crowd') ? (
        <>
          {[
            [60, 300],
            [175, 340],
            [300, 310],
            [430, 345],
            [555, 315],
            [655, 290],
          ].map(([cx, hgt], i) => (
            <React.Fragment key={i}>
              <div
                style={{
                  position: 'absolute',
                  left: cx - 42 + dx * 0.4,
                  top: H - hgt + dy * 0.4,
                  width: 84,
                  height: hgt,
                  background: '#181428',
                  borderRadius: 30,
                }}
              />
              <div
                style={{
                  position: 'absolute',
                  left: cx - 30 + dx * 0.4,
                  top: H - hgt - 52 + dy * 0.4,
                  width: 60,
                  height: 60,
                  background: '#181428',
                  borderRadius: '50%',
                }}
              />
            </React.Fragment>
          ))}
          {t >= 25.15
            ? [
                [60, 300],
                [175, 340],
                [300, 310],
                [430, 345],
                [555, 315],
              ].map(([cx, hgt], i) => (
                <CounterPill
                  key={`z${i}`}
                  c={{x: cx, y: H - hgt - 96, val: '0', on: 25.15, off: 999}}
                  t={t}
                  dx={0}
                  dy={0}
                />
              ))
            : null}
        </>
      ) : null}
      {fx.includes('clock') ? <Clock t={t} scene={scene} /> : null}
      {fx.includes('burst8') ? (
        <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0}}>
          {Array.from({length: 14}).map((_, a) => {
            const ang = (a / 14) * 2 * Math.PI + (t - scene.s) * 1.2;
            const r1 = 120;
            const r2 = 200 + 26 * Math.sin(t * 18);
            return (
              <line
                key={a}
                x1={360 + Math.sin(ang) * r1}
                y1={420 - Math.cos(ang) * r1}
                x2={360 + Math.sin(ang) * r2}
                y2={420 - Math.cos(ang) * r2}
                stroke="#fff"
                strokeWidth={9}
              />
            );
          })}
          <text
            x={360}
            y={420}
            textAnchor="middle"
            dominantBaseline="central"
            fontFamily="NunitoXB"
            fontSize={300}
            fill="#FFE86B"
            stroke="#1e0c12"
            strokeWidth={8}
            paintOrder="stroke"
          >
            8
          </text>
        </svg>
      ) : null}
      {(scene.chars ?? []).map((c, i) => (
        <Sprite key={i} c={c} t={t} dx={dx} dy={dy} speaking={speaking} />
      ))}
      {(scene.counters ?? []).map((c, i) => (
        <CounterPill key={i} c={c} t={t} dx={dx} dy={dy} />
      ))}
      {fx.includes('hearts') ? <Hearts t={t} scene={scene} /> : null}
      {fx.includes('drop') && t >= 25 ? (
        <AbsoluteFill
          style={{
            background: '#080610',
            opacity: Math.max(0, 0.42 - (t - 25) * 1.6),
          }}
        />
      ) : null}
      {fx.includes('endcard') ? <Endcard t={t} /> : null}
    </AbsoluteFill>
  );
};

const Clock: React.FC<{t: number; scene: Scene}> = ({t, scene}) => {
  const p = (t - scene.s) / Math.max(0.1, scene.e - scene.s);
  const minAng = p * 2 * 2 * Math.PI;
  const hrAng = minAng / 12 + Math.PI * 1.98;
  return (
    <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0}}>
      <circle cx={360} cy={470} r={190} fill="#160e22" stroke="#e8e2d2" strokeWidth={8} />
      {Array.from({length: 12}).map((_, a) => {
        const ang = (a / 12) * 2 * Math.PI;
        return (
          <line
            key={a}
            x1={360 + Math.sin(ang) * 168}
            y1={470 - Math.cos(ang) * 168}
            x2={360 + Math.sin(ang) * 142}
            y2={470 - Math.cos(ang) * 142}
            stroke="#e8e2d2"
            strokeWidth={7}
          />
        );
      })}
      <line
        x1={360}
        y1={470}
        x2={360 + Math.sin(hrAng) * 85.5}
        y2={470 - Math.cos(hrAng) * 85.5}
        stroke="#e8e2d2"
        strokeWidth={14}
      />
      <line
        x1={360}
        y1={470}
        x2={360 + Math.sin(minAng) * 136.8}
        y2={470 - Math.cos(minAng) * 136.8}
        stroke="#FFD23F"
        strokeWidth={9}
      />
      <circle cx={360} cy={470} r={14} fill="#FFD23F" />
    </svg>
  );
};

const Hearts: React.FC<{t: number; scene: Scene}> = ({t, scene}) => {
  const items = Array.from({length: 9}).map((_, i) => {
    const hx = 60 + ((i * 79 + ((i * 137) % 60)) % 620);
    const speed = 60 + ((i * 37) % 90);
    const hy = H - (((t - scene.s) * speed + i * 130) % (H + 120));
    const s = 16 + ((i * 13) % 22);
    return {hx, hy, s};
  });
  return (
    <>
      {items.map((it, i) => (
        <div
          key={i}
          style={{
            position: 'absolute',
            left: it.hx - it.s,
            top: it.hy - it.s,
          }}
        >
          <HeartSvg size={it.s} color="#FF6996" />
        </div>
      ))}
    </>
  );
};

const Endcard: React.FC<{t: number}> = ({t}) => {
  const pop = (at: number) => easeOut((t - at) / 0.28);
  const card = (
    x: number,
    grad: [string, string],
    letter: string,
    face: string,
    l1: string,
    l2: string,
    at: number,
  ) => {
    const s = pop(at);
    if (s <= 0) return null;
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
          border: '5px solid #fff',
          borderRadius: 28,
          overflow: 'visible',
          boxSizing: 'border-box',
        }}
      >
        {s > 0.85 ? (
          <>
            <img
              src={SPR(face)}
              style={{
                position: 'absolute',
                left: 22,
                top: 92,
                width: 244,
                height: 300,
                objectFit: 'cover',
                objectPosition: 'top center',
              }}
            />
            <div
              style={{
                position: 'absolute',
                left: 288 / 2 - 44,
                top: -22,
                width: 88,
                height: 88,
                background: '#FF2E63',
                border: '5px solid #fff',
                borderRadius: '50%',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                fontFamily: 'RubikB',
                fontSize: 44,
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
                bottom: 8,
                height: 160,
                background: '#140a1e',
              }}
            >
              <div
                style={{
                  textAlign: 'center',
                  marginTop: 18,
                  fontFamily: 'NunitoXB',
                  fontSize: 44,
                  color: '#fff',
                  whiteSpace: 'nowrap',
                }}
              >
                {l1}
              </div>
              <div
                style={{
                  textAlign: 'center',
                  marginTop: 8,
                  fontFamily: 'NunitoXB',
                  fontSize: 44,
                  color: '#FFE86B',
                  whiteSpace: 'nowrap',
                }}
              >
                {l2}
              </div>
            </div>
          </>
        ) : null}
      </div>
    );
  };
  const sCta = pop(35.7);
  return (
    <>
      {card(52, ['#FF96B4', '#F05082'], 'А', 'card_lika', 'ВЕРНУТЬ', 'ЛИКУ', 34.95)}
      {card(380, ['#9682DC', '#503CB0'], 'Б', 'card_silver', 'УЗНАТЬ,', 'ЗАЧЕМ ЕЙ ∞', 35.25)}
      {sCta > 0 ? (
        <div
          style={{
            position: 'absolute',
            left: 360 - (520 * sCta) / 2,
            top: 946,
            width: 520 * sCta,
            height: 92,
            background: '#FFD23F',
            border: '4px solid #1e0c12',
            borderRadius: 46,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            overflow: 'hidden',
            fontFamily: 'RubikB',
            fontSize: 44,
            color: '#1c0c12',
            whiteSpace: 'nowrap',
          }}
        >
          ПИШИ: А ИЛИ Б
        </div>
      ) : null}
    </>
  );
};

const findScene = (t: number) => {
  for (let i = 0; i < sc.scenes.length; i++) {
    const s = sc.scenes[i];
    if (t >= s.s && t < s.e + 1e-6) return i;
  }
  return sc.scenes.length - 1;
};

export const V7: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const [handle] = useState(() => delayRender('fonts'));
  useEffect(() => {
    document.fonts.ready.then(() => continueRender(handle));
  }, [handle]);

  const si = findScene(t);
  const scene = sc.scenes[si];
  let shake = 0;
  if (scene.fx?.includes('drop') && t >= 25 && t <= 25.35) {
    const k = (t - 25) / 0.35;
    shake = (1 - k) * 11;
  }
  const sdx = shake ? ((frame * 7919) % 100) / 100 * 2 * shake - shake : 0;
  const inXf = si > 0 && t - scene.s < XC;
  const xfA = inXf ? clamp((t - scene.s) / XC, 0, 1) : 1;

  return (
    <AbsoluteFill style={{background: '#000'}}>
      <style>{FONT_CSS}</style>
      <Audio src={staticFile('audio8.wav')} />
      <AbsoluteFill style={{transform: `translateX(${sdx}px)`}}>
        <SceneView scene={scene} t={t} />
        {inXf ? (
          <AbsoluteFill style={{opacity: 1 - xfA}}>
            <SceneView scene={sc.scenes[si - 1]} t={t} />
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
            color: 'rgba(255,255,255,0.62)',
          }}
        >
          [Nin]
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
