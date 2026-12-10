import React from "react";
import {AbsoluteFill, Easing, Img, interpolate, random, Sequence, spring, staticFile, useCurrentFrame, useVideoConfig} from "remotion";
import {Audio} from "@remotion/media";

// Base de partida: un video armado desde un guion JSON. Sirve para tener un primer
// corte rapido; despues conviene editar este archivo para darle a cada proyecto su
// propia identidad (motivo de fondo, transicion, escenas especiales de sus funciones).

export type Marca = {
  nombre: string; url: string; fuente?: string;
  fondo: string; fondo2: string; texto: string; acento: string; acento2: string; tintaAcento: string;
};
type Base = {duracion: number; etiqueta?: string; titulo: string; texto?: string};
export type Escena = Base & {
  tipo: "ventana" | "mosaico" | "moviles";
  capturas: string[];
  chips?: string[];
  // zoom hacia un punto de la captura (coordenadas sobre 1920x1080)
  zoom?: {hasta: number; x: number; y: number};
  // cursor: [frame, x, y] en las mismas coordenadas; clics: frames
  cursor?: [number, number, number][];
  clics?: number[];
};
export type Guion = {
  carpeta: string; musica?: string; fps: number; marca: Marca;
  intro: Base & {capturas?: string[]};
  escenas: Escena[];
  cierre: Base;
};

export const duracionTotal = (g: Guion) =>
  g.intro.duracion + g.escenas.reduce((a, e) => a + e.duracion, 0) + g.cierre.duracion;

const Ctx = React.createContext<Guion | null>(null);
const useGuion = () => React.useContext(Ctx)!;
const useSrc = () => {
  const {carpeta} = useGuion();
  return (n: string) => staticFile(`${carpeta}/${n}`);
};
const fuenteDe = (m: Marca) => m.fuente ?? "'Segoe UI', system-ui, sans-serif";

const suave = Easing.bezier(0.16, 1, 0.3, 1);
const vaiven = Easing.bezier(0.7, 0, 0.3, 1);
const tw = (f: number, a: number, b: number, de: number, hasta: number, e = suave) =>
  interpolate(f, [a, b], [de, hasta], {easing: e, extrapolateLeft: "clamp", extrapolateRight: "clamp"});
const useResorte = (delay: number, damping = 13) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  return spring({frame: f - delay, fps, config: {damping, mass: 0.55, stiffness: 170}});
};

const Fondo = () => {
  const f = useCurrentFrame();
  const {marca} = useGuion();
  return (
    <AbsoluteFill style={{background: `linear-gradient(135deg, ${marca.fondo}, ${marca.fondo2})`, overflow: "hidden"}}>
      <AbsoluteFill style={{backgroundImage: "radial-gradient(rgba(255,255,255,.12) 3px, transparent 3px)", backgroundSize: "54px 54px", backgroundPosition: `${f * 1.4}px ${f * 0.8}px`}} />
      {new Array(18).fill(0).map((_, i) => {
        const s = 10 + random(`s${i}`) * 26;
        const y = (((random(`y${i}`) * 1200 - f * (3 + random(`v${i}`) * 5)) % 1200) + 1200) % 1200 - 60;
        return <div key={i} style={{position: "absolute", left: random(`x${i}`) * 1900, top: y, width: s, height: s, borderRadius: i % 2 ? s : 6, background: i % 3 ? marca.acento : marca.acento2, opacity: 0.35, rotate: `${f * 4 + i * 30}deg`}} />;
      })}
    </AbsoluteFill>
  );
};

const Titulo: React.FC<{texto: string; delay?: number; size: number; centro?: boolean}> = ({texto, delay = 0, size, centro}) => {
  const f = useCurrentFrame();
  const {marca} = useGuion();
  return (
    <div style={{fontFamily: fuenteDe(marca), fontWeight: 800, fontSize: size, lineHeight: 1.1, letterSpacing: -size * 0.015, color: marca.texto, display: "flex", flexWrap: "wrap", columnGap: size * 0.25, justifyContent: centro ? "center" : "flex-start", textShadow: "0 10px 30px rgba(0,0,0,.25)"}}>
      {texto.split(" ").map((w, i) => (
        <span key={i} style={{display: "inline-block", overflow: "hidden", paddingBottom: size * 0.12, marginBottom: -size * 0.08}}>
          <span style={{display: "inline-block", translate: `0px ${tw(f, delay + i * 2, delay + i * 2 + 12, 118, 0)}%`}}>{w}</span>
        </span>
      ))}
    </div>
  );
};

