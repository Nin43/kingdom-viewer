/* КОРОЛЕВСТВО НИН — НАШ МИР · виртуальный мир
   Низкополигональный плавающий остров. Мир РОДИЛСЯ благодаря подписке 1000 человек.
   Чтобы он рос дальше — нужны новые подписчики.
   ДОМОВ ПОКА НЕТ: они появятся, когда подписчики сами попросят в комментариях. */
(function () {
'use strict';

// ---------- данные ----------
var CONFIG = window.WORLD_CONFIG || { count: 1000, handle: '@ooo_NiN' };
var videoMode = new URLSearchParams(location.search).get('video') === '1';
var count = Math.max(1000, parseInt((videoMode ? CONFIG.count : new URLSearchParams(location.search).get('n') || CONFIG.count), 10) || 1000);
var HANDLE = CONFIG.handle || '@ooo_NiN';

function mulberry32(a) {
  return function () {
    a |= 0; a = (a + 0x6D2B79F5) | 0;
    var t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

// ---------- three.js базовая сцена ----------
var MEM = {
  grass: 0x70bf5c, cliff: 0x987045, cliffDark: 0x7a5a38, road: 0xd8bd82,
  plaza: 0x9d978a, river: 0x4db8e0, trunk: 0x896037
};
var LEAVES = [0x338b62, 0x3b9c69, 0x51b875];

var canvas = document.getElementById('scene');
var renderer = new THREE.WebGLRenderer({ canvas: canvas, antialias: true });
renderer.setPixelRatio(Math.min(2, window.devicePixelRatio || 1));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.outputEncoding = THREE.sRGBEncoding;

var scene = new THREE.Scene();
var SKY_DAY = new THREE.Color(0xaee7fa), SKY_NIGHT = new THREE.Color(0x0d1b2e);
scene.background = SKY_DAY.clone();
scene.fog = new THREE.Fog(0xcdeef7, 70, 165);
var skyMat = null, sunGlow = null;
(function buildSky() {
  var c = document.createElement('canvas'); c.width = 16; c.height = 256;
  var ctx = c.getContext('2d');
  var g = ctx.createLinearGradient(0, 0, 0, 256);
  g.addColorStop(0.0, '#4fb8ec');
  g.addColorStop(0.42, '#6fcaef');
  g.addColorStop(0.75, '#cdeef6');
  g.addColorStop(1.0, '#ffc2d6');
  ctx.fillStyle = g; ctx.fillRect(0, 0, 16, 256);
  var tex = new THREE.CanvasTexture(c);
  skyMat = new THREE.MeshBasicMaterial({ map: tex, side: THREE.BackSide, fog: false, depthWrite: false });
  var sky = new THREE.Mesh(new THREE.SphereGeometry(150, 24, 16), skyMat);
  scene.add(sky);
  var sc = document.createElement('canvas'); sc.width = sc.height = 128;
  var sctx = sc.getContext('2d');
  var rg = sctx.createRadialGradient(64, 64, 2, 64, 64, 64);
  rg.addColorStop(0, 'rgba(255,252,226,1)');
  rg.addColorStop(0.28, 'rgba(255,238,168,0.85)');
  rg.addColorStop(1, 'rgba(255,238,168,0)');
  sctx.fillStyle = rg; sctx.fillRect(0, 0, 128, 128);
  sunGlow = new THREE.Sprite(new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(sc), transparent: true, depthWrite: false, fog: false }));
  sunGlow.position.set(-42, 36, 30); sunGlow.scale.set(36, 36, 1); scene.add(sunGlow);
})();

var camera = new THREE.PerspectiveCamera(40, 1, 0.1, 200);

var hemi = new THREE.HemisphereLight(0xd9f3ff, 0xffd9a6, 0.8);
scene.add(hemi);
var sun = new THREE.DirectionalLight(0xffe9ad, 0.85);
sun.position.set(-14, 26, 14);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -22; sun.shadow.camera.right = 22;
sun.shadow.camera.top = 22; sun.shadow.camera.bottom = -22;
sun.shadow.camera.far = 80; sun.shadow.bias = -0.0004;
scene.add(sun);
var under = new THREE.DirectionalLight(0xffd9b3, 0.35);
under.position.set(6, -18, 8); scene.add(under);

function mat(c) { return new THREE.MeshLambertMaterial({ color: c }); }
function box(w, h, d, color, x, y, z, parent) {
  var m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat(color));
  m.position.set(x, y, z); m.castShadow = true; m.receiveShadow = true;
  (parent || scene).add(m); return m;
}

// Фактуры нужны деревьям ещё до построения острова.
var TEX = {};
function makeTex(draw, rx, ry) {
  var c = document.createElement('canvas'); c.width = 128; c.height = 128;
  var x = c.getContext('2d'); draw(x, 128);
  var t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(rx || 2, ry || 2);
  t.encoding = THREE.sRGBEncoding;
  return t;
}
function buildTextures() {
  // кирпич
  TEX.brick = makeTex(function (x) {
    x.fillStyle = '#8f4636'; x.fillRect(0, 0, 128, 128);
    var bh = 16, bw = 42;
    for (var r = 0; r < 8; r++) {
      var off = (r % 2) * (bw / 2);
      for (var col = -1; col < 4; col++) {
        var h1 = 8 + ((r * 7 + col * 13 + 40) % 14);
        x.fillStyle = 'hsl(' + h1 + ',46%,' + (36 + ((r * 11 + col * 5 + 200) % 12)) + '%)';
        x.fillRect(col * bw + off + 1, r * bh + 1, bw - 2, bh - 2);
      }
    }
    x.strokeStyle = 'rgba(235,224,210,0.85)'; x.lineWidth = 2;
    for (var y = 0; y <= 128; y += 16) { x.beginPath(); x.moveTo(0, y); x.lineTo(128, y); x.stroke(); }
    for (var r2 = 0; r2 < 8; r2++) {
      var o2 = (r2 % 2) * (bw / 2);
      for (var cx = o2; cx < 128 + bw; cx += bw) { x.beginPath(); x.moveTo(cx, r2 * 16); x.lineTo(cx, r2 * 16 + 16); x.stroke(); }
    }
  });
  // бревно (сруб)
  TEX.wood = makeTex(function (x) {
    x.fillStyle = '#6e4626'; x.fillRect(0, 0, 128, 128);
    for (var r = 0; r < 8; r++) {
      x.fillStyle = 'hsl(27,42%,' + (30 + ((r * 17) % 14)) + '%)';
      x.fillRect(0, r * 16 + 1, 128, 14);
      x.fillStyle = 'rgba(0,0,0,0.35)'; x.fillRect(0, r * 16, 128, 2);
      // торцы брёвен
      x.beginPath(); x.arc(6, r * 16 + 9, 5, 0, 6.29); x.fillStyle = 'rgba(60,36,16,0.6)'; x.fill();
    }
  }, 2, 1.4);
  // светлая доска
  TEX.plank = makeTex(function (x) {
    x.fillStyle = '#a9825a'; x.fillRect(0, 0, 128, 128);
    for (var r = 0; r < 8; r++) {
      x.fillStyle = 'hsl(31,32%,' + (52 + ((r * 13) % 12)) + '%)';
      x.fillRect(0, r * 16 + 1, 128, 14);
      x.fillStyle = 'rgba(60,40,20,0.4)'; x.fillRect(0, r * 16, 128, 2);
    }
  });
  // тёмное дерево (японский дом)
  TEX.woodDark = makeTex(function (x) {
    x.fillStyle = '#33261e'; x.fillRect(0, 0, 128, 128);
    for (var r = 0; r < 8; r++) {
      x.fillStyle = 'hsl(20,25%,' + (18 + ((r * 11) % 9)) + '%)';
      x.fillRect(0, r * 16 + 1, 128, 14);
      x.fillStyle = 'rgba(0,0,0,0.5)'; x.fillRect(0, r * 16, 128, 2);
    }
  });
  // штукатурка с крапом
  TEX.plaster = makeTex(function (x) {
    x.fillStyle = '#f0e7d8'; x.fillRect(0, 0, 128, 128);
    for (var i = 0; i < 420; i++) {
      x.fillStyle = 'rgba(80,70,60,' + (0.04 + Math.random() * 0.06) + ')';
      x.fillRect(Math.random() * 128, Math.random() * 128, 2, 2);
    }
  });
  // камень (башни, фундамент)
  TEX.stone = makeTex(function (x) {
    x.fillStyle = '#5d5a52'; x.fillRect(0, 0, 128, 128);
    for (var r = 0; r < 6; r++) {
      var off = (r % 2) * 22;
      for (var col = -1; col < 4; col++) {
        x.fillStyle = 'hsl(45,6%,' + (38 + ((r * 9 + col * 14 + 300) % 16)) + '%)';
        x.fillRect(col * 44 + off + 1, r * 21 + 1, 42, 19);
      }
    }
  });
  // черепица
  TEX.roof = makeTex(function (x) {
    x.fillStyle = '#6d3b2b'; x.fillRect(0, 0, 128, 128);
    for (var r = 0; r < 8; r++) {
      x.fillStyle = 'hsl(14,32%,' + (30 + ((r * 7) % 10)) + '%)';
      x.beginPath();
      x.arc(0, r * 16 + 16, 21, Math.PI, 0); x.fill();
      x.beginPath(); x.arc(32, r * 16 + 16, 21, Math.PI, 0); x.fill();
      x.beginPath(); x.arc(64, r * 16 + 16, 21, Math.PI, 0); x.fill();
      x.beginPath(); x.arc(96, r * 16 + 16, 21, Math.PI, 0); x.fill();
      x.beginPath(); x.arc(128, r * 16 + 16, 21, Math.PI, 0); x.fill();
    }
  }, 3, 2);
  // полосы маяка
  TEX.stripes = makeTex(function (x) {
    for (var r = 0; r < 8; r++) { x.fillStyle = r % 2 ? '#c94f42' : '#f2ede2'; x.fillRect(0, r * 16, 128, 16); }
  }, 1, 2);
  // кора
  TEX.bark = makeTex(function (x) {
    x.fillStyle = '#6b4a2c'; x.fillRect(0, 0, 128, 128);
    for (var i = 0; i < 46; i++) {
      var x0 = Math.random() * 128, w = 2 + Math.random() * 5;
      x.fillStyle = 'hsl(24,32%,' + (18 + Math.random() * 22) + '%)';
      x.fillRect(x0, 0, w, 128);
    }
    for (var j = 0; j < 130; j++) {
      x.fillStyle = 'rgba(0,0,0,' + (0.08 + Math.random() * 0.14) + ')';
      x.fillRect(Math.random() * 128, Math.random() * 128, 3 + Math.random() * 6, 2);
    }
  }, 1.2, 2);
}
buildTextures();

// ---------- плавающий остров ----------
var island = new THREE.Group(); scene.add(island);
var cliff = new THREE.Mesh(new THREE.CylinderGeometry(15, 10.5, 5.2, 9, 1), mat(MEM.cliff));
cliff.position.y = -2.65; cliff.castShadow = true; cliff.receiveShadow = true; island.add(cliff);
var cliffLo = new THREE.Mesh(new THREE.CylinderGeometry(10.5, 4.2, 4.2, 9, 1), mat(MEM.cliffDark));
cliffLo.position.y = -7.3; island.add(cliffLo);
var top = new THREE.Mesh(new THREE.CylinderGeometry(15, 15.15, 0.5, 48), mat(MEM.grass));
top.position.y = -0.25; top.receiveShadow = true; island.add(top);
// дороги крестом
box(30, 0.14, 1.5, MEM.road, 0, 0.09, 0.8, island);
box(1.5, 0.14, 24, MEM.road, -1, 0.09, 0, island);
// центральная площадка
var plaza = new THREE.Mesh(new THREE.CylinderGeometry(3.1, 3.1, 0.16, 28), mat(MEM.plaza));
plaza.position.y = 0.14; plaza.receiveShadow = true; island.add(plaza);
var plazaRing = new THREE.Mesh(new THREE.TorusGeometry(3.1, 0.09, 8, 32), mat(0x8f8a7c));
plazaRing.rotation.x = Math.PI / 2; plazaRing.position.y = 0.23; island.add(plazaRing);

// валуны и цветы
(function rocksAndFlowers() {
  var rng = mulberry32(20261125), i, m;
  for (i = 0; i < 10; i++) {
    var a = rng() * Math.PI * 2, r = 7 + rng() * 6;
    var x = Math.cos(a) * r, z = Math.sin(a) * r;
    if (Math.abs(z - 0.8) < 1.6 || Math.abs(x + 1) < 1.6) continue;
    m = new THREE.Mesh(new THREE.IcosahedronGeometry(0.35 + rng() * 0.45, 0), mat(0xb9b3a4));
    m.position.set(x, 0.32, z); m.castShadow = true; island.add(m);
  }
  for (i = 0; i < 34; i++) {
    var a2 = rng() * Math.PI * 2, r2 = 4.5 + rng() * 9;
    var x2 = Math.cos(a2) * r2, z2 = Math.sin(a2) * r2;
    if (Math.abs(z2 - 0.8) < 1.0 || Math.abs(x2 + 1) < 1.0) continue;
    m = new THREE.Mesh(new THREE.SphereGeometry(0.1 + rng() * 0.08, 7, 5), mat(i % 3 ? 0xf9e8a0 : 0xff92ad));
    m.position.set(x2, 0.3, z2); island.add(m);
  }
})();


// пятна лугов — живописные цветовые пятна
(function meadows() {
  var rng = mulberry32(112233), cols = [0x8bd56e, 0x5cbf57, 0xa5e882, 0x74cb6b];
  for (var i = 0; i < 9; i++) {
    var a = rng() * Math.PI * 2, r = 3.6 + rng() * 9.2;
    var x = Math.cos(a) * r, z = Math.sin(a) * r;
    if (Math.abs(z - 0.8) < 1.8 || Math.abs(x + 1) < 1.8) continue;
    var m = new THREE.Mesh(new THREE.CircleGeometry(1.1 + rng() * 2.0, 18),
      new THREE.MeshLambertMaterial({ color: cols[(rng() * cols.length) | 0] }));
    m.rotation.x = -Math.PI / 2; m.position.set(x, 0.02 + rng() * 0.015, z);
    m.receiveShadow = true; island.add(m);
  }
})();
// яркие цветы и леденцовые кроны
(function moreFlowers() {
  var rng = mulberry32(998877), cols = [0xff8fb5, 0xffd659, 0xffffff, 0xc9a0ff, 0xff7043];
  for (var i = 0; i < 46; i++) {
    var a = rng() * Math.PI * 2, r = 3.4 + rng() * 10;
    var x = Math.cos(a) * r, z = Math.sin(a) * r;
    if (Math.abs(z - 0.8) < 1.1 || Math.abs(x + 1) < 1.1) continue;
    var col = cols[(rng() * cols.length) | 0];
    var f = new THREE.Mesh(new THREE.SphereGeometry(0.11 + rng() * 0.08, 6, 5),
      new THREE.MeshLambertMaterial({ color: col, emissive: col, emissiveIntensity: 0.3 }));
    f.position.set(x, 0.32, z); island.add(f);
  }
  var candy = [[-7.6, -0.6, 0xff9ec7], [7.6, -1.4, 0xffc46b], [2.4, 6.6, 0xff9ec7], [-3.6, 7.4, 0x9be7a0]];
  candy.forEach(function (t) {
    var g = new THREE.Group(); g.position.set(t[0], 0.25, t[1]); island.add(g);
    var candyTrunk = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.17, 1.0, 7),
      new THREE.MeshPhongMaterial({ map: TEX.bark, color: 0xb99a78, shininess: 6 }));
    candyTrunk.position.y = 0.5; candyTrunk.rotation.z = (t[0] > 0 ? -1 : 1) * 0.04; candyTrunk.castShadow = true; g.add(candyTrunk);
    var candyGeo = new THREE.IcosahedronGeometry(0.6, 1);
    jitterGeo(candyGeo, 0.06, mulberry32(((t[0] * 131) ^ (t[1] * 977)) >>> 0));
    var c = new THREE.Mesh(candyGeo, new THREE.MeshPhongMaterial({ color: t[2], emissive: t[2], emissiveIntensity: 0.25, flatShading: true }));
    c.position.y = 1.32; c.castShadow = true; g.add(c);
  });
})();
// далёкие плавающие острова
var islets = [];
(function makeIslets() {
  [[-27, 9, -19, 1.15], [25, 12, -27, 0.9], [19, 6.5, 17, 0.7]].forEach(function (p) {
    var g = new THREE.Group(); g.position.set(p[0], p[1], p[2]); g.scale.setScalar(p[3]); scene.add(g);
    var rock = new THREE.Mesh(new THREE.CylinderGeometry(2.2, 0.5, 2.4, 7), mat(MEM.cliff)); rock.position.y = -1.2; g.add(rock);
    var top2 = new THREE.Mesh(new THREE.CylinderGeometry(2.2, 2.2, 0.35, 14), mat(MEM.grass)); top2.position.y = 0.05; g.add(top2);
    var cone = new THREE.Mesh(new THREE.ConeGeometry(0.5, 1.3, 6), mat(0x3b9c69)); cone.position.y = 1.0; cone.castShadow = true; g.add(cone);
    g.userData = { baseY: p[1], ph: Math.random() * 6.28 };
    islets.push(g);
  });
})();
// искры света вокруг острова
var sparkleGeo = new THREE.BufferGeometry();
(function makeSparkles() {
  var N = 60, arr = new Float32Array(N * 3), rng = mulberry32(555);
  for (var i = 0; i < N; i++) {
    var a = rng() * Math.PI * 2, r = 15.5 + rng() * 1.6;
    arr[i * 3] = Math.cos(a) * r; arr[i * 3 + 1] = -1 + rng() * 5; arr[i * 3 + 2] = Math.sin(a) * r;
  }
  sparkleGeo.setAttribute('position', new THREE.BufferAttribute(arr, 3));
})();
var sparklePts = new THREE.Points(sparkleGeo, new THREE.PointsMaterial({ color: 0xfff6c9, size: 0.3, transparent: true, opacity: 0.9, sizeAttenuation: true }));
scene.add(sparklePts);
// бабочки
var butterflies = [];
(function makeButterflies() {
  var cols = [0xff8fb5, 0xffd659, 0xc9a0ff];
  for (var i = 0; i < 3; i++) {
    var g = new THREE.Group();
    var wmat = new THREE.MeshBasicMaterial({ color: cols[i], side: THREE.DoubleSide });
    var w1 = new THREE.Mesh(new THREE.PlaneGeometry(0.22, 0.16), wmat); w1.position.x = -0.11; g.add(w1);
    var w2 = new THREE.Mesh(new THREE.PlaneGeometry(0.22, 0.16), wmat); w2.position.x = 0.11; g.add(w2);
    g.userData = { cx: (i - 1) * 4, cz: (i - 1) * 3, r: 2.2 + i * 0.9, ph: i * 2.1, w1: w1, w2: w2 };
    scene.add(g); butterflies.push(g);
  }
})();
// птицы в небе
var birds = [];
(function makeBirds() {
  for (var i = 0; i < 3; i++) {
    var g = new THREE.Group();
    var m = new THREE.MeshBasicMaterial({ color: 0x2c3a45, side: THREE.DoubleSide });
    [-1, 1].forEach(function (s) {
      var wing = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.13), m);
      wing.position.x = s * 0.22; wing.rotation.z = s * 0.32; g.add(wing);
    });
    g.userData = { r: 17 + i * 3, h: 9 + i * 1.6, ph: i * 2.4, sp: 0.14 + i * 0.03 };
    scene.add(g); birds.push(g);
  }
})();

