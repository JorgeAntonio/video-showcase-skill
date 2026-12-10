import React from "react";
import {Composition} from "remotion";
import {duracionTotal, Guion, Showcase} from "./Showcase";
import ejemplo from "./guion.json";

// la duracion y los fps salen del guion; otro guion se pasa con --props=ruta.json
export const RemotionRoot: React.FC = () => (
  <Composition
    id="Showcase"
    component={Showcase}
    width={1920}
    height={1080}
    fps={30}
    durationInFrames={300}
    defaultProps={ejemplo as unknown as Guion}
    calculateMetadata={({props}) => ({durationInFrames: duracionTotal(props), fps: props.fps})}
  />
);