const Pildora: React.FC<{children: React.ReactNode; delay: number; invertida?: boolean; size?: number}> = ({children, delay, invertida, size = 28}) => {
  const s = useResorte(delay, 11);
  const {marca} = useGuion();
  return (
    <div style={{fontFamily: fuenteDe(marca), fontWeight: 800, fontSize: size, background: invertida ? marca.texto : marca.acento, color: invertida ? marca.fondo2 : marca.tintaAcento, borderRadius: 999, padding: `${size * 0.45}px ${size}px`, width: "fit-content", whiteSpace: "nowrap", scale: String(s), opacity: Math.min(1, s * 1.6), boxShadow: "0 16px 36px rgba(0,0,0,.3)"}}>
      {children}
    </div>
  );
};

const Parrafo: React.FC<{texto: string; delay: number; size?: number; centro?: boolean}> = ({texto, delay, size = 32, centro}) => {
  const f = useCurrentFrame();
  const {marca} = useGuion();
  return <div style={{fontFamily: fuenteDe(marca), fontWeight: 600, fontSize: size, lineHeight: 1.45, color: marca.texto, textAlign: centro ? "center" : "left", opacity: tw(f, delay, delay + 10, 0, 0.92), translate: `0px ${tw(f, delay, delay + 14, 26, 0)}px`}}>{texto}</div>;
};

const Cursor: React.FC<{puntos: [number, number, number][]; clics: number[]}> = ({puntos, clics}) => {
  const f = useCurrentFrame();
  const {marca} = useGuion();
  const eje = (k: 1 | 2) =>
    puntos.length > 1
      ? interpolate(f, puntos.map((p) => p[0]), puntos.map((p) => p[k]), {easing: vaiven, extrapolateLeft: "clamp", extrapolateRight: "clamp"})
      : puntos[0][k];
  const ultimo = [...clics].reverse().find((c) => f >= c);
  const d = ultimo === undefined ? 99 : f - ultimo;
  return (
    <div style={{position: "absolute", left: eje(1), top: eje(2), zIndex: 9}}>
      {d < 14 ? <div style={{position: "absolute", left: -60, top: -60, width: 120, height: 120, borderRadius: 99, border: `8px solid ${marca.acento}`, scale: String(tw(d, 0, 14, 0.2, 1.5)), opacity: tw(d, 5, 14, 1, 0)}} /> : null}
      <svg width="52" height="62" viewBox="0 0 26 31" style={{scale: d < 5 ? "0.8" : "1", transformOrigin: "0 0", filter: "drop-shadow(0 5px 8px rgba(0,0,0,.35))"}}>
        <path d="M2 2 L2 25 L8 19.5 L12 29 L17 27 L13 18 L22 18 Z" fill="#fff" stroke="#111" strokeWidth="2.2" strokeLinejoin="round" />
      </svg>
    </div>
  );
};

// ventana de navegador en 3D: muestra las capturas en secuencia, con zoom y cursor
const Ventana: React.FC<{e: Escena; w: number}> = ({e, w}) => {
  const f = useCurrentFrame();
  const {marca} = useGuion();
  const src = useSrc();
  const interior = w - 12;
  const k = interior / 1920;
  const tramo = e.duracion / e.capturas.length;
  const zoom = e.zoom ? tw(f, e.duracion * 0.25, e.duracion * 0.8, 1, e.zoom.hasta, vaiven) : tw(f, 0, e.duracion, 1, 1.05, Easing.linear);
  const meta = e.zoom ?? {x: 960, y: 540};
  const avance = e.zoom ? tw(f, e.duracion * 0.25, e.duracion * 0.8, 0, 1, vaiven) : 0;
  // el centro se limita para que el zoom nunca muestre fuera de la captura
  const cx = Math.min(1920 - 960 / zoom, Math.max(960 / zoom, 960 + (meta.x - 960) * avance));
  const cy = Math.min(1080 - 540 / zoom, Math.max(540 / zoom, 540 + (meta.y - 540) * avance));
  return (
    <div style={{width: w, borderRadius: 26, overflow: "hidden", border: "6px solid #fff", background: "#fff", boxShadow: `0 60px 110px rgba(0,0,0,.5), 0 0 90px ${marca.acento}55`}}>
      <div style={{height: 44, display: "flex", alignItems: "center", gap: 10, paddingLeft: 18}}>
        {[marca.acento, marca.acento2, "#cbd5e1"].map((c, i) => <div key={i} style={{width: 14, height: 14, borderRadius: 14, background: c}} />)}
        <div style={{fontFamily: fuenteDe(marca), fontSize: 18, fontWeight: 700, color: "#1f2937", marginLeft: 18}}>{marca.url}</div>
      </div>
      <div style={{width: interior, height: interior * 0.5625, overflow: "hidden", position: "relative"}}>
        <div style={{position: "absolute", width: 1920, height: 1080, transformOrigin: "0 0", transform: `scale(${k * zoom}) translate(${960 / zoom - cx}px, ${540 / zoom - cy}px)`}}>
          {e.capturas.map((c, i) => (
            <Img key={c} src={src(c)} style={{position: "absolute", width: 1920, height: 1080, objectFit: "cover", translate: i === 0 ? "0px 0px" : `0px ${tw(f, i * tramo - 6, i * tramo + 8, 1080, 0, vaiven)}px`}} />
          ))}
          {e.cursor ? <Cursor puntos={e.cursor} clics={e.clics ?? []} /> : null}
        </div>
      </div>
    </div>
  );
};