// ели
var baseTreeGroups = [];
var swayTrees = [];
var treeIdCounter = 0;
var treeSpots = [[-6,-4,1.15],[-4.8,-4.8,.8],[-6.4,3.1,1],[-5.2,5.1,.85],[6,-4.1,1],[6.4,-2.2,.7],[6,4.8,1],[4.6,5.1,.65],[-3,-4.8,.65],[3.9,-4.7,.75]];
treeSpots.forEach(function (t) { tree(t[0], t[1], t[2]); });
function tree(x, z, s) {
  var g = new THREE.Group(); g.position.set(x, 0.25, z); g.scale.setScalar(s || 1);
  g.userData.baseTree = true; g.userData.treeId = treeIdCounter++;
  g.userData.ph = (x * 12.9898 + z * 78.233) % 6.28;
  island.add(g); baseTreeGroups.push(g); swayTrees.push(g);
  var rng = mulberry32(((x * 73856093) ^ (z * 19349663) ^ 0x9e3779b9) >>> 0);
  var lean = (rng() - 0.5) * 0.1;
  var trunkH = 0.85 + rng() * 0.4;
  // ствол с корой
  var trunk = new THREE.Mesh(new THREE.CylinderGeometry(0.13 + rng() * 0.04, 0.2 + rng() * 0.05, trunkH, 7),
    new THREE.MeshPhongMaterial({ map: TEX.bark, color: 0xb99a78, shininess: 6, specular: 0x050505 }));
  trunk.position.y = trunkH / 2; trunk.rotation.z = lean; trunk.castShadow = true; g.add(trunk);
  var kind = rng() < 0.45 ? 'pine' : 'leafy'; // часть — ели, часть — лиственные
  var baseGreen = LEAVES[(rng() * LEAVES.length) | 0];
  if (kind === 'pine') {
    // ель: ярусы с градиентом и неровным краем
    var shades = [shade(baseGreen, 0.6), shade(baseGreen, 0.82), shade(baseGreen, 1.05), shade(baseGreen, 1.35)];
    var radii = [0.92, 0.68, 0.46, 0.22], heights = [0.95, 0.8, 0.65, 0.45];
    var y = trunkH + 0.28;
    for (var k = 0; k < 4; k++) {
      var geo = new THREE.ConeGeometry(radii[k], heights[k], 9);
      jitterGeo(geo, 0.07, rng);
      var cone = new THREE.Mesh(geo, new THREE.MeshPhongMaterial({ color: shades[k], shininess: 6, specular: 0x031003, flatShading: true }));
      cone.position.y = y + heights[k] / 2; cone.castShadow = true; g.add(cone);
      y += heights[k] * 0.58;
    }
  } else {
    // лиственное: комки кроны разными оттенками
    var blobs = [
      [0, trunkH + 0.32, 0, 0.72, 1.0],
      [0.44, trunkH + 0.12, 0.12, 0.5, 0.68],
      [-0.42, trunkH + 0.18, -0.1, 0.48, 0.78],
      [0.08, trunkH + 0.1, 0.42, 0.44, 0.85],
      [-0.1, trunkH + 0.08, -0.4, 0.42, 0.6],
      [0.02, trunkH + 0.68, -0.02, 0.44, 1.3]
    ];
    blobs.forEach(function (b) {
      var geo = new THREE.IcosahedronGeometry(b[3], 1);
      jitterGeo(geo, b[3] * 0.22, rng);
      var m = new THREE.Mesh(geo, new THREE.MeshPhongMaterial({ color: shade(baseGreen, b[4]), shininess: 7, specular: 0x031003, flatShading: true }));
      m.position.set(b[0], b[1], b[2]); m.castShadow = true; g.add(m);
    });
  }
}

// ---------- ВЕХИ (вехи роста мира) ----------
var STAGES = [
  { at: 1010, name: '1010 · Костёр в центре' },
  { at: 1050, name: '1050 · 10 фонарей' },
  { at: 1100, name: '1100 · Щит над островом' },
  { at: 1250, name: '1250 · Река и мост' },
  { at: 1500, name: '1500 · Стена с воротами' },
  { at: 2000, name: '2000 · Второй остров с троном' }
];

var gFire = new THREE.Group(); island.add(gFire);
var gLamps = new THREE.Group(); island.add(gLamps);
var gShield = new THREE.Group(); island.add(gShield);
var gRiver = new THREE.Group(); island.add(gRiver);
var gWall = new THREE.Group(); island.add(gWall);
var gSecond = new THREE.Group(); scene.add(gSecond);

// костёр
var fireLight, fireFlame;
(function buildFire() {
  var logs = new THREE.Group(); gFire.add(logs);
  for (var i = 0; i < 6; i++) {
    var log = new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.14, 1.5, 6), mat(0x6b4226));
    log.rotation.z = Math.PI / 2.4; log.rotation.y = i * Math.PI / 3;
    log.position.y = 0.32; log.castShadow = true; logs.add(log);
  }
  fireFlame = new THREE.Mesh(new THREE.ConeGeometry(0.42, 1.15, 7), new THREE.MeshLambertMaterial({ color: 0xff9d2e, emissive: 0xff6a00, emissiveIntensity: 0.9 }));
  fireFlame.position.y = 0.95; gFire.add(fireFlame);
  var inner = new THREE.Mesh(new THREE.ConeGeometry(0.22, 0.7, 7), new THREE.MeshLambertMaterial({ color: 0xffd659, emissive: 0xffc93c, emissiveIntensity: 1 }));
  inner.position.y = 0.85; gFire.add(inner);
  fireLight = new THREE.PointLight(0xff9d2e, 1.15, 9, 2); fireLight.position.set(0, 1.4, 0.8); gFire.add(fireLight);
  // искры
  var N = 26, pos = new Float32Array(N * 3);
  gFire.userData.sparks = [];
  for (i = 0; i < N; i++) gFire.userData.sparks.push({ a: Math.random() * 6.28, r: Math.random() * 0.3, y: Math.random(), s: 0.4 + Math.random() * 0.7 });
  var geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  var pts = new THREE.Points(geo, new THREE.PointsMaterial({ color: 0xffd76a, size: 0.14, sizeAttenuation: true, transparent: true, opacity: 0.95 }));
  pts.name = 'sparks'; gFire.add(pts);
})();

