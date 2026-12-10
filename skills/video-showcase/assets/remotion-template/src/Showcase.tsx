import React from "react";
import {AbsoluteFill, Easing, Img, interpolate, random, Sequence, spring, staticFile, useCurrentFrame, useVideoConfig} from "remotion";
import {Audio} from "@remotion/media";

// Starting point: a video built from a JSON script. It gives a quick first cut; after
// that, edit this file so each project gets its own identity (background motif,
// transition, scenes built around its own features).

export type Brand = {
  name: string; url: string; font?: string;
  bg: string; bg2: string; text: string; accent: string; accent2: string; accentInk: string;
};
type Base = {duration: number; label?: string; title: string; text?: string};
export type Scene = Base & {
  type: "window" | "mosaic" | "phones";
  shots: string[];
  chips?: string[];
  // zoom towards a point of the screenshot (coordinates on a 1920x1080 frame)
  zoom?: {to: number; x: number; y: number};
  // cursor: [frame, x, y] in the same coordinates; clicks: frames
  cursor?: [number, number, number][];
  clicks?: number[];
};
export type Script = {
  folder: string; music?: string; fps: number; brand: Brand;
  intro: Base;
  scenes: Scene[];
  outro: Base;
};

export const totalFrames = (s: Script) =>
  s.intro.duration + s.scenes.reduce((a, e) => a + e.duration, 0) + s.outro.duration;

const Ctx = React.createContext<Script | null>(null);
const useScript = () => React.useContext(Ctx)!;
const useSrc = () => {
  const {folder} = useScript();
  return (n: string) => staticFile(`${folder}/${n}`);
};
const fontOf = (b: Brand) => b.font ?? "'Segoe UI', system-ui, sans-serif";

const smooth = Easing.bezier(0.16, 1, 0.3, 1);
const swing = Easing.bezier(0.7, 0, 0.3, 1);
const tw = (f: number, a: number, b: number, from: number, to: number, e = smooth) =>
  interpolate(f, [a, b], [from, to], {easing: e, extrapolateLeft: "clamp", extrapolateRight: "clamp"});
const useSpringIn = (delay: number, damping = 13) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  return spring({frame: f - delay, fps, config: {damping, mass: 0.55, stiffness: 170}});
};

const Background = () => {
  const f = useCurrentFrame();
  const {brand} = useScript();
  return (
    <AbsoluteFill style={{background: `linear-gradient(135deg, ${brand.bg}, ${brand.bg2})`, overflow: "hidden"}}>
      <AbsoluteFill style={{backgroundImage: "radial-gradient(rgba(255,255,255,.12) 3px, transparent 3px)", backgroundSize: "54px 54px", backgroundPosition: `${f * 1.4}px ${f * 0.8}px`}} />
      {new Array(18).fill(0).map((_, i) => {
        const s = 10 + random(`s${i}`) * 26;
        const y = (((random(`y${i}`) * 1200 - f * (3 + random(`v${i}`) * 5)) % 1200) + 1200) % 1200 - 60;
        return <div key={i} style={{position: "absolute", left: random(`x${i}`) * 1900, top: y, width: s, height: s, borderRadius: i % 2 ? s : 6, background: i % 3 ? brand.accent : brand.accent2, opacity: 0.35, rotate: `${f * 4 + i * 30}deg`}} />;
      })}
    </AbsoluteFill>
  );
};

const Title: React.FC<{text: string; delay?: number; size: number; center?: boolean}> = ({text, delay = 0, size, center}) => {
  const f = useCurrentFrame();
  const {brand} = useScript();
  return (
    <div style={{fontFamily: fontOf(brand), fontWeight: 800, fontSize: size, lineHeight: 1.1, letterSpacing: -size * 0.015, color: brand.text, display: "flex", flexWrap: "wrap", columnGap: size * 0.25, justifyContent: center ? "center" : "flex-start", textShadow: "0 10px 30px rgba(0,0,0,.25)"}}>
      {text.split(" ").map((w, i) => (
        <span key={i} style={{display: "inline-block", overflow: "hidden", paddingBottom: size * 0.12, marginBottom: -size * 0.08}}>
          <span style={{display: "inline-block", translate: `0px ${tw(f, delay + i * 2, delay + i * 2 + 12, 118, 0)}%`}}>{w}</span>
        </span>
      ))}
    </div>
  );
};

