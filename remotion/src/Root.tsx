import React from 'react';
import {Composition} from 'remotion';
import {V8} from './V8';

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="KingdomV8"
        component={V8}
        durationInFrames={1368}
        fps={30}
        width={720}
        height={1280}
      />
    </>
  );
};
