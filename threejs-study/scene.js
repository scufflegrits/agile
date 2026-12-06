import * as THREE from './vendor/three.module.min.js';

const stops = [
  { x: -5.65, kind: 'Trailhead', sprint: 'S-26.13', date: 'Dec 7, 2026', below: true },
  { x: 0.30, kind: 'Sprint', sprint: 'S-27.5', date: 'Apr 26 – May 21, 2027' },
  { x: 5.55, kind: 'Build target', sprint: 'S-27.6', date: 'Jun 18, 2027' },
];

const width = 14.1;
const depth = 6.1;
const bottom = -0.4;
const sheet = document.querySelector('.sheet');
const labels = document.querySelector('#labels');
const host = document.querySelector('#terrain');

function heightAt(x, z) {
  const ridge = 1.22 * Math.exp(-((x - 2.65) ** 2 / 17 + (z + .95) ** 2 / 2.55));
  const hill = .55 * Math.exp(-((x + 3.7) ** 2 / 7 + (z + 1.05) ** 2 / 2.8));
  const shoulder = .43 * Math.exp(-((x - 5.5) ** 2 / 3 + (z - .6) ** 2 / 5));
  return .1 + ridge + hill + shoulder + .038 * Math.sin(x * 2 + z) * Math.cos(z * 2.2);
}

function routeZ(x) {
  return .23 - .14 * x + .55 * Math.sin(x * .94) + .18 * Math.sin(x * 1.7 + .6);
}

function terrainTexture() {
  const canvas = document.createElement('canvas');
  canvas.width = 1024;
  canvas.height = 450;
  const ctx = canvas.getContext('2d');
  const image = ctx.createImageData(canvas.width, canvas.height);
  for (let row = 0; row < canvas.height; row++) {
    const z = (row / (canvas.height - 1) - .5) * depth;
    for (let col = 0; col < canvas.width; col++) {
      const x = (col / (canvas.width - 1) - .5) * width;
      const h = heightAt(x, z);
      const level = h / .13;
      const contour = Math.abs(level - Math.round(level)) < .033 ? 15 : 0;
      const texture = 2.6 * Math.sin(col * 1.36 + row * .51) * Math.sin(row * 2.3);
      const index = 4 * (row * canvas.width + col);
      image.data[index] = 179 + 28 * h + texture - contour;
      image.data[index + 1] = 190 + 14 * h + texture - contour;
      image.data[index + 2] = 154 + 20 * h + texture - contour;
      image.data[index + 3] = 255;
    }
  }
  ctx.putImageData(image, 0, 0);
  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.anisotropy = 8;
  return texture;
}

function makeTerrain(scene) {
  const surface = new THREE.PlaneGeometry(width, depth, 168, 72);
  surface.rotateX(-Math.PI / 2);
  const points = surface.attributes.position;
  for (let i = 0; i < points.count; i++) {
    points.setY(i, heightAt(points.getX(i), points.getZ(i)));
  }
  surface.computeVertexNormals();
  scene.add(new THREE.Mesh(surface, new THREE.MeshLambertMaterial({ map: terrainTexture() })));

  const edges = [
    [[-width / 2, -depth / 2], [width / 2, -depth / 2]],
    [[width / 2, -depth / 2], [width / 2, depth / 2]],
    [[width / 2, depth / 2], [-width / 2, depth / 2]],
    [[-width / 2, depth / 2], [-width / 2, -depth / 2]],
  ];
  const walls = [];
  for (const [[x1, z1], [x2, z2]] of edges) {
    for (let i = 0; i < 100; i++) {
      const a = i / 100;
      const b = (i + 1) / 100;
      const x = THREE.MathUtils.lerp(x1, x2, a), z = THREE.MathUtils.lerp(z1, z2, a);
      const nextX = THREE.MathUtils.lerp(x1, x2, b), nextZ = THREE.MathUtils.lerp(z1, z2, b);
      const topA = [x, heightAt(x, z), z], topB = [nextX, heightAt(nextX, nextZ), nextZ];
      const lowA = [x, bottom, z], lowB = [nextX, bottom, nextZ];
      walls.push(...topA, ...topB, ...lowB, ...topA, ...lowB, ...lowA);
    }
  }
  const wall = new THREE.BufferGeometry();
  wall.setAttribute('position', new THREE.Float32BufferAttribute(walls, 3));
  wall.computeVertexNormals();
  scene.add(new THREE.Mesh(wall, new THREE.MeshLambertMaterial({ color: '#7e856a', side: THREE.DoubleSide })));
}