const Pill: React.FC<{children: React.ReactNode; delay: number; inverted?: boolean; size?: number}> = ({children, delay, inverted, size = 28}) => {
  const s = useSpringIn(delay, 11);
  const {brand} = useScript();
  return (
    <div style={{fontFamily: fontOf(brand), fontWeight: 800, fontSize: size, background: inverted ? brand.text : brand.accent, color: inverted ? brand.bg2 : brand.accentInk, borderRadius: 999, padding: `${size * 0.45}px ${size}px`, width: "fit-content", whiteSpace: "nowrap", scale: String(s), opacity: Math.min(1, s * 1.6), boxShadow: "0 16px 36px rgba(0,0,0,.3)"}}>
      {children}
    </div>
  );
};

const Paragraph: React.FC<{text: string; delay: number; size?: number; center?: boolean}> = ({text, delay, size = 32, center}) => {
  const f = useCurrentFrame();
  const {brand} = useScript();
  return <div style={{fontFamily: fontOf(brand), fontWeight: 600, fontSize: size, lineHeight: 1.45, color: brand.text, textAlign: center ? "center" : "left", opacity: tw(f, delay, delay + 10, 0, 0.92), translate: `0px ${tw(f, delay, delay + 14, 26, 0)}px`}}>{text}</div>;
};

const Cursor: React.FC<{points: [number, number, number][]; clicks: number[]}> = ({points, clicks}) => {
  const f = useCurrentFrame();
  const {brand} = useScript();
  const axis = (k: 1 | 2) =>
    points.length > 1
      ? interpolate(f, points.map((p) => p[0]), points.map((p) => p[k]), {easing: swing, extrapolateLeft: "clamp", extrapolateRight: "clamp"})
      : points[0][k];
  const last = [...clicks].reverse().find((c) => f >= c);
  const d = last === undefined ? 99 : f - last;
  return (
    <div style={{position: "absolute", left: axis(1), top: axis(2), zIndex: 9}}>
      {d < 14 ? <div style={{position: "absolute", left: -60, top: -60, width: 120, height: 120, borderRadius: 99, border: `8px solid ${brand.accent}`, scale: String(tw(d, 0, 14, 0.2, 1.5)), opacity: tw(d, 5, 14, 1, 0)}} /> : null}
      <svg width="52" height="62" viewBox="0 0 26 31" style={{scale: d < 5 ? "0.8" : "1", transformOrigin: "0 0", filter: "drop-shadow(0 5px 8px rgba(0,0,0,.35))"}}>
        <path d="M2 2 L2 25 L8 19.5 L12 29 L17 27 L13 18 L22 18 Z" fill="#fff" stroke="#111" strokeWidth="2.2" strokeLinejoin="round" />
      </svg>
    </div>
  );
};

// 3D browser window: shows the screenshots in sequence, with zoom and cursor
const BrowserWindow: React.FC<{scene: Scene; w: number}> = ({scene, w}) => {
  const f = useCurrentFrame();
  const {brand} = useScript();
  const src = useSrc();
  const inner = w - 12;
  const k = inner / 1920;
  const slot = scene.duration / scene.shots.length;
  const zoom = scene.zoom ? tw(f, scene.duration * 0.25, scene.duration * 0.8, 1, scene.zoom.to, swing) : tw(f, 0, scene.duration, 1, 1.05, Easing.linear);
  const target = scene.zoom ?? {x: 960, y: 540};
  const progress = scene.zoom ? tw(f, scene.duration * 0.25, scene.duration * 0.8, 0, 1, swing) : 0;
  // the center is clamped so the zoom never shows anything outside the screenshot
  const cx = Math.min(1920 - 960 / zoom, Math.max(960 / zoom, 960 + (target.x - 960) * progress));
  const cy = Math.min(1080 - 540 / zoom, Math.max(540 / zoom, 540 + (target.y - 540) * progress));
  return (
    <div style={{width: w, borderRadius: 26, overflow: "hidden", border: "6px solid #fff", background: "#fff", boxShadow: `0 60px 110px rgba(0,0,0,.5), 0 0 90px ${brand.accent}55`}}>
      <div style={{height: 44, display: "flex", alignItems: "center", gap: 10, paddingLeft: 18}}>
        {[brand.accent, brand.accent2, "#cbd5e1"].map((c, i) => <div key={i} style={{width: 14, height: 14, borderRadius: 14, background: c}} />)}
        <div style={{fontFamily: fontOf(brand), fontSize: 18, fontWeight: 700, color: "#1f2937", marginLeft: 18}}>{brand.url}</div>
      </div>
      <div style={{width: inner, height: inner * 0.5625, overflow: "hidden", position: "relative"}}>
        <div style={{position: "absolute", width: 1920, height: 1080, transformOrigin: "0 0", transform: `scale(${k * zoom}) translate(${960 / zoom - cx}px, ${540 / zoom - cy}px)`}}>
          {scene.shots.map((c, i) => (
            <Img key={c} src={src(c)} style={{position: "absolute", width: 1920, height: 1080, objectFit: "cover", translate: i === 0 ? "0px 0px" : `0px ${tw(f, i * slot - 6, i * slot + 8, 1080, 0, swing)}px`}} />
          ))}
          {scene.cursor ? <Cursor points={scene.cursor} clicks={scene.clicks ?? []} /> : null}
        </div>
      </div>
    </div>
  );
};