// фонари вдоль дорог
(function buildLamps() {
  var spots = [[-7,0.8],[-4,0.8],[2.6,0.8],[6.2,0.8],[9.8,0.8],[-1,-5.4],[-1,-2.4],[-1,4.4],[-1,7.4],[-1,10.4]];
  spots.forEach(function (s) {
    var g = new THREE.Group(); g.position.set(s[0], 0.16, s[1]); gLamps.add(g);
    var pole = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.09, 1.5, 6), mat(0x3a4a56));
    pole.position.y = 0.75; pole.castShadow = true; g.add(pole);
    var head = new THREE.Mesh(new THREE.BoxGeometry(0.34, 0.3, 0.34), new THREE.MeshLambertMaterial({ color: 0x2c3a45, emissive: 0xffd659, emissiveIntensity: 0.55 }));
    head.position.y = 1.55; g.add(head); g.userData.head = head;
  });
})();

// щит над островом
(function buildShield() {
  var dome = new THREE.Mesh(
    new THREE.SphereGeometry(7.4, 26, 14, 0, Math.PI * 2, 0, Math.PI / 2),
    new THREE.MeshLambertMaterial({ color: 0x7fe6ff, transparent: true, opacity: 0.16, emissive: 0x2fb9d8, emissiveIntensity: 0.35, depthWrite: false, side: THREE.DoubleSide })
  );
  dome.position.set(6.3, 0.15, 0.6); gShield.add(dome);
  var rim = new THREE.Mesh(new THREE.TorusGeometry(7.4, 0.1, 8, 48), new THREE.MeshBasicMaterial({ color: 0x9ff0ff, transparent: true, opacity: 0.75 }));
  rim.rotation.x = Math.PI / 2; rim.position.set(6.3, 0.2, 0.6); gShield.add(rim);
})();

// река слева и мост на главной дороге
(function buildRiver() {
  var river = new THREE.Mesh(new THREE.BoxGeometry(2.7, 0.1, 26), new THREE.MeshLambertMaterial({ color: MEM.river, emissive: 0x1c7d9e, emissiveIntensity: 0.35, transparent: true, opacity: 0.94 }));
  river.position.set(-7.6, 0.13, 0); river.rotation.z = 0.03; gRiver.add(river);
  var fall = new THREE.Mesh(new THREE.BoxGeometry(2.7, 6.5, 0.5), new THREE.MeshLambertMaterial({ color: 0x6ccbf0, emissive: 0x2fa8cf, emissiveIntensity: 0.4, transparent: true, opacity: 0.85 }));
  fall.position.set(-7.6, -3.2, 12.6); fall.rotation.x = 0.22; gRiver.add(fall);
  var arc = new THREE.Mesh(new THREE.TorusGeometry(1.55, 0.24, 8, 20, Math.PI), mat(0xb9b3a4));
  arc.position.set(-7.6, 0.28, 0.8); arc.rotation.y = Math.PI / 2; arc.scale.set(1, 1, 1.6); gRiver.add(arc);
  box(1.2, 0.18, 3.4, 0xa8a394, -7.6, 0.32, 0.8, gRiver);
})();

// стена с башнями и воротами
(function buildWall() {
  var R = 13.4, N = 14;
  for (var i = 0; i < N; i++) {
    var a = (i / N) * Math.PI * 2;
    if (Math.abs(a - Math.PI / 2) < 0.34) continue; // пролёт под главные ворота
    var x = Math.cos(a) * R, z = Math.sin(a) * R;
    var seg = box(5.4, 1.7, 0.5, 0xb9b3a4, x, 0.85, z, gWall);
    seg.lookAt(0, 0.85, 0);
  }
  for (var j = 0; j < 4; j++) {
    var a2 = Math.PI / 4 + j * Math.PI / 2;
    var tx = Math.cos(a2) * R, tz = Math.sin(a2) * R;
    var tower = new THREE.Mesh(new THREE.CylinderGeometry(0.85, 1.0, 2.6, 8), mat(0xa8a394));
    tower.position.set(tx, 1.3, tz); tower.castShadow = true; gWall.add(tower);
    var cap = new THREE.Mesh(new THREE.ConeGeometry(1.05, 0.8, 8), mat(0xc9553f));
    cap.position.set(tx, 3.0, tz); cap.castShadow = true; gWall.add(cap);
  }
  // ворота спереди (+z)
  box(0.75, 2.5, 0.75, 0xa8a394, -1.6, 1.25, R, gWall);
  box(0.75, 2.5, 0.75, 0xa8a394,  1.6, 1.25, R, gWall);
  box(4.6, 0.6, 0.85, 0xb9b3a4, 0, 2.75, R, gWall);
  box(1.9, 1.7, 0.2, 0x5d4433, 0, 0.95, R + 0.1, gWall);
})();

// второй остров с замком и троном
(function buildSecond() {
  var rock = new THREE.Mesh(new THREE.CylinderGeometry(4.6, 1.2, 3.6, 8), mat(MEM.cliff));
  rock.position.set(0, -1.6, 0); gSecond.add(rock);
  var grassTop = new THREE.Mesh(new THREE.CylinderGeometry(4.6, 4.6, 0.4, 24), mat(MEM.grass));
  grassTop.position.y = 0.2; gSecond.add(grassTop);
  box(2.6, 2.0, 2.0, 0xe8e2d2, 0, 1.4, -0.6, gSecond);
  box(1.1, 1.4, 1.1, 0xdcd6c6, -1.6, 1.1, 0.3, gSecond);
  box(1.1, 1.4, 1.1, 0xdcd6c6, 1.6, 1.1, 0.3, gSecond);
  [[0, 3.1], [-1.6, 2.5], [1.6, 2.5]].forEach(function (t) {
    var spire = new THREE.Mesh(new THREE.ConeGeometry(0.62, 1.5, 6), mat(0xc9553f));
    spire.position.set(t[0], t[1], t[0] === 0 ? -0.6 : 0.3); gSecond.add(spire);
  });
  // золотой трон перед замком
  box(0.9, 0.28, 0.9, 0xd4af37, 0, 0.55, 1.9, gSecond);
  box(0.9, 1.15, 0.18, 0xd4af37, 0, 1.2, 2.3, gSecond);
  gSecond.position.set(-17.5, 11.5, -8);
})();

// невидимая плоскость для тапов по земле в режиме стройки
var groundHit = new THREE.Mesh(new THREE.PlaneGeometry(80, 80), new THREE.MeshBasicMaterial({ visible: false }));
groundHit.rotation.x = -Math.PI / 2; groundHit.position.y = 0.08; scene.add(groundHit);

// ---------- герои ----------
var ninSprite, vladSprite;
(function buildHeroes() {
  var tex = new THREE.TextureLoader().load('assets/nin.png');
  tex.encoding = THREE.sRGBEncoding;
  ninSprite = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true }));
  ninSprite.position.set(-2.7, 1.55, 2.65); ninSprite.scale.set(1.15, 2.6, 1); scene.add(ninSprite);
  var disc = new THREE.Mesh(new THREE.CircleGeometry(0.62, 24), new THREE.MeshBasicMaterial({ color: 0x1c2b22, transparent: true, opacity: 0.22, depthWrite: false }));
  disc.rotation.x = -Math.PI / 2; disc.position.set(-2.7, 0.25, 2.65); scene.add(disc);
  // Владыка — официальный спрайт (vlad_idle), парит
  var tex2 = new THREE.TextureLoader().load('assets/vlad.png');
  tex2.encoding = THREE.sRGBEncoding;
  vladSprite = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex2, transparent: true }));
  vladSprite.position.set(-0.55, 2.05, 2.85); vladSprite.scale.set(1.75, 2.5, 1); scene.add(vladSprite);
})();

// облака
var clouds = [];
[[-13, 6.5, -11, 1.3], [12, 7.5, -12, 1.05], [4, 9.5, -17, 0.85], [16, 5.5, 4, 0.9], [-16, 5.2, 6, 1.0]].forEach(function (c) {
  var g = new THREE.Group(); g.position.set(c[0], c[1], c[2]); g.scale.setScalar(c[3]);
  [[0,0,0,.65],[.6,.09,0,.5],[-.55,-.02,0,.46],[.2,.36,0,.47]].forEach(function (p) {
    var m = new THREE.Mesh(new THREE.SphereGeometry(p[3], 12, 9), mat(0xffffff));
    m.position.set(p[0], p[1], p[2]); g.add(m);
  });
  scene.add(g); clouds.push(g);
});

// ---------- камера и орбита ----------
var orbit = { theta: 0.62, phi: 0.94, radius: 25, target: new THREE.Vector3(0, 0.2, 0) };
var MIN_R = 4.5, MAX_R = 85, MIN_PHI = 0.12, MAX_PHI = 2.72;
var homeView = { theta: 0.62, phi: 0.94, radius: 25, target: new THREE.Vector3(0, 0.2, 0) };
var resetting = false;
function applyCamera() {
  var sp = Math.sin(orbit.phi), r = orbit.radius;
  camera.position.set(
    orbit.target.x + r * sp * Math.sin(orbit.theta),
    orbit.target.y + r * Math.cos(orbit.phi),
    orbit.target.z + r * sp * Math.cos(orbit.theta)
  );
  camera.lookAt(orbit.target);
}
var autoRotate = true;
function userTookControl() { autoRotate = false; }
function clampOrbit() {
  orbit.radius = Math.max(MIN_R, Math.min(MAX_R, orbit.radius));
  orbit.phi = Math.max(MIN_PHI, Math.min(MAX_PHI, orbit.phi));
}
function resetView() {
  resetting = true; userTookControl();
}

// pointer-ввод: один палец/мышь — вращение; щипок — зум
var pointers = new Map();
var pinchDist = 0;
function twoFingerDistance() {
  var it = pointers.values(), a = it.next().value, b = it.next().value;
  var dx = a.x - b.x, dy = a.y - b.y;
  return Math.sqrt(dx * dx + dy * dy);
}
var downPos = null, panning = false, panLast = null, pinchMid = null;
function twoFingerMid() {
  var it = pointers.values(), a = it.next().value, b = it.next().value;
  return { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 };
}
var _panUp = new THREE.Vector3(0, 1, 0);
function panBy(dxPx, dyPx) {
  var dist = camera.position.distanceTo(orbit.target);
  var wpp = 2 * dist * Math.tan(camera.fov * Math.PI / 360) / canvas.clientHeight;
  var fwd = new THREE.Vector3(); camera.getWorldDirection(fwd); fwd.y = 0;
  if (fwd.lengthSq() < 1e-6) fwd.set(0, 0, -1); fwd.normalize();
  var right = new THREE.Vector3().crossVectors(fwd, _panUp);
  orbit.target.addScaledVector(right, -dxPx * wpp);
  orbit.target.addScaledVector(fwd, dyPx * wpp);
  // не даём увести камеру прочь от острова (макс. 9 единиц от центра)
  var r = Math.hypot(orbit.target.x, orbit.target.z), maxR = 9;
  if (r > maxR) { orbit.target.x *= maxR / r; orbit.target.z *= maxR / r; }
  orbit.target.y = 0.3;
}
canvas.addEventListener('pointerdown', function (e) {
  if (e.button === 2 || e.button === 1) {   // правая/средняя кнопка — двигать мир
    panning = true; panLast = { x: e.clientX, y: e.clientY }; userTookControl(); e.preventDefault(); return;
  }
  pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
  canvas.setPointerCapture(e.pointerId);
  userTookControl();
  downPos = { x: e.clientX, y: e.clientY };
  if (pointers.size === 2) { pinchDist = twoFingerDistance(); pinchMid = twoFingerMid(); }
});
canvas.addEventListener('contextmenu', function (e) { e.preventDefault(); });
canvas.addEventListener('pointermove', function (e) {
  if (panning) {
    panBy(e.clientX - panLast.x, e.clientY - panLast.y);
    panLast = { x: e.clientX, y: e.clientY };
    return;
  }
  if (!pointers.has(e.pointerId)) return;
  var prev = pointers.get(e.pointerId);
  var dx = e.clientX - prev.x, dy = e.clientY - prev.y;
  pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
  if (pointers.size === 2) {
    // два пальца: тащим — двигаем мир, сводим/разводим — приближаем
    var mid = twoFingerMid();
    if (pinchMid) panBy(mid.x - pinchMid.x, mid.y - pinchMid.y);
    pinchMid = mid;
    var nd = twoFingerDistance();
    if (pinchDist > 0 && nd > 0) orbit.radius = orbit.radius * (pinchDist / nd);
    pinchDist = nd;
    clampOrbit();
    return;
  }
  if (pointers.size === 1) {
    orbit.theta -= dx * 0.0052;
    orbit.phi = orbit.phi - dy * 0.0032; // тянешь вниз — камера вниз (видишь остров снизу)
    clampOrbit();
  }
});
function endPointer(e) {
  var moved = downPos ? Math.hypot(e.clientX - downPos.x, e.clientY - downPos.y) : 999;
  pointers.delete(e.pointerId);
  panning = false;
  if (pointers.size < 2) { pinchDist = 0; pinchMid = null; }
  // тап в режиме стройки — обрабатываем инструмент
  if (moved < 8 && mode === 'my' && currentTool !== 'look') handleToolTap(e);
  downPos = null;
}
canvas.addEventListener('pointerup', endPointer);
canvas.addEventListener('pointercancel', endPointer);
canvas.addEventListener('wheel', function (e) {
  e.preventDefault(); userTookControl();
  orbit.radius += e.deltaY * 0.02;
  clampOrbit();
}, { passive: false });
canvas.addEventListener('dblclick', function () {
  if (typeof mode !== 'undefined' && mode === 'my' && currentTool !== 'look') return;
  resetView();
});

