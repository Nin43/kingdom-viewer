const { test } = require('node:test');
const assert = require('node:assert/strict');
const timeline = require('../video-timeline');
test('shots cover the full video and give finite camera coordinates', () => {
  for (let t = 0; t <= timeline.duration; t += 0.5) {
    const frame = timeline.frame(t, 1026);
    assert.ok([frame.theta, frame.phi, frame.radius, ...frame.target].every(Number.isFinite));
    assert.ok(frame.subtitle);
  }
});
test('campfire text respects the actual milestone', () => {
  assert.match(timeline.frame(10, 1000).subtitle, /появится/);
  assert.match(timeline.frame(10, 1026).subtitle, /появился/);
});