const Texts: React.FC<{scene: Scene; center?: boolean; size?: number}> = ({scene, center, size = 74}) => (
  <div style={{display: "flex", flexDirection: "column", gap: 28, alignItems: center ? "center" : "flex-start"}}>
    {scene.label ? <Pill delay={3} size={25}>{scene.label}</Pill> : null}
    <Title delay={7} size={size} text={scene.title} center={center} />
    {scene.text ? <Paragraph delay={18} text={scene.text} center={center} /> : null}
    {scene.chips ? (
      <div style={{display: "flex", flexWrap: "wrap", gap: 16, justifyContent: center ? "center" : "flex-start"}}>
        {scene.chips.map((c, i) => <Pill key={c} delay={28 + i * 5} inverted size={26}>{c}</Pill>)}
      </div>
    ) : null}
  </div>
);

const WindowScene: React.FC<{scene: Scene; left: boolean}> = ({scene, left}) => {
  const f = useCurrentFrame();
  const s = useSpringIn(1, 16);
  const dir = left ? 1 : -1;
  return (
    <AbsoluteFill>
      <Background />
      <AbsoluteFill style={{perspective: 2300}}>
        <div style={{position: "absolute", top: 180, left: left ? 665 : 65, translate: `${(1 - s) * 1200 * dir}px ${Math.sin(f / 14) * 7}px`, transform: `rotateY(${dir * tw(f, 0, scene.duration, -18, -4, swing)}deg) rotateX(${tw(f, 0, scene.duration, 7, 2, swing)}deg)`}}>
          <BrowserWindow scene={scene} w={1180} />
        </div>
      </AbsoluteFill>
      <div style={{position: "absolute", top: 260, left: left ? 70 : 1325, width: 540}}>
        <Texts scene={scene} />
      </div>
    </AbsoluteFill>
  );
};