var keys = {};
window.addEventListener('keydown', function (e) { keys[e.code] = true; });
window.addEventListener('keyup', function (e) { keys[e.code] = false; });

// ---------- рост мира ----------
var counterVal = document.getElementById('countVal');
function stageOn(at) { return count >= at; }
function stageVisible(at) {
  switch (at) {
    case 1010: return gFire.visible; case 1050: return gLamps.visible; case 1100: return gShield.visible;
    case 1250: return gRiver.visible; case 1500: return gWall.visible; case 2000: return gSecond.visible;
  }
  return false;
}
function applyStages(announce) {
  var before = {}; STAGES.forEach(function (s) { before[s.at] = stageVisible(s.at); });
  gFire.visible = stageOn(1010);
  gLamps.visible = stageOn(1050);
  gShield.visible = stageOn(1100);
  gRiver.visible = stageOn(1250);
  gWall.visible = stageOn(1500);
  gSecond.visible = stageOn(2000);
  counterVal.textContent = count;
  var panelCount = document.getElementById('panelCount');
  if (panelCount) panelCount.textContent = count;
  STAGES.forEach(function (s) {
    var el = document.getElementById('stage-' + s.at);
    if (el) { el.className = 'stage' + (stageOn(s.at) ? ' done' : ''); var em = el.querySelector('em'); if (em) em.textContent = stageOn(s.at) ? '✓' : ''; }
  });
  if (announce) {
    var newly = STAGES.filter(function (s) { return stageOn(s.at) && !before[s.at]; });
    if (newly.length) showToast('✨ Открылось: ' + newly.map(function (s) { return s.name.split(' · ')[1]; }).join(', '));
  }
}
function showToast(msg) {
  var t = document.getElementById('toast');
  t.textContent = msg; t.classList.add('show');
  clearTimeout(showToast._t);
  showToast._t = setTimeout(function () { t.classList.remove('show'); }, 3600);
}

// панель владельца
var growthBtn = document.getElementById('growthBtn');
var panel = document.getElementById('panel');
var stageList = document.getElementById('stageList');
stageList.innerHTML = STAGES.map(function (s) {
  return '<div class="stage" id="stage-' + s.at + '"><span>' + s.name + '</span><em>' + (count >= s.at ? '✓' : '') + '</em></div>';
}).join('');
growthBtn.addEventListener('click', function () { panel.style.display = panel.style.display === 'block' ? 'none' : 'block'; });
var slider = document.getElementById('countSlider');
slider.value = Math.min(2100, count);
slider.addEventListener('input', function () {
  count = parseInt(slider.value, 10);
  applyStages(true);
});

// ---------- день / ночь ----------
var night = false;
var dayNightBtn = document.getElementById('dayNightBtn');
function applyDayNight() {
  if (night) {
    scene.background.copy(SKY_NIGHT); scene.fog.color.setHex(0x0d1b2e);
    if (skyMat) skyMat.color.setHex(0x24344f);
    if (sunGlow) sunGlow.visible = false;
    hemi.intensity = 0.32; sun.intensity = 0.18; sun.color.setHex(0x9db8ff);
    gLamps.children.forEach(function (g) { if (g.userData.head) g.userData.head.material.emissiveIntensity = 1.6; });
    if (fireLight) fireLight.intensity = 1.6;
    dayNightBtn.textContent = '☀️';
  } else {
    scene.background.copy(SKY_DAY); scene.fog.color.setHex(0xcdeef7);
    if (skyMat) skyMat.color.setHex(0xffffff);
    if (sunGlow) sunGlow.visible = true;
    hemi.intensity = 0.95; sun.intensity = 0.95; sun.color.setHex(0xffe9ad);
    gLamps.children.forEach(function (g) { if (g.userData.head) g.userData.head.material.emissiveIntensity = 0.55; });
    if (fireLight) fireLight.intensity = 1.15;
    dayNightBtn.textContent = '🌙';
  }
}
dayNightBtn.addEventListener('click', function () { night = !night; applyDayNight(); });

// кнопки: приблизить / отдалить / общий вид
var zoomInBtn = document.getElementById('zoomInBtn');
var zoomOutBtn = document.getElementById('zoomOutBtn');
var resetViewBtn = document.getElementById('resetViewBtn');
if (zoomInBtn) zoomInBtn.addEventListener('click', function () { userTookControl(); orbit.radius *= 0.78; clampOrbit(); });
if (zoomOutBtn) zoomOutBtn.addEventListener('click', function () { userTookControl(); orbit.radius *= 1.28; clampOrbit(); });
if (resetViewBtn) resetViewBtn.addEventListener('click', resetView);

// панель владельца — только с ?owner=1
var params = new URLSearchParams(location.search);
var growthBtnEl = document.getElementById('growthBtn');
if (params.get('owner') === '1') {
  if (growthBtnEl) growthBtnEl.style.display = 'flex';
} else {
  if (growthBtnEl) growthBtnEl.style.display = 'none';
}

// скрыть / вернуть историю мира
var storyClose = document.getElementById('storyClose');
var storyEl = document.getElementById('story');
var storyShow = document.getElementById('storyShow');
if (storyClose && storyEl) {
  storyClose.addEventListener('click', function () {
    storyEl.style.display = 'none';
    if (storyShow) storyShow.style.display = 'block';
  });
}
if (storyShow && storyEl) {
  storyShow.addEventListener('click', function () {
    storyEl.style.display = 'block';
    storyShow.style.display = 'none';
  });
}
// на телефоне история по умолчанию скрыта — мир первым
if (window.matchMedia && window.matchMedia('(max-width:640px)').matches) {
  if (storyEl) storyEl.style.display = 'none';
  if (storyShow) storyShow.style.display = 'block';
}

// ================= МОЙ МИР: фактуры и 24 вида домов =================


var STONE_MAT = new THREE.MeshPhongMaterial({ map: TEX.stone, shininess: 10, specular: 0x111111 });
var DOOR_MAT = new THREE.MeshPhongMaterial({ color: 0x4a2f1d, shininess: 40, specular: 0x333333 });
var FRAME_MAT = new THREE.MeshPhongMaterial({ color: 0xffffff, shininess: 30 });
var KNOB_MAT = new THREE.MeshPhongMaterial({ color: 0xffd659, shininess: 90, specular: 0xffffff });
var WINDOW_MAT = new THREE.MeshPhongMaterial({ color: 0x9fdcff, emissive: 0xffd98a, emissiveIntensity: 0.85, shininess: 80, specular: 0xffffff });
var WATER_MAT = new THREE.MeshPhongMaterial({ color: 0x2f9fc4, emissive: 0x1c6d8a, emissiveIntensity: 0.4, shininess: 95, specular: 0xbfefff, transparent: true, opacity: 0.95 });

