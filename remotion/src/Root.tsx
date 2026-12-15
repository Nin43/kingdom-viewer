import React from 'react';
import {Composition} from 'remotion';
import {V7} from './V7';

export const RemotionRoot: React.FC = () => {
  return (
    <Composition
      id="KingdomV7"
      component={V7}
      durationInFrames={1368}
      fps={30}
      width={720}
      height={1280}
    />
  );
};