const MosaicScene: React.FC<{scene: Scene}> = ({scene}) => {
  const f = useCurrentFrame();
  const src = useSrc();
  return (
    <AbsoluteFill>
      <Background />
      <AbsoluteFill style={{perspective: 1800}}>
        <div style={{position: "absolute", left: -240, top: -380, width: 2400, display: "flex", gap: 34, transform: `rotateX(28deg) rotateZ(-12deg) scale(${tw(f, 0, scene.duration, 1.15, 1.02, swing)})`}}>
          {[0, 1, 2, 3].map((col) => (
            <div key={col} style={{width: 570, display: "flex", flexDirection: "column", gap: 34, translate: `0px ${col % 2 ? -900 + f * 7 : -f * 7 - col * 40}px`}}>
              {new Array(7).fill(0).map((_, r) => (
                <Img key={r} src={src(scene.shots[(col * 2 + r) % scene.shots.length])} style={{width: 570, height: 320, objectFit: "cover", borderRadius: 24, boxShadow: "0 24px 50px rgba(0,0,0,.4)"}} />
              ))}
            </div>
          ))}
        </div>
      </AbsoluteFill>
      <AbsoluteFill style={{background: "radial-gradient(ellipse at center, rgba(0,0,0,.82) 0%, rgba(0,0,0,.5) 50%, rgba(0,0,0,.1) 85%)"}} />
      <AbsoluteFill style={{alignItems: "center", justifyContent: "center", padding: "0 300px"}}>
        <Texts scene={scene} center size={96} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const Phone: React.FC<{name: string; i: number; n: number}> = ({name, i, n}) => {
  const f = useCurrentFrame();
  const s = useSpringIn(i * 4, 15);
  const src = useSrc();
  const turn = n > 1 ? 20 - (40 / (n - 1)) * i : -8;
  return (
    <div style={{width: 380, height: 812, flexShrink: 0, borderRadius: 54, border: "10px solid #111", overflow: "hidden", background: "#fff", boxShadow: "0 50px 90px rgba(0,0,0,.45)", transform: `translateY(${(1 - s) * 1100 + Math.sin((f + i * 20) / 12) * 14}px) rotateY(${turn}deg)`}}>
      <Img src={src(name)} style={{width: 360}} />
    </div>
  );
};

const PhonesScene: React.FC<{scene: Scene}> = ({scene}) => (
  <AbsoluteFill>
    <Background />
    <div style={{position: "absolute", left: 90, top: 330, width: 560}}><Texts scene={scene} /></div>
    <div style={{position: "absolute", left: 700, right: 40, top: 130, display: "flex", justifyContent: "center", gap: 30, perspective: 1800}}>
      {scene.shots.slice(0, 3).map((c, i, a) => <Phone key={c} name={c} i={i} n={a.length} />)}
    </div>
  </AbsoluteFill>
);

const Cover: React.FC<{b: Base; last?: boolean}> = ({b, last}) => {
  const f = useCurrentFrame();
  const {brand} = useScript();
  return (
    <AbsoluteFill>
      <Background />
      <AbsoluteFill style={{alignItems: "center", justifyContent: "center", gap: 34, padding: "0 200px", scale: String(1 + f * 0.0009)}}>
        {b.label ? <Pill delay={3}>{b.label}</Pill> : null}
        <Title delay={7} size={140} text={b.title} center />
        {b.text ? <Paragraph delay={18} text={b.text} size={44} center /> : null}
        {last ? <Pill delay={22} inverted size={40}>{brand.url}</Pill> : null}
      </AbsoluteFill>
      {last ? <AbsoluteFill style={{background: "#000", opacity: tw(f, b.duration - 8, b.duration, 0, 1)}} /> : null}
    </AbsoluteFill>
  );
};

// diagonal transition: covers the frame exactly at the cut
const Wipe = () => {
  const f = useCurrentFrame();
  const {brand} = useScript();
  return (
    <AbsoluteFill style={{overflow: "hidden"}}>
      {[{c: "#fff", d: 0}, {c: brand.accent, d: 2}].map(({c, d}, i) => (
        <div key={i} style={{position: "absolute", top: -60, height: 1200, width: 2500, background: c, transform: "skewX(-16deg)", left: interpolate(f - d, [0, 6, 7, 13], [2150, -260, -320, -2950], {easing: swing, extrapolateLeft: "clamp", extrapolateRight: "clamp"})}} />
      ))}
    </AbsoluteFill>
  );
};

export const Showcase: React.FC<Script> = (s) => {
  let at = s.intro.duration;
  const cuts = [at];
  return (
    <Ctx.Provider value={s}>
      <AbsoluteFill style={{background: s.brand.bg2}}>
        <Sequence name="intro" durationInFrames={s.intro.duration}><Cover b={s.intro} /></Sequence>
        {s.scenes.map((scene, i) => {
          const from = at;
          at += scene.duration;
          cuts.push(at);
          return (
            <Sequence key={i} name={scene.title} from={from} durationInFrames={scene.duration}>
              {scene.type === "mosaic" ? <MosaicScene scene={scene} /> : scene.type === "phones" ? <PhonesScene scene={scene} /> : <WindowScene scene={scene} left={i % 2 === 0} />}
            </Sequence>
          );
        })}
        <Sequence name="outro" from={at} durationInFrames={s.outro.duration}><Cover b={s.outro} last /></Sequence>
        {cuts.map((c) => <Sequence key={c} from={c - 7} durationInFrames={16}><Wipe /></Sequence>)}
        {s.music ? <Audio src={staticFile(`${s.folder}/${s.music}`)} /> : null}
      </AbsoluteFill>
    </Ctx.Provider>
  );
};