function jitterGeo(geo, amp, rng) {
  var pos = geo.attributes.position;
  for (var i = 0; i < pos.count; i++) {
    pos.setXYZ(i,
      pos.getX(i) + (rng() - 0.5) * amp,
      pos.getY(i) + (rng() - 0.5) * amp,
      pos.getZ(i) + (rng() - 0.5) * amp);
  }
  geo.computeVertexNormals();
}
function shade(hex, f) {
  var r = (hex >> 16) & 255, g = (hex >> 8) & 255, b = hex & 255;
  r = Math.min(255, Math.max(0, Math.round(r * f)));
  g = Math.min(255, Math.max(0, Math.round(g * f)));
  b = Math.min(255, Math.max(0, Math.round(b * f)));
  return (r << 16) | (g << 8) | b;
}
function airy(g) {
  g.traverse(function (m) {
    if (m.isMesh) {
      m.castShadow = true; m.receiveShadow = true;
      var mt = m.material;
      if (mt !== STONE_MAT && mt !== DOOR_MAT && mt !== FRAME_MAT && mt !== KNOB_MAT && mt !== WINDOW_MAT && mt !== WATER_MAT) {
        m.userData.paintable = true;
        m.material = mt.clone();
      }
    }
  });
}
function addWindow(g, x, y, z, w, h) {
  w = w || 0.2; h = h || 0.22;
  var frame = new THREE.Mesh(new THREE.BoxGeometry(w, h, 0.03), FRAME_MAT); frame.position.set(x, y, z); g.add(frame);
  var glass = new THREE.Mesh(new THREE.BoxGeometry(w * 0.68, h * 0.68, 0.034), WINDOW_MAT); glass.position.set(x, y, z + 0.002); g.add(glass);
}
function addDoor(g, x, y, z, w, h) {
  w = w || 0.26; h = h || 0.42;
  var door = new THREE.Mesh(new THREE.BoxGeometry(w, h, 0.035), DOOR_MAT); door.position.set(x, y, z); g.add(door);
  var knob = new THREE.Mesh(new THREE.SphereGeometry(0.02, 6, 5), KNOB_MAT); knob.position.set(x + w * 0.3, y, z + 0.025); g.add(knob);
}
function addFound(g, w, d) {
  var f = new THREE.Mesh(new THREE.BoxGeometry(w + 0.16, 0.18, d + 0.16), STONE_MAT);
  f.position.y = 0.09; g.add(f);
}
function pyramidRoof(g, w, d, h, color, y) {
  var roof = new THREE.Mesh(new THREE.ConeGeometry(Math.hypot(w, d) / 2 * 1.18, h, 4),
    new THREE.MeshPhongMaterial({ color: color, map: TEX.roof, shininess: 8, specular: 0x111111 }));
  roof.rotation.y = Math.PI / 4; roof.position.y = y + h / 2 - 0.02; g.add(roof);
  return roof;
}
function wallBox(g, w, h, d, texName, tint, y) {
  var m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d),
    new THREE.MeshPhongMaterial({ map: TEX[texName], color: tint || 0xffffff, shininess: 16, specular: 0x1a1a1a }));
  m.position.y = y; g.add(m); return m;
}
function chimney(g, x, y, z) {
  var ch = new THREE.Mesh(new THREE.BoxGeometry(0.17, 0.42, 0.17), STONE_MAT);
  ch.position.set(x, y, z || 0); g.add(ch);
  var cap = new THREE.Mesh(new THREE.BoxGeometry(0.24, 0.06, 0.24), STONE_MAT);
  cap.position.set(x, y + 0.24, z || 0); g.add(cap);
}
function standard(o) {
  var g = new THREE.Group();
  var w = o.w, h = o.h, d = o.d;
  addFound(g, w, d);
  wallBox(g, w, h, d, o.wall || 'plaster', o.tint || 0xffffff, 0.18 + h / 2);
  pyramidRoof(g, w, d, o.roofH, o.roofColor, 0.18 + h);
  if (o.chimney !== false) chimney(g, w * 0.28, 0.18 + h + o.roofH * 0.6);
  var front = d / 2;
  addDoor(g, 0, 0.18 + 0.21, front + 0.005);
  addWindow(g, -w * 0.29, 0.18 + h * 0.58, front + 0.004);
  addWindow(g, w * 0.29, 0.18 + h * 0.58, front + 0.004);
  addWindow(g, -w * 0.29, 0.18 + h * 0.82, front + 0.004, 0.16, 0.14);
  addWindow(g, w * 0.29, 0.18 + h * 0.82, front + 0.004, 0.16, 0.14);
  airy(g); return g;
}
var millBlades = [];
var MY_BUILDERS = {};
// 1. Лесной сруб
MY_BUILDERS.log = function () {
  var g = standard({ w: 1.05, h: 0.6, d: 0.9, wall: 'wood', roofH: 0.5, roofColor: 0x5b3a22, chimney: true });
  [[-1, -1], [1, -1], [-1, 1], [1, 1]].forEach(function (c) {
    var logEnd = new THREE.Mesh(new THREE.CylinderGeometry(0.075, 0.075, 0.62, 8),
      new THREE.MeshPhongMaterial({ color: 0x54341e, shininess: 10 }));
    logEnd.position.set(c[0] * 0.52, 0.49, c[1] * 0.45); g.add(logEnd);
  });
  return g;
};
// 2. Кирпичный дом
MY_BUILDERS.brick = function () { return standard({ w: 1.15, h: 0.72, d: 0.95, wall: 'brick', roofH: 0.55, roofColor: 0xa13c2a }); };
// 3. Классика с колоннами
MY_BUILDERS.classic = function () {
  var g = standard({ w: 1.25, h: 0.66, d: 0.95, wall: 'plaster', tint: 0xf7f3ea, roofH: 0.42, roofColor: 0x3f6b8f, chimney: false });
  [-0.3, 0.3].forEach(function (x) {
    var col = new THREE.Mesh(new THREE.CylinderGeometry(0.055, 0.065, 0.52, 8), FRAME_MAT);
    col.position.set(x, 0.44, 0.56); g.add(col);
  });
  var portico = new THREE.Mesh(new THREE.BoxGeometry(0.85, 0.07, 0.35), FRAME_MAT);
  portico.position.set(0, 0.72, 0.55); g.add(portico);
  airy(g); return g;
};
// 4. Тёплый коттедж
MY_BUILDERS.cottage = function () {
  var g = standard({ w: 1.0, h: 0.58, d: 0.88, wall: 'plaster', tint: 0xfdf0d5, roofH: 0.68, roofColor: 0xc9553f });
  [-0.29, 0.29].forEach(function (x) {
    var ledge = new THREE.Mesh(new THREE.BoxGeometry(0.24, 0.04, 0.1), new THREE.MeshPhongMaterial({ color: 0x4e7a3a }));
    ledge.position.set(x, 0.47, 0.49); g.add(ledge);
  });
  return g;
};
// 5. Викторианская башенка
MY_BUILDERS.victorian = function () {
  var g = standard({ w: 1.15, h: 0.62, d: 0.9, wall: 'plaster', tint: 0xe3d2f2, roofH: 0.6, roofColor: 0x5f3f7a, chimney: false });
  var tur = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.24, 0.95, 10),
    new THREE.MeshPhongMaterial({ map: TEX.plaster, color: 0xe3d2f2, shininess: 16 }));
  tur.position.set(0.58, 0.47, 0.45); g.add(tur);
  var turRoof = new THREE.Mesh(new THREE.ConeGeometry(0.3, 0.45, 10), new THREE.MeshPhongMaterial({ color: 0x5f3f7a, map: TEX.roof, shininess: 8 }));
  turRoof.position.set(0.58, 1.17, 0.45); g.add(turRoof);
  airy(g); return g;
};
// 6. Заснеженный дом
MY_BUILDERS.snowy = function () {
  var g = standard({ w: 1.05, h: 0.6, d: 0.9, wall: 'plank', tint: 0xeaf1f7, roofH: 0.52, roofColor: 0xf2f6fc });
  airy(g); return g;
};
// 7. Пагода
MY_BUILDERS.pagoda = function () {
  var g = new THREE.Group();
  addFound(g, 1.15, 1.15);
  var tiers = [[1.05, 0.3], [0.78, 0.27], [0.52, 0.24]];
  var y = 0.18;
  var wallCols = [0x8e3b2f, 0x7a3329, 0x6b2c24];
  var roofCols = [0x2f3b4a, 0x27313f, 0x1f2833];
  tiers.forEach(function (t, i) {
    wallBox(g, t[0], t[1], t[0], 'woodDark', 0xffffff, y + t[1] / 2);
    var roof = new THREE.Mesh(new THREE.ConeGeometry(t[0] * 0.82, 0.16, 4),
      new THREE.MeshPhongMaterial({ color: roofCols[i], shininess: 12 }));
    roof.rotation.y = Math.PI / 4; roof.position.y = y + t[1] + 0.08; g.add(roof);
    y += t[1] + 0.16;
  });
  var finial = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.09, 0.2, 6), KNOB_MAT);
  finial.position.y = y + 0.08; g.add(finial);
  addDoor(g, 0, 0.4, 0.53);
  airy(g); return g;
};
// 8. Иглу
MY_BUILDERS.igloo = function () {
  var g = new THREE.Group();
  var dome = new THREE.Mesh(new THREE.SphereGeometry(0.58, 14, 9, 0, Math.PI * 2, 0, Math.PI / 2),
    new THREE.MeshPhongMaterial({ color: 0xeef2f7, shininess: 40, specular: 0x88aacc }));
  dome.position.y = 0.02; g.add(dome);
  var door = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.3, 0.3), new THREE.MeshPhongMaterial({ color: 0x22303c }));
  door.position.set(0, 0.15, 0.48); g.add(door);
  var knob = new THREE.Mesh(new THREE.SphereGeometry(0.02, 6, 5), FRAME_MAT); knob.position.set(0.09, 0.16, 0.64); g.add(knob);
  airy(g); return g;
};
// 9. Грибная изба
MY_BUILDERS.mushroom = function () {
  var g = new THREE.Group();
  var stem = new THREE.Mesh(new THREE.CylinderGeometry(0.34, 0.4, 0.55, 10),
    new THREE.MeshPhongMaterial({ map: TEX.plaster, color: 0xf5ead6, shininess: 12 }));
  stem.position.y = 0.27; g.add(stem);
  var cap = new THREE.Mesh(new THREE.ConeGeometry(0.66, 0.55, 12), new THREE.MeshPhongMaterial({ color: 0xc0392b, shininess: 35, specular: 0x552222 }));
  cap.position.y = 0.82; g.add(cap);
  [[0.25, 0.78, 0.2], [-0.28, 0.74, 0.15], [0.05, 0.95, 0.3], [-0.1, 0.7, -0.32], [0.32, 0.68, -0.15]].forEach(function (p) {
    var dot = new THREE.Mesh(new THREE.SphereGeometry(0.055, 6, 5), FRAME_MAT);
    dot.position.set(p[0], p[1], p[2]); g.add(dot);
  });
  addDoor(g, 0, 0.21, 0.36, 0.2, 0.32);
  airy(g); return g;
};
// 10. Тыквенный домик
MY_BUILDERS.pumpkin = function () {
  var g = new THREE.Group();
  var body = new THREE.Mesh(new THREE.SphereGeometry(0.5, 12, 9),
    new THREE.MeshPhongMaterial({ color: 0xe67e22, shininess: 25, specular: 0x662200 }));
  body.scale.set(1.15, 0.88, 1); body.position.y = 0.44; g.add(body);
  for (var i = 0; i < 6; i++) {
    var ridge = new THREE.Mesh(new THREE.TorusGeometry(0.5, 0.022, 6, 24),
      new THREE.MeshPhongMaterial({ color: 0xbf5e17, shininess: 10 }));
    ridge.rotation.y = i * Math.PI / 6; ridge.scale.set(1.15, 0.88, 1); ridge.position.y = 0.44; g.add(ridge);
  }
  var stem = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.09, 0.2, 6), new THREE.MeshPhongMaterial({ color: 0x5a6b2f }));
  stem.position.y = 0.95; g.add(stem);
  addDoor(g, 0, 0.19, 0.5, 0.22, 0.34);
  airy(g); return g;
};
// 11. Домик-котик
MY_BUILDERS.cat = function () {
  var g = new THREE.Group();
  var fur = new THREE.MeshPhongMaterial({ color: 0x97a3b4, shininess: 18, specular: 0x222222 });
  var body = new THREE.Mesh(new THREE.SphereGeometry(0.44, 12, 9), fur);
  body.scale.set(1.3, 0.8, 1.0); body.position.y = 0.36; g.add(body);
  var head = new THREE.Mesh(new THREE.SphereGeometry(0.27, 12, 9), fur);
  head.position.set(0, 0.62, 0.42); g.add(head);
  [-0.15, 0.15].forEach(function (x) {
    var ear = new THREE.Mesh(new THREE.ConeGeometry(0.09, 0.17, 6), fur);
    ear.position.set(x, 0.85, 0.42); g.add(ear);
    var eye = new THREE.Mesh(new THREE.SphereGeometry(0.032, 6, 5),
      new THREE.MeshPhongMaterial({ color: 0x0c2213, emissive: 0x51ff8e, emissiveIntensity: 0.9 }));
    eye.position.set(x, 0.65, 0.66); g.add(eye);
  });
  var nose = new THREE.Mesh(new THREE.ConeGeometry(0.035, 0.06, 6), new THREE.MeshPhongMaterial({ color: 0xff9eb0 }));
  nose.rotation.x = Math.PI / 2; nose.position.set(0, 0.57, 0.68); g.add(nose);
  var tail1 = new THREE.Mesh(new THREE.CylinderGeometry(0.055, 0.06, 0.5, 7), fur);
  tail1.position.set(0, 0.42, -0.55); tail1.rotation.x = 0.6; g.add(tail1);
  var tail2 = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.055, 0.4, 7), fur);
  tail2.position.set(0, 0.68, -0.72); tail2.rotation.x = -0.5; g.add(tail2);
  addDoor(g, 0, 0.17, 0.45, 0.22, 0.3);
  airy(g); return g;
};
// 12. Домик-бабочка
MY_BUILDERS.butterfly = function () {
  var g = new THREE.Group();
  var bodyMat = new THREE.MeshPhongMaterial({ color: 0x5e3a8f, shininess: 30 });
  var body = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.11, 0.75, 8), bodyMat);
  body.position.y = 0.42; g.add(body);
  var head = new THREE.Mesh(new THREE.SphereGeometry(0.1, 8, 7), bodyMat);
  head.position.y = 0.84; g.add(head);
  [-1, 1].forEach(function (s) {
    var ant = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 0.25, 5), bodyMat);
    ant.position.set(s * 0.07, 0.99, 0); ant.rotation.z = -s * 0.4; g.add(ant);
    var ball = new THREE.Mesh(new THREE.SphereGeometry(0.028, 6, 5), FRAME_MAT);
    ball.position.set(s * 0.12, 1.11, 0); g.add(ball);
  });
  [[0.5, 0.26, 0.34, 0xff7ab8], [0.4, 0.2, -0.32, 0xffa94d]].forEach(function (w, i) {
    [-1, 1].forEach(function (s) {
      var wing = new THREE.Mesh(new THREE.PlaneGeometry(w[0], w[1]),
        new THREE.MeshPhongMaterial({ color: w[3], emissive: w[3], emissiveIntensity: 0.25, side: THREE.DoubleSide, shininess: 20 }));
      wing.position.set(s * (0.14 + w[0] / 2), 0.52 - i * 0.22, 0);
      wing.rotation.y = s * 0.45; wing.rotation.x = i ? 0.15 : -0.15;
      g.add(wing);
    });
  });
  var door = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.28, 0.03), DOOR_MAT); door.position.set(0, 0.19, 0.13); g.add(door);
  airy(g); return g;
};
// 13. Домик-ракета
MY_BUILDERS.rocket = function () {
  var g = new THREE.Group();
  var body = new THREE.Mesh(new THREE.CylinderGeometry(0.27, 0.31, 1.05, 14),
    new THREE.MeshPhongMaterial({ color: 0xf2f2f2, shininess: 55, specular: 0x555555 }));
  body.position.y = 0.72; g.add(body);
  var nose = new THREE.Mesh(new THREE.ConeGeometry(0.27, 0.45, 14), new THREE.MeshPhongMaterial({ color: 0xd64541, shininess: 30 }));
  nose.position.y = 1.47; g.add(nose);
  var porthole = new THREE.Mesh(new THREE.CircleGeometry(0.1, 16), WINDOW_MAT);
  porthole.position.set(0, 0.85, 0.315); g.add(porthole);
  var ring = new THREE.Mesh(new THREE.TorusGeometry(0.1, 0.018, 6, 16), FRAME_MAT);
  ring.position.set(0, 0.85, 0.312); g.add(ring);
  for (var i = 0; i < 3; i++) {
    var a = i * (Math.PI * 2 / 3);
    var fin = new THREE.Mesh(new THREE.BoxGeometry(0.07, 0.38, 0.22), new THREE.MeshPhongMaterial({ color: 0xd64541, shininess: 20 }));
    fin.position.set(Math.sin(a) * 0.33, 0.32, Math.cos(a) * 0.33);
    fin.rotation.y = a; g.add(fin);
  }
  airy(g); return g;
};
// 14. Домик-самолёт
MY_BUILDERS.plane = function () {
  var g = new THREE.Group();
  var white = new THREE.MeshPhongMaterial({ color: 0xf4f4f4, shininess: 60, specular: 0x666666 });
  var red = new THREE.MeshPhongMaterial({ color: 0xd64541, shininess: 30 });
  var fuse = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.23, 1.15, 12), white);
  fuse.rotation.x = Math.PI / 2; fuse.position.y = 0.42; g.add(fuse);
  var nose = new THREE.Mesh(new THREE.ConeGeometry(0.2, 0.3, 12), red);
  nose.rotation.x = Math.PI / 2; nose.position.set(0, 0.42, 0.72); g.add(nose);
  var wing = new THREE.Mesh(new THREE.BoxGeometry(1.55, 0.05, 0.32), red);
  wing.position.y = 0.45; g.add(wing);
  var tailWing = new THREE.Mesh(new THREE.BoxGeometry(0.62, 0.04, 0.2), red);
  tailWing.position.set(0, 0.5, -0.55); g.add(tailWing);
  var fin = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.4, 0.3), red);
  fin.position.set(0, 0.68, -0.55); g.add(fin);
  var cockpit = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.09, 0.22), new THREE.MeshPhongMaterial({ color: 0x1c2a33, shininess: 90 }));
  cockpit.position.set(0, 0.6, 0.32); g.add(cockpit);
  airy(g); return g;
};
// 15. Домик-паровоз
MY_BUILDERS.train = function () {
  var g = new THREE.Group();
  var black = new THREE.MeshPhongMaterial({ color: 0x2b2b30, shininess: 45, specular: 0x444444 });
  var redM = new THREE.MeshPhongMaterial({ color: 0xa13c2a, shininess: 25 });
  var boiler = new THREE.Mesh(new THREE.CylinderGeometry(0.23, 0.23, 0.95, 12), black);
  boiler.rotation.x = Math.PI / 2; boiler.position.set(0, 0.42, 0.08); g.add(boiler);
  var front = new THREE.Mesh(new THREE.SphereGeometry(0.23, 12, 8, 0, Math.PI * 2, 0, Math.PI / 2), black);
  front.rotation.x = Math.PI / 2; front.position.set(0, 0.42, 0.56); g.add(front);
  var cab = new THREE.Mesh(new THREE.BoxGeometry(0.55, 0.5, 0.4), redM);
  cab.position.set(0, 0.5, -0.38); g.add(cab);
  var chimney = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.09, 0.22, 8), black);
  chimney.position.set(0, 0.72, 0.32); g.add(chimney);
  var cabRoof = new THREE.Mesh(new THREE.BoxGeometry(0.62, 0.05, 0.46), black);
  cabRoof.position.set(0, 0.78, -0.38); g.add(cabRoof);
  addWindow(g, 0, 0.55, -0.17, 0.18, 0.14);
  [-0.22, 0.22].forEach(function (x) {
    [0.3, -0.1, -0.42].forEach(function (z) {
      var wheel = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.13, 0.06, 10), black);
      wheel.rotation.z = Math.PI / 2; wheel.position.set(x, 0.14, z); g.add(wheel);
    });
  });
  var cow = new THREE.Mesh(new THREE.ConeGeometry(0.2, 0.25, 4), STONE_MAT);
  cow.rotation.x = -Math.PI / 3; cow.position.set(0, 0.18, 0.62); g.add(cow);
  airy(g); return g;
};
// 16. Домик-курица
MY_BUILDERS.chicken = function () {
  var g = new THREE.Group();
  var white = new THREE.MeshPhongMaterial({ color: 0xf7f3ea, shininess: 15 });
  var body = new THREE.Mesh(new THREE.SphereGeometry(0.38, 12, 9), white);
  body.scale.set(1, 0.85, 1.15); body.position.y = 0.36; g.add(body);
  var head = new THREE.Mesh(new THREE.SphereGeometry(0.16, 10, 8), white);
  head.position.set(0, 0.68, 0.36); g.add(head);
  for (var i = 0; i < 3; i++) {
    var comb = new THREE.Mesh(new THREE.BoxGeometry(0.035, 0.07, 0.05), new THREE.MeshPhongMaterial({ color: 0xd64541 }));
    comb.position.set(0, 0.82, 0.28 + i * 0.07); g.add(comb);
  }
  var beak = new THREE.Mesh(new THREE.ConeGeometry(0.05, 0.12, 6), new THREE.MeshPhongMaterial({ color: 0xf0a33a }));
  beak.rotation.x = Math.PI / 2; beak.position.set(0, 0.66, 0.53); g.add(beak);
  [-0.07, 0.07].forEach(function (x) {
    var eye = new THREE.Mesh(new THREE.SphereGeometry(0.022, 6, 5), new THREE.MeshPhongMaterial({ color: 0x111111 }));
    eye.position.set(x, 0.71, 0.49); g.add(eye);
  });
  [-1, 0, 1].forEach(function (s) {
    var tailF = new THREE.Mesh(new THREE.ConeGeometry(0.055, 0.35, 6), new THREE.MeshPhongMaterial({ color: 0x1f1f24 }));
    tailF.position.set(s * 0.09, 0.52, -0.42); tailF.rotation.x = -0.7; tailF.rotation.z = s * 0.3; g.add(tailF);
  });
  [-0.12, 0.12].forEach(function (x) {
    var leg = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 0.18, 6), new THREE.MeshPhongMaterial({ color: 0xf0a33a }));
    leg.position.set(x, 0.09, 0.05); g.add(leg);
  });
  var door = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.24, 0.03), DOOR_MAT); door.position.set(0, 0.15, 0.44); g.add(door);
  airy(g); return g;
};
// 17. Домик у озера
MY_BUILDERS.lake = function () {
  var g = standard({ w: 0.9, h: 0.52, d: 0.72, wall: 'plank', roofH: 0.45, roofColor: 0x5b3a22, chimney: false });
  var pond = new THREE.Mesh(new THREE.CircleGeometry(0.42, 18), WATER_MAT);
  pond.rotation.x = -Math.PI / 2; pond.scale.set(1, 0.72, 1); pond.position.set(0.95, 0.045, 0.35); g.add(pond);
  var rim = new THREE.Mesh(new THREE.TorusGeometry(0.42, 0.04, 6, 18), STONE_MAT);
  rim.rotation.x = Math.PI / 2; rim.scale.set(1, 0.72, 1); rim.position.set(0.95, 0.05, 0.35); g.add(rim);
  [[-0.35, 0.6], [0.2, 0.75]].forEach(function (p) {
    var pebble = new THREE.Mesh(new THREE.SphereGeometry(0.06, 6, 5), STONE_MAT);
    pebble.position.set(p[0], 0.05, p[1]); g.add(pebble);
  });
  airy(g); return g;
};
// 18. Маяк
MY_BUILDERS.lighthouse = function () {
  var g = new THREE.Group();
  var tower = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.32, 1.25, 12),
    new THREE.MeshPhongMaterial({ map: TEX.stripes, shininess: 30 }));
  tower.position.y = 0.62; g.add(tower);
  var gallery = new THREE.Mesh(new THREE.CylinderGeometry(0.26, 0.26, 0.09, 12), new THREE.MeshPhongMaterial({ color: 0x1f1f24 }));
  gallery.position.y = 1.27; g.add(gallery);
  var lamp = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.15, 0.2, 10), WINDOW_MAT);
  lamp.position.y = 1.41; g.add(lamp);
  var dome = new THREE.Mesh(new THREE.ConeGeometry(0.19, 0.18, 10), new THREE.MeshPhongMaterial({ color: 0x1f1f24 }));
  dome.position.y = 1.6; g.add(dome);
  addDoor(g, 0, 0.23, 0.32, 0.18, 0.34);
  airy(g); return g;
};
// 19. Мельница (лопасти крутятся!)
MY_BUILDERS.mill = function () {
  var g = new THREE.Group();
  var tower = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.44, 1.1, 12),
    new THREE.MeshPhongMaterial({ map: TEX.plaster, color: 0xe6d8bd, shininess: 14 }));
  tower.position.y = 0.55; g.add(tower);
  var cap = new THREE.Mesh(new THREE.ConeGeometry(0.36, 0.35, 12), new THREE.MeshPhongMaterial({ color: 0x6b4226, map: TEX.roof }));
  cap.position.y = 1.27; g.add(cap);
  var hub = new THREE.Group(); hub.position.set(0, 1.05, 0.4); g.add(hub);
  var hubBall = new THREE.Mesh(new THREE.SphereGeometry(0.08, 8, 6), STONE_MAT); hub.add(hubBall);
  for (var i = 0; i < 4; i++) {
    var blade = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.72, 0.02), new THREE.MeshPhongMaterial({ color: 0xf0e6d2, shininess: 10 }));
    blade.position.y = 0.36;
    var holder = new THREE.Group();
    holder.rotation.z = i * Math.PI / 2;
    holder.add(blade); hub.add(holder);
  }
  millBlades.push({ hub: hub, speed: 0.7 + Math.random() * 0.4 });
  addDoor(g, 0, 0.24, 0.43, 0.2, 0.36);
  airy(g); return g;
};
// 20. Замок
MY_BUILDERS.castle = function () {
  var g = new THREE.Group();
  addFound(g, 1.25, 1.0);
  wallBox(g, 1.15, 0.68, 0.95, 'stone', 0xffffff, 0.52);
  [[-0.62, -0.5], [0.62, -0.5], [-0.62, 0.5], [0.62, 0.5]].forEach(function (p) {
    var tower = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.2, 0.85, 9), STONE_MAT);
    tower.position.set(p[0], 0.6, p[1]); g.add(tower);
    var cone = new THREE.Mesh(new THREE.ConeGeometry(0.24, 0.3, 9), new THREE.MeshPhongMaterial({ color: 0x3c4a5a, shininess: 8 }));
    cone.position.set(p[0], 1.17, p[1]); g.add(cone);
  });
  addDoor(g, 0, 0.32, 0.49, 0.3, 0.44);
  addWindow(g, -0.35, 0.62, 0.49, 0.14, 0.16);
  addWindow(g, 0.35, 0.62, 0.49, 0.14, 0.16);
  airy(g); return g;
};
// 21. Японский дом
MY_BUILDERS.japan = function () {
  var g = new THREE.Group();
  var platform = new THREE.Mesh(new THREE.BoxGeometry(1.45, 0.14, 1.15), STONE_MAT);
  platform.position.y = 0.07; g.add(platform);
  wallBox(g, 1.15, 0.5, 0.92, 'woodDark', 0xffffff, 0.39);
  var roof = new THREE.Mesh(new THREE.ConeGeometry(1.05, 0.26, 4),
    new THREE.MeshPhongMaterial({ color: 0x27313f, shininess: 14 }));
  roof.rotation.y = Math.PI / 4; roof.position.y = 0.77; g.add(roof);
  var ridge = new THREE.Mesh(new THREE.BoxGeometry(0.7, 0.05, 0.09), KNOB_MAT);
  ridge.position.y = 0.9; g.add(ridge);
  addDoor(g, 0, 0.36, 0.465, 0.3, 0.4);
  addWindow(g, -0.38, 0.42, 0.465, 0.18, 0.14); addWindow(g, 0.38, 0.42, 0.465, 0.18, 0.14);
  airy(g); return g;
};
// 22. Хижина на сваях над водой
MY_BUILDERS.stilts = function () {
  var g = new THREE.Group();
  var pond = new THREE.Mesh(new THREE.CircleGeometry(0.72, 20), WATER_MAT);
  pond.rotation.x = -Math.PI / 2; pond.position.y = 0.03; g.add(pond);
  [[-0.3, -0.25], [0.3, -0.25], [-0.3, 0.25], [0.3, 0.25]].forEach(function (p) {
    var stilt = new THREE.Mesh(new THREE.CylinderGeometry(0.055, 0.055, 0.5, 7), new THREE.MeshPhongMaterial({ map: TEX.woodDark }));
    stilt.position.set(p[0], 0.3, p[1]); g.add(stilt);
  });
  wallBox(g, 0.85, 0.45, 0.7, 'plank', 0xd8c9a8, 0.78);
  pyramidRoof(g, 0.85, 0.7, 0.38, 0x5b4a2e, 1.0);
  addDoor(g, 0, 0.73, 0.355, 0.18, 0.3);
  addWindow(g, -0.25, 0.82, 0.355, 0.14, 0.14); addWindow(g, 0.25, 0.82, 0.355, 0.14, 0.14);
  airy(g); return g;
};
// 23. Дом на дереве
MY_BUILDERS.treehouse = function () {
  var g = new THREE.Group();
  var trunk = new THREE.Mesh(new THREE.CylinderGeometry(0.24, 0.32, 1.0, 9), new THREE.MeshPhongMaterial({ map: TEX.wood }));
  trunk.position.y = 0.5; g.add(trunk);
  var platform = new THREE.Mesh(new THREE.CylinderGeometry(0.6, 0.6, 0.09, 12), new THREE.MeshPhongMaterial({ map: TEX.plank }));
  platform.position.y = 1.02; g.add(platform);
  wallBox(g, 0.72, 0.42, 0.6, 'plank', 0xe0cda4, 1.28);
  pyramidRoof(g, 0.72, 0.6, 0.32, 0x6b4226, 1.49);
  var win = new THREE.Mesh(new THREE.CircleGeometry(0.09, 12), WINDOW_MAT);
  win.position.set(0, 1.3, 0.305); g.add(win);
  airy(g); return g;
};
// 24. Амбар
MY_BUILDERS.barn = function () {
  var g = new THREE.Group();
  addFound(g, 1.15, 0.95);
  wallBox(g, 1.15, 0.68, 0.95, 'plank', 0xa83a32, 0.52);
  var roof = new THREE.Mesh(new THREE.ConeGeometry(0.88, 0.42, 4), new THREE.MeshPhongMaterial({ color: 0x7e2a24, map: TEX.roof, shininess: 6 }));
  roof.rotation.y = Math.PI / 4; roof.scale.set(1.25, 1, 1); roof.position.y = 1.06; g.add(roof);
  var door = new THREE.Mesh(new THREE.BoxGeometry(0.4, 0.46, 0.04), new THREE.MeshPhongMaterial({ color: 0x5d1f1a }));
  door.position.set(0, 0.41, 0.49); g.add(door);
  [-0.11, 0.11].forEach(function (x) {
    var plank = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.5, 0.02), FRAME_MAT);
    plank.position.set(x, 0.41, 0.515); plank.rotation.z = x > 0 ? 0.42 : -0.42; g.add(plank);
  });
  var loft = new THREE.Mesh(new THREE.CircleGeometry(0.09, 12), WINDOW_MAT);
  loft.position.set(0, 0.78, 0.49); g.add(loft);
  airy(g); return g;
};
var MY_HOUSE_TYPES = [
  { id: 'cottage',   name: 'Тёплый коттедж',        icon: '🏡' },
  { id: 'log',       name: 'Лесной сруб',           icon: '🪵' },
  { id: 'brick',     name: 'Кирпичный дом',         icon: '🧱' },
  { id: 'classic',   name: 'Классика с колоннами',  icon: '🏛️' },
  { id: 'victorian', name: 'Викторианская башенка', icon: '🏘️' },
  { id: 'snowy',     name: 'Заснеженный дом',       icon: '❄️' },
  { id: 'pagoda',    name: 'Пагода',                icon: '⛩️' },
  { id: 'japan',     name: 'Японский дом',          icon: '🏯' },
  { id: 'barn',      name: 'Амбар',                 icon: '🚜' },
  { id: 'castle',    name: 'Замок',                 icon: '🏰' },
  { id: 'lighthouse',name: 'Маяк',                  icon: '🗼' },
  { id: 'mill',      name: 'Мельница (лопасти крутятся!)', icon: '🌬️' },
  { id: 'mushroom',  name: 'Грибная изба',          icon: '🍄' },
  { id: 'pumpkin',   name: 'Тыквенный домик',       icon: '🎃' },
  { id: 'igloo',     name: 'Иглу',                  icon: '🧊' },
  { id: 'cat',       name: 'Домик-котик',           icon: '🐱' },
  { id: 'butterfly', name: 'Домик-бабочка',         icon: '🦋' },
  { id: 'rocket',    name: 'Домик-ракета',          icon: '🚀' },
  { id: 'plane',     name: 'Домик-самолёт',         icon: '✈️' },
  { id: 'train',     name: 'Домик-паровоз',         icon: '🚂' },
  { id: 'chicken',   name: 'Домик-курица',          icon: '🐔' },
  { id: 'lake',      name: 'Дом у озера',           icon: '🏞️' },
  { id: 'stilts',    name: 'Хижина на сваях',       icon: '🎣' },
  { id: 'treehouse', name: 'Дом на дереве',         icon: '🌳' }
];
var pendingHouseType = 'cottage';
var paintTarget = -1;