const Textos: React.FC<{e: Escena; centro?: boolean; size?: number}> = ({e, centro, size = 74}) => (
  <div style={{display: "flex", flexDirection: "column", gap: 28, alignItems: centro ? "center" : "flex-start"}}>
    {e.etiqueta ? <Pildora delay={3} size={25}>{e.etiqueta}</Pildora> : null}
    <Titulo delay={7} size={size} texto={e.titulo} centro={centro} />
    {e.texto ? <Parrafo delay={18} texto={e.texto} centro={centro} /> : null}
    {e.chips ? (
      <div style={{display: "flex", flexWrap: "wrap", gap: 16, justifyContent: centro ? "center" : "flex-start"}}>
        {e.chips.map((c, i) => <Pildora key={c} delay={28 + i * 5} invertida size={26}>{c}</Pildora>)}
      </div>
    ) : null}
  </div>
);

const EscenaVentana: React.FC<{e: Escena; izquierda: boolean}> = ({e, izquierda}) => {
  const f = useCurrentFrame();
  const s = useResorte(1, 16);
  const dir = izquierda ? 1 : -1;
  return (
    <AbsoluteFill>
      <Fondo />
      <AbsoluteFill style={{perspective: 2300}}>
        <div style={{position: "absolute", top: 180, left: izquierda ? 665 : 65, translate: `${(1 - s) * 1200 * dir}px ${Math.sin(f / 14) * 7}px`, transform: `rotateY(${dir * tw(f, 0, e.duracion, -18, -4, vaiven)}deg) rotateX(${tw(f, 0, e.duracion, 7, 2, vaiven)}deg)`}}>
          <Ventana e={e} w={1180} />
        </div>
      </AbsoluteFill>
      <div style={{position: "absolute", top: 260, left: izquierda ? 70 : 1325, width: 540}}>
        <Textos e={e} />
      </div>
    </AbsoluteFill>
  );
};

