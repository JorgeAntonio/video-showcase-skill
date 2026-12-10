import React from "react";
import {Composition} from "remotion";
import {totalFrames, Script, Showcase} from "./Showcase";
import example from "./script.json";

// Duration and fps come from the script; pass another script with --props=path.json
export const RemotionRoot: React.FC = () => (
  <Composition
    id="Showcase"
    component={Showcase}
    width={1920}
    height={1080}
    fps={30}
    durationInFrames={300}
    defaultProps={example as unknown as Script}
    calculateMetadata={({props}) => ({durationInFrames: totalFrames(props), fps: props.fps})}
  />
);