// ================= МОЙ МИР (только для подписчиков, сохраняется локально) =================
var MODE_KEY = 'knin_mode', SUB_KEY = 'knin_sub', WORLD_KEY = 'knin_world';
var mode = 'kingdom';
var currentTool = 'look';
var myWorld = new THREE.Group(); scene.add(myWorld); myWorld.visible = false;
var MAX_MY_HOUSES = 40;
var personal = { houses: [], chopped: [] };
var selectedHouse = -1;
var toolRay = new THREE.Raycaster();

// кольцо выделения дома
var selRing = new THREE.Mesh(new THREE.TorusGeometry(1.05, 0.09, 8, 24), new THREE.MeshBasicMaterial({ color: 0xffd659, transparent: true, opacity: 0.95 }));
selRing.rotation.x = Math.PI / 2; selRing.position.y = 0.22; selRing.visible = false; scene.add(selRing);

function loadPersonal() {
  try { var d = JSON.parse(localStorage.getItem(WORLD_KEY) || 'null'); if (d) personal = { houses: d.houses || [], chopped: d.chopped || [] }; } catch (e) {}
}
function savePersonal() { try { localStorage.setItem(WORLD_KEY, JSON.stringify(personal)); } catch (e) {} }

function migrateHouse(h) {
  if (h && !h.t) {
    var conv = ['cottage', 'brick', 'classic', 'log', 'victorian', 'snowy'];
    h.t = conv[(h.ci || 0) % conv.length];
  }
  return h;
}
function rebuildMyHouses() {
  while (myWorld.children.length) myWorld.remove(myWorld.children[0]);
  millBlades = millBlades.filter(function () { return false; }); // пересоздаём заново
  // NB: старые blades уничтожаются вместе с группами, список чистим полностью
  personal.houses = personal.houses.map(migrateHouse);
  personal.houses.forEach(function (h) {
    var builder = MY_BUILDERS[h.t] || MY_BUILDERS.cottage;
    var g = builder();
    g.position.set(h.x, 0, h.z); g.rotation.y = h.rot || 0; g.scale.setScalar(h.s || 1);
    g.userData.houseType = h.t;
    if (h.paint) {
      g.traverse(function (m) { if (m.isMesh && m.userData.paintable) m.material.color.setHex(h.paint); });
    }
    myWorld.add(g);
  });
  baseTreeGroups.forEach(function (g) {
    g.visible = personal.chopped.indexOf(g.userData.treeId) === -1;
  });
}
function subscribed() { try { return localStorage.getItem(SUB_KEY) === '1'; } catch (e) { return false; } }
function setMode(m) {
  mode = m;
  var build = m === 'my';
  myWorld.visible = build;
  baseTreeGroups.forEach(function (g) {
    g.visible = build ? (personal.chopped.indexOf(g.userData.treeId) === -1) : true;
  });
  var buildbar = document.getElementById('buildbar');
  var cta = document.getElementById('cta');
  var storyEl = document.getElementById('story');
  var storyShow = document.getElementById('storyShow');
  var small = window.matchMedia && window.matchMedia('(max-width:640px)').matches;
  if (buildbar) buildbar.style.display = build ? 'flex' : 'none';
  if (cta) cta.style.display = build ? 'none' : 'flex';
  if (storyEl) storyEl.style.display = build ? 'none' : (small ? 'none' : 'block');
  if (storyShow) storyShow.style.display = build ? 'none' : (small ? 'block' : 'none');
  var modeBtn = document.getElementById('modeBtn');
  if (modeBtn) {
    modeBtn.textContent = build ? '🌍' : '🔨';
    modeBtn.title = build ? 'Вернуться в Королевство (смотреть общее)' : 'Мой мир — строить (только для подписчиков)';
  }
  selRing.visible = false; selectedHouse = -1;
  if (!videoMode) { try { localStorage.setItem(MODE_KEY, m); } catch (e) {} }
}
function requestMode(m) {
  if (m === 'my' && !subscribed()) {
    var gate = document.getElementById('gate');
    if (gate) gate.style.display = 'flex';
    return;
  }
  setMode(m);
}
function setTool(t) { currentTool = t; }
function showHouseRing(h) { if (h) { selRing.position.set(h.x, 0.22, h.z); selRing.visible = true; } }
function rotateSelected() {
  // если ничего не выбрано — крутим последний построенный дом
  if (selectedHouse === -1 && personal.houses.length) selectedHouse = personal.houses.length - 1;
  if (selectedHouse === -1) { showToast('Сначала построй дом 🏠'); return; }
  var h = personal.houses[selectedHouse];
  h.rot = (h.rot || 0) + Math.PI / 4;
  savePersonal(); rebuildMyHouses(); showHouseRing(h);
  showToast('Дом повёрнут 🔄');
}
function intersectMyHouse(ray) {
  var bodies = [];
  myWorld.children.forEach(function (g) { g.children.forEach(function (c) { bodies.push(c); }); });
  var hits = ray.intersectObjects(bodies, false);
  if (!hits.length) return null;
  var root = hits[0].object.parent;
  for (var i = 0; i < myWorld.children.length; i++) if (myWorld.children[i] === root) return { index: i, group: root };
  return null;
}
function handleToolTap(e) {
  var rect = canvas.getBoundingClientRect();
  var nx = ((e.clientX - rect.left) / rect.width) * 2 - 1;
  var ny = -((e.clientY - rect.top) / rect.height) * 2 + 1;
  toolRay.setFromCamera({ x: nx, y: ny }, camera);
  var groundPt = (toolRay.intersectObject(groundHit, false)[0] || {}).point || null;

  if (currentTool === 'house') {
    if (!groundPt) return;
    if (Math.hypot(groundPt.x, groundPt.z) > 13.4) { showToast('За островом строить нельзя 😉'); return; }
    if (personal.houses.length >= MAX_MY_HOUSES) { showToast('Лимит — ' + MAX_MY_HOUSES + ' домов'); return; }
    for (var i = 0; i < personal.houses.length; i++) {
      var dx = personal.houses[i].x - groundPt.x, dz = personal.houses[i].z - groundPt.z;
      if (dx * dx + dz * dz < 0.8) { showToast('Тут тесно — выбери другое место'); return; }
    }
    personal.houses.push({ t: pendingHouseType || 'cottage', x: groundPt.x, z: groundPt.z, rot: Math.random() * 6.28, s: 0.85 + Math.random() * 0.4 });
    savePersonal(); rebuildMyHouses();
    showToast('🏠 Дом построен');
    return;
  }
  if (currentTool === 'chop') {
    var houseHitAxe = intersectMyHouse(toolRay);
    if (houseHitAxe) {
      if (window.confirm('Срубить этот дом? Потом можно построить другой.')) {
        personal.houses.splice(houseHitAxe.index, 1);
        savePersonal(); rebuildMyHouses(); selRing.visible = false; selectedHouse = -1;
        showToast('🪓 Дом срублен');
      }
      return;
    }
    var visTrees = baseTreeGroups.filter(function (g) { return g.visible; });
    var tHit = toolRay.intersectObjects(visTrees, true)[0];
    if (tHit) {
      var obj = tHit.object, g2 = null;
      while (obj) { if (obj.userData && obj.userData.baseTree) { g2 = obj; break; } obj = obj.parent; }
      if (g2) {
        if (window.confirm('Срубить это дерево?')) {
          personal.chopped.push(g2.userData.treeId); g2.visible = false;
          savePersonal(); showToast('🪓 Дерево срублено');
        }
      }
      return;
    }
    showToast('Тапни по дереву или дому');
    return;
  }
  if (currentTool === 'paint') {
    var houseHitPaint = intersectMyHouse(toolRay);
    if (houseHitPaint) {
      paintTarget = houseHitPaint.index;
      if (window.openPaintMenu) window.openPaintMenu();
    } else {
      showToast('Тапни по дому, чтобы покрасить');
    }
    return;
  }
  if (currentTool === 'move') {
    var houseHit = intersectMyHouse(toolRay);
    if (selectedHouse === -1) {
      if (houseHit) { selectedHouse = houseHit.index; showHouseRing(personal.houses[selectedHouse]); showToast('📦 Куда перенести? Тапни по земле'); }
      else showToast('Тапни по своему дому');
      return;
    }
    if (groundPt) {
      if (Math.hypot(groundPt.x, groundPt.z) > 13.4) { showToast('За островом строить нельзя 😉'); return; }
      personal.houses[selectedHouse].x = groundPt.x; personal.houses[selectedHouse].z = groundPt.z;
      savePersonal(); rebuildMyHouses(); selRing.visible = false; selectedHouse = -1;
      showToast('Дом перенесён');
    }
    return;
  }
}
(function wireBuildUI() {
  var modeBtn = document.getElementById('modeBtn');
  if (modeBtn) modeBtn.addEventListener('click', function () { requestMode(mode === 'my' ? 'kingdom' : 'my'); });
  var gate = document.getElementById('gate');
  var gateOk = document.getElementById('gateOk');
  var gateCancel = document.getElementById('gateCancel');
  if (gateOk) gateOk.addEventListener('click', function () {
    try { localStorage.setItem(SUB_KEY, '1'); } catch (e) {}
    if (gate) gate.style.display = 'none';
    setMode('my');
    showToast('🔨 Добро пожаловать в Мой мир!');
  });
  if (gateCancel) gateCancel.addEventListener('click', function () { if (gate) gate.style.display = 'none'; });
  var toolButtons = Array.prototype.slice.call(document.querySelectorAll('#buildbar .toolbtn[data-tool]'));
  toolButtons.forEach(function (b) {
    b.addEventListener('click', function () {
      var tool = b.getAttribute('data-tool');
      if (tool === 'house') { if (window.openHouseMenu) window.openHouseMenu(); return; }
      setTool(tool);
      toolButtons.forEach(function (x) { x.classList.toggle('active', x === b); });
      selectedHouse = -1; selRing.visible = false;
    });
  });
  // каталог домов
  var houseMenu = document.getElementById('houseMenu');
  var houseMenuGrid = document.getElementById('houseMenuGrid');
  var houseMenuClose = document.getElementById('houseMenuClose');
  function closeHouseMenu() { if (houseMenu) houseMenu.style.display = 'none'; }
  window.openHouseMenu = function () {
    if (!houseMenuGrid) return;
    if (!houseMenuGrid.children.length) {
      MY_HOUSE_TYPES.forEach(function (t) {
        var b = document.createElement('button');
        b.className = 'hm-item';
        b.innerHTML = '<span>' + t.icon + '</span><small>' + t.name + '</small>';
        b.addEventListener('click', function () {
          pendingHouseType = t.id;
          setTool('house');
          toolButtons.forEach(function (x) { x.classList.toggle('active', x.getAttribute('data-tool') === 'house'); });
          closeHouseMenu();
          showToast('Тапни по острову — построишь «' + t.name + '»');
        });
        houseMenuGrid.appendChild(b);
      });
    }
    houseMenu.style.display = 'flex';
  };
  if (houseMenuClose) houseMenuClose.addEventListener('click', closeHouseMenu);
  if (houseMenu) houseMenu.addEventListener('click', function (e) { if (e.target === houseMenu) closeHouseMenu(); });
  // меню покраски
  var paintMenu = document.getElementById('paintMenu');
  var paintGrid = document.getElementById('paintGrid');
  var paintClose = document.getElementById('paintClose');
  window.openPaintMenu = function () { if (paintMenu) paintMenu.style.display = 'flex'; };
  var SWATCHES = [
    // красные / оранжевые / жёлтые
    0xd64541, 0xc0392b, 0xe67e22, 0xf39c12, 0xf1c40f, 0xffd659, 0xff9d5c, 0xff6b6b,
    // зелёные
    0x2ecc71, 0x27ae60, 0x1abc9c, 0x16a085, 0x51b875, 0x338b62, 0x8bd56e, 0xa5e882,
    // синие / бирюзовые
    0x3498db, 0x2980b9, 0x1f6f8b, 0x4db8e0, 0x9fdcff, 0x5dade2, 0x76d7c4, 0xa9cce3,
    // фиолетовые / розовые / пастельные
    0x9b59b6, 0x8e44ad, 0x5e3a8f, 0xa569bd, 0xe84393, 0xff8fb5, 0xffd1dc, 0xffc6ff,
    // коричневые / нейтральные / металл
    0xa83a32, 0x7b241c, 0x6e4626, 0x8a5a33, 0xb9825a, 0x54341e, 0xf7f3ea, 0x9aa5b1
  ];
  if (paintGrid && !paintGrid.children.length) {
    SWATCHES.forEach(function (c) {
      var b = document.createElement('button');
      b.className = 'paint-swatch';
      b.style.background = '#' + c.toString(16).padStart(6, '0');
      b.setAttribute('aria-label', '#' + c.toString(16).padStart(6, '0'));
      b.addEventListener('click', function () {
        if (paintTarget >= 0 && personal.houses[paintTarget]) {
          personal.houses[paintTarget].paint = c;
          savePersonal(); rebuildMyHouses();
          showToast('🎨 Покрашено');
        }
        paintMenu.style.display = 'none';
      });
      paintGrid.appendChild(b);
    });
  }
  if (paintClose) paintClose.addEventListener('click', function () { paintMenu.style.display = 'none'; });
  if (paintMenu) paintMenu.addEventListener('click', function (e) { if (e.target === paintMenu) paintMenu.style.display = 'none'; });

  var rotateBtn = document.getElementById('rotateBtn');
  if (rotateBtn) rotateBtn.addEventListener('click', rotateSelected);
  var clearBtn = document.getElementById('clearBtn');
  if (clearBtn) clearBtn.addEventListener('click', function () {
    if (!personal.houses.length && !personal.chopped.length) { showToast('Тут и так пусто'); return; }
    if (window.confirm('Очистить твой мир? Дома и рубка исчезнут (только на этом устройстве).')) {
      personal = { houses: [], chopped: [] };
      savePersonal(); rebuildMyHouses(); selRing.visible = false; selectedHouse = -1;
      showToast('Мой мир очищен');
    }
  });
})();
if (videoMode) {
  // Не читать, не изменять и не показывать личные постройки при съёмке общего мира.
  setMode('kingdom');
} else {
  try { loadPersonal(); rebuildMyHouses(); } catch (e) {}
  try {
    var savedMode = localStorage.getItem(MODE_KEY) || 'kingdom';
    setMode(savedMode === 'my' && subscribed() ? 'my' : 'kingdom');
  } catch (e) { setMode('kingdom'); }
}