function trailRibbon(scene, halfWidth, raise, color) {
  const strip = [];
  const samples = [];
  for (let i = 0; i <= 220; i++) {
    const x = THREE.MathUtils.lerp(stops[0].x, stops.at(-1).x, i / 220);
    const z = routeZ(x);
    const slope = (routeZ(x + .01) - routeZ(x - .01)) / .02;
    const length = Math.hypot(slope, 1);
    samples.push([-1, 1].map(side => {
      const px = x - side * halfWidth * slope / length;
      const pz = z + side * halfWidth / length;
      return [px, heightAt(px, pz) + raise, pz];
    }));
  }
  for (let i = 1; i < samples.length; i++) {
    const [a, b] = samples[i - 1], [c, d] = samples[i];
    strip.push(...a, ...b, ...d, ...a, ...d, ...c);
  }
  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute('position', new THREE.Float32BufferAttribute(strip, 3));
  scene.add(new THREE.Mesh(geometry, new THREE.MeshBasicMaterial({ color, side: THREE.DoubleSide })));
}

function labelStop(stop, scene, camera) {
  const z = routeZ(stop.x);
  const y = heightAt(stop.x, z);
  const rim = new THREE.Mesh(new THREE.SphereGeometry(.145, 24, 14),
    new THREE.MeshBasicMaterial({ color: '#fdf5df' }));
  rim.position.set(stop.x, y + .105, z);
  scene.add(rim);
  const dot = new THREE.Mesh(new THREE.SphereGeometry(.104, 24, 14),
    new THREE.MeshBasicMaterial({ color: '#a24e32' }));
  dot.position.set(stop.x, y + .175, z);
  scene.add(dot);
  const position = dot.position.clone().project(camera);
  const left = (position.x + 1) * 50;
  const top = (1 - position.y) * 50;
  const leader = document.createElement('span');
  leader.className = 'leader';
  leader.style.cssText = `left:${left}%;top:${stop.below ? top + 1.1 : top - 6}%;height:4.9%;`;
  const label = document.createElement('div');
  label.className = 'label';
  label.style.cssText = `left:${left}%;top:${stop.below ? top + 5.9 : top - 5.9}%;transform:translate(-50%,${stop.below ? '0' : '-100%'});`;
  label.innerHTML = `<div class="label-box"><span class="kind">${stop.kind}</span><strong>${stop.sprint}</strong><br><span>${stop.date}</span></div>`;
  labels.append(leader, label);
}

function start() {
  const scene = new THREE.Scene();
  scene.background = new THREE.Color('#f2ede1');
  const camera = new THREE.OrthographicCamera(-9, 9, 5.0625, -5.0625, .1, 100);
  camera.position.set(1.35, 12.3, 15);
  camera.lookAt(0, 0, -.96);
  camera.updateMatrixWorld();

  const renderer = new THREE.WebGLRenderer({ antialias: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  host.append(renderer.domElement);
  scene.add(new THREE.HemisphereLight('#fff9e6', '#61745c', 2.45));
  const sun = new THREE.DirectionalLight('#fff1ce', 1.9);
  sun.position.set(-7, 8, -3);
  scene.add(sun);

  makeTerrain(scene);
  trailRibbon(scene, .085, .029, '#fff5dc');
  trailRibbon(scene, .038, .044, '#a65538');
  for (const stop of stops) labelStop(stop, scene, camera);

  function paint() {
    renderer.setSize(sheet.clientWidth, sheet.clientHeight, false);
    renderer.render(scene, camera);
  }
  paint();
  new ResizeObserver(paint).observe(sheet);
  sheet.dataset.render = 'webgl';
}

try {
  start();
} catch (error) {
  console.warn('Using the saved trail image because the scene could not render.', error);
  host.hidden = true;
  labels.hidden = true;
  document.querySelector('header').hidden = true;
  document.querySelector('footer').hidden = true;
  const fallback = document.querySelector('#fallback');
  fallback.src = './trail-study.png';
  fallback.hidden = false;
  sheet.dataset.render = 'image';
}