const EscenaMosaico: React.FC<{e: Escena}> = ({e}) => {
  const f = useCurrentFrame();
  const src = useSrc();
  return (
    <AbsoluteFill>
      <Fondo />
      <AbsoluteFill style={{perspective: 1800}}>
        <div style={{position: "absolute", left: -240, top: -380, width: 2400, display: "flex", gap: 34, transform: `rotateX(28deg) rotateZ(-12deg) scale(${tw(f, 0, e.duracion, 1.15, 1.02, vaiven)})`}}>
          {[0, 1, 2, 3].map((col) => (
            <div key={col} style={{width: 570, display: "flex", flexDirection: "column", gap: 34, translate: `0px ${col % 2 ? -900 + f * 7 : -f * 7 - col * 40}px`}}>
              {new Array(7).fill(0).map((_, r) => (
                <Img key={r} src={src(e.capturas[(col * 2 + r) % e.capturas.length])} style={{width: 570, height: 320, objectFit: "cover", borderRadius: 24, boxShadow: "0 24px 50px rgba(0,0,0,.4)"}} />
              ))}
            </div>
          ))}
        </div>
      </AbsoluteFill>
      <AbsoluteFill style={{background: "radial-gradient(ellipse at center, rgba(0,0,0,.82) 0%, rgba(0,0,0,.5) 50%, rgba(0,0,0,.1) 85%)"}} />
      <AbsoluteFill style={{alignItems: "center", justifyContent: "center", padding: "0 300px"}}>
        <Textos e={e} centro size={96} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const Telefono: React.FC<{nombre: string; i: number; n: number}> = ({nombre, i, n}) => {
  const f = useCurrentFrame();
  const s = useResorte(i * 4, 15);
  const src = useSrc();
  const giro = n > 1 ? 20 - (40 / (n - 1)) * i : -8;
  return (
    <div style={{width: 380, height: 812, flexShrink: 0, borderRadius: 54, border: "10px solid #111", overflow: "hidden", background: "#fff", boxShadow: "0 50px 90px rgba(0,0,0,.45)", transform: `translateY(${(1 - s) * 1100 + Math.sin((f + i * 20) / 12) * 14}px) rotateY(${giro}deg)`}}>
      <Img src={src(nombre)} style={{width: 360}} />
    </div>
  );
};

const EscenaMoviles: React.FC<{e: Escena}> = ({e}) => (
  <AbsoluteFill>
    <Fondo />
    <div style={{position: "absolute", left: 90, top: 330, width: 560}}><Textos e={e} /></div>
    <div style={{position: "absolute", left: 700, right: 40, top: 130, display: "flex", justifyContent: "center", gap: 30, perspective: 1800}}>
      {e.capturas.slice(0, 3).map((c, i, a) => <Telefono key={c} nombre={c} i={i} n={a.length} />)}
    </div>
  </AbsoluteFill>
);

const Portada: React.FC<{b: Base; final?: boolean}> = ({b, final}) => {
  const f = useCurrentFrame();
  const {marca} = useGuion();
  return (
    <AbsoluteFill>
      <Fondo />
      <AbsoluteFill style={{alignItems: "center", justifyContent: "center", gap: 34, padding: "0 200px", scale: String(1 + f * 0.0009)}}>
        {b.etiqueta ? <Pildora delay={3}>{b.etiqueta}</Pildora> : null}
        <Titulo delay={7} size={140} texto={b.titulo} centro />
        {b.texto ? <Parrafo delay={18} texto={b.texto} size={44} centro /> : null}
        {final ? <Pildora delay={22} invertida size={40}>{marca.url}</Pildora> : null}
      </AbsoluteFill>
      {final ? <AbsoluteFill style={{background: "#000", opacity: tw(f, b.duracion - 8, b.duracion, 0, 1)}} /> : null}
    </AbsoluteFill>
  );
};

// transicion diagonal: cubre el cuadro justo en el corte
const Barrido = () => {
  const f = useCurrentFrame();
  const {marca} = useGuion();
  return (
    <AbsoluteFill style={{overflow: "hidden"}}>
      {[{c: "#fff", d: 0}, {c: marca.acento, d: 2}].map(({c, d}, i) => (
        <div key={i} style={{position: "absolute", top: -60, height: 1200, width: 2500, background: c, transform: "skewX(-16deg)", left: interpolate(f - d, [0, 6, 7, 13], [2150, -260, -320, -2950], {easing: vaiven, extrapolateLeft: "clamp", extrapolateRight: "clamp"})}} />
      ))}
    </AbsoluteFill>
  );
};

export const Showcase: React.FC<Guion> = (g) => {
  let desde = g.intro.duracion;
  const cortes = [desde];
  return (
    <Ctx.Provider value={g}>
      <AbsoluteFill style={{background: g.marca.fondo2}}>
        <Sequence name="intro" durationInFrames={g.intro.duracion}><Portada b={g.intro} /></Sequence>
        {g.escenas.map((e, i) => {
          const from = desde;
          desde += e.duracion;
          cortes.push(desde);
          return (
            <Sequence key={i} name={e.titulo} from={from} durationInFrames={e.duracion}>
              {e.tipo === "mosaico" ? <EscenaMosaico e={e} /> : e.tipo === "moviles" ? <EscenaMoviles e={e} /> : <EscenaVentana e={e} izquierda={i % 2 === 0} />}
            </Sequence>
          );
        })}
        <Sequence name="cierre" from={desde} durationInFrames={g.cierre.duracion}><Portada b={g.cierre} final /></Sequence>
        {cortes.map((c) => <Sequence key={c} from={c - 7} durationInFrames={16}><Barrido /></Sequence>)}
        {g.musica ? <Audio src={staticFile(`${g.carpeta}/${g.musica}`)} /> : null}
      </AbsoluteFill>
    </Ctx.Provider>
  );
};