// ---------- копирование ника ----------
var copyBtn = document.getElementById('copyBtn');
copyBtn.addEventListener('click', function () {
  var done = function () { copyBtn.textContent = 'Скопировано ✓'; setTimeout(function () { copyBtn.textContent = 'Копировать ' + HANDLE; }, 1600); };
  if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(HANDLE).then(done, done);
  else done();
});

// ---------- ресайз и цикл ----------
function resize() {
  var w = window.innerWidth, h = window.innerHeight;
  var aspect = w / h;
  // на портрете расширяем вертикальный угол: иначе остров шире экрана и режется по бокам
  var tan20 = 0.36397; // tan(20°), половина базового fov 40°
  camera.fov = aspect >= 1 ? 40 : Math.min(75, 2 * Math.atan(tan20 / aspect) * 57.29578);
  renderer.setSize(w, h); // канвас растягивается и по атрибутам, и по CSS
  camera.aspect = aspect;
  // радиус, при котором остров (R≈16) виден целиком по обеим осям
  var R = 16;
  var halfTan = Math.tan((camera.fov * Math.PI / 180) / 2);
  var fit = Math.max(R / halfTan, R / (halfTan * aspect)) + 1.5;
  if (orbit.radius < fit) orbit.radius = fit;
  homeView.radius = Math.max(22, fit);
  camera.updateProjectionMatrix();
}
window.addEventListener('resize', resize);
resize();

