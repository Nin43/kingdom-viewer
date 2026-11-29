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
test('archive soundtrack cues match future milestones on screen', () => {
  for (const [time, title] of [[22.3, '1050'], [26.3, '1100'], [31.3, '1250'], [36.3, '1500'], [41.1, '2000'], [45.3, '2000']]) {
    assert.equal(timeline.frame(time, 1026).title, title);
    assert.equal(timeline.frame(time, 1026).previewCount, Number(title));
  }
  assert.equal(timeline.frame(21, 1026).previewCount, null);
  assert.equal(timeline.frame(49, 1026).previewCount, null);
});