var clock = new THREE.Clock();
var t0 = 0;
function animate(videoTime, videoStep) {
  if (!videoMode) requestAnimationFrame(animate);
  var dt = videoMode ? (videoStep || 0) : clock.getDelta();
  if (videoMode) t0 = videoTime || 0; else t0 += dt;

  if (videoMode) {
    var shot = window.VideoTimeline.frame(t0, count);
    // Visualize planned stages only in the isolated video mode. Never change the
    // real counter, personal world, or the normal site state.
    var visualCount = shot.previewCount === null ? count : Math.max(count, shot.previewCount);
    gFire.visible = visualCount >= 1010;
    gLamps.visible = visualCount >= 1050;
    gShield.visible = visualCount >= 1100;
    gRiver.visible = visualCount >= 1250;
    gWall.visible = visualCount >= 1500;
    gSecond.visible = visualCount >= 2000;
    orbit.theta = shot.theta; orbit.phi = shot.phi; orbit.radius = shot.radius;
    orbit.target.set(shot.target[0], shot.target[1], shot.target[2]);
    window.updateVideoOverlay(shot, count);
  } else if (resetting) {
    orbit.theta += (homeView.theta - orbit.theta) * 0.07;
    orbit.phi += (homeView.phi - orbit.phi) * 0.07;
    orbit.radius += (homeView.radius - orbit.radius) * 0.07;
    orbit.target.lerp(homeView.target, 0.07);
    if (Math.abs(orbit.radius - homeView.radius) < 0.15 && Math.abs(orbit.phi - homeView.phi) < 0.01) resetting = false;
  } else if (autoRotate) orbit.theta += dt * 0.09;
  if (keys['KeyA'] || keys['ArrowLeft']) orbit.theta += dt * 1.4;
  if (keys['KeyD'] || keys['ArrowRight']) orbit.theta -= dt * 1.4;
  if (keys['KeyW'] || keys['ArrowUp']) orbit.radius = Math.max(MIN_R, orbit.radius - dt * 9);
  if (keys['KeyS'] || keys['ArrowDown']) orbit.radius = Math.min(MAX_R, orbit.radius + dt * 9);

  applyCamera();

  // Владыка парит и слегка покачивается
  if (vladSprite) {
    vladSprite.position.y = 2.05 + Math.sin(t0 * 2.1) * 0.12;
    vladSprite.material.rotation = Math.sin(t0 * 1.4) * 0.05;
  }
  if (ninSprite) ninSprite.position.y = 1.55 + Math.sin(t0 * 1.15 + 1) * 0.02;

  // костёр: пламя дышит, искры поднимаются
  if (gFire.visible && fireFlame) {
    fireFlame.scale.y = 1 + Math.sin(t0 * 9) * 0.14;
    fireLight.intensity = (night ? 1.6 : 1.15) + Math.sin(t0 * 11) * 0.22;
    var sparks = gFire.userData.sparks, pts = gFire.getObjectByName('sparks');
    if (pts) {
      var arr = pts.geometry.attributes.position.array;
      for (var i = 0; i < sparks.length; i++) {
        var s = sparks[i];
        s.y += dt * s.s; if (s.y > 1.6) { s.y = 0; s.a = Math.random() * 6.28; }
        arr[i * 3] = Math.cos(s.a) * (0.25 + s.y * 0.35);
        arr[i * 3 + 1] = 0.6 + s.y * 1.5;
        arr[i * 3 + 2] = Math.sin(s.a) * (0.25 + s.y * 0.35) + 0.8;
      }
      pts.geometry.attributes.position.needsUpdate = true;
    }
  }
  // второй остров мягко покачивается
  if (gSecond.visible) {
    gSecond.position.y = 11.5 + Math.sin(t0 * 0.8 + 2) * 0.35;
    gSecond.rotation.y = Math.sin(t0 * 0.22) * 0.06;
  }
  clouds.forEach(function (c, i) {
    c.position.x += dt * (0.14 + i * 0.03);
    if (c.position.x > 34) c.position.x = -34;
  });

  // далёкие острова покачиваются
  islets.forEach(function (g) {
    g.position.y = g.userData.baseY + Math.sin(t0 * 0.7 + g.userData.ph) * 0.45;
    g.rotation.y = Math.sin(t0 * 0.18 + g.userData.ph) * 0.08;
  });
  // бабочки порхают
  butterflies.forEach(function (g, i) {
    var u = g.userData, tb = t0 * 0.55 + u.ph;
    g.position.set(u.cx + Math.cos(tb) * u.r, 1.15 + Math.sin(t0 * 1.7 + i) * 0.35,
                   u.cz + Math.sin(tb) * u.r);
    var flap = Math.sin(t0 * 9 + i * 2) * 0.75;
    u.w1.rotation.y = flap; u.w2.rotation.y = -flap;
  });
  // птицы кружат
  birds.forEach(function (g) {
    var u = g.userData, a = t0 * u.sp + u.ph;
    g.position.set(Math.cos(a) * u.r, u.h + Math.sin(t0 * 0.8 + u.ph) * 0.5, Math.sin(a) * u.r);
    g.rotation.y = -a;
  });
  // деревья едва заметно колышутся
  for (var si = 0; si < swayTrees.length; si++) {
    var st = swayTrees[si];
    st.rotation.z = Math.sin(t0 * 0.55 + st.userData.ph) * 0.015;
    st.rotation.x = Math.cos(t0 * 0.42 + st.userData.ph * 1.7) * 0.012;
  }
  // искры мерцают
  sparklePts.material.opacity = 0.45 + Math.sin(t0 * 2.2) * 0.35;
  // кольцо выбранного дома пульсирует
  if (selRing.visible) { var sp2 = 1 + Math.sin(t0 * 4) * 0.1; selRing.scale.set(sp2, sp2, sp2); }
  // лопасти мельниц крутятся
  for (var mi = 0; mi < millBlades.length; mi++) millBlades[mi].hub.rotation.z = t0 * millBlades[mi].speed;

  renderer.render(scene, camera);
}

// ---------- старт ----------
applyStages(false);
applyDayNight();
var loading = document.getElementById('loading');
loading.style.opacity = '0';
setTimeout(function () { loading.style.display = 'none'; }, 550);
if (videoMode) {
  window.renderVideoFrame = function (time, step) { animate(time, step); };
  animate(0, 0);
  window.videoReady = true;
} else {
  animate();
}
})();
