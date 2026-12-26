const W = 72,
  H = 48,
  N = W * H,
  dirs = [1, W, -1, -W];
const layouts = [
  [
    [11, 7, 5, 14],
    [11, 27, 5, 14],
    [25, 7, 5, 14],
    [25, 27, 5, 14],
    [40, 7, 5, 14],
    [40, 27, 5, 14],
    [55, 7, 5, 14],
    [55, 27, 5, 14],
  ],
  [
    [20, 0, 2, 19],
    [20, 26, 2, 22],
    [0, 30, 13, 2],
    [30, 15, 42, 2],
    [46, 16, 2, 12],
    [46, 35, 2, 13],
    [32, 27, 4, 8],
    [55, 23, 9, 6],
    [36, 0, 2, 8],
  ],
  [
    [4, 11, 57, 2],
    [12, 23, 59, 2],
    [1, 35, 60, 2],
    [26, 5, 5, 6],
    [43, 25, 5, 5],
    [20, 40, 5, 7],
  ],
];
function world(id) {
  const grid = new Uint8Array(N);
  for (const [x, y, w, h] of [
    [0, 0, W, 1],
    [0, H - 1, W, 1],
    [0, 0, 1, H],
    [W - 1, 0, 1, H],
    ...layouts[id],
  ])
    for (let j = y; j < y + h; j++) grid.fill(1, j * W + x, j * W + x + w);
  return grid;
}
// Precompute each beam's grid crossings, measured from a cell center.
function beam(angle) {
  const x = Math.cos(angle),
    y = Math.sin(angle),
    dx = Math.abs(1 / x),
    dy = Math.abs(1 / y);
  let a = dx / 2,
    b = dy / 2,
    i = 0;
  const cells = [];
  while (Math.min(a, b) <= 15) {
    if (a < b) {
      i += Math.sign(x);
      a += dx;
    } else {
      i += W * Math.sign(y);
      b += dy;
    }
    cells.push(i);
  }
  return cells;
}
const rays = Array.from({ length: 360 }, (_, i) =>
  beam(((i + 0.5) * Math.PI) / 180),
);
const footprint = [0, ...dirs, W + 1, W - 1, -W + 1, -W - 1];
function safe(map, p) {
  return footprint.every((d) => map[p + d] === 1);
}
function plan(map, start, nearest) {
  const parent = new Int32Array(N).fill(-1),
    dist = new Int32Array(N);
  const queue = [start],
    targets = [];
  parent[start] = start;
  let best = -Infinity,
    end = start;
  for (const p of queue) {
    for (const d of dirs) {
      const q = p + d;
      if (parent[q] === -1 && safe(map, q)) {
        parent[q] = p;
        dist[q] = dist[p] + 1;
        queue.push(q);
      }
    }
    if (
      p === start ||
      !dirs.some((d) => footprint.some((k) => map[p + d + k] === 0))
    )
      continue;
    targets.push(p);
    let gain = 0;
    for (let y = -6; y <= 6; y++)
      for (let x = -6; x <= 6; x++) {
        if ((p % W) + x >= 0 && (p % W) + x < W && map[p + y * W + x] === 0)
          gain++;
      }
    const score = nearest ? -dist[p] : gain / (10 + dist[p]);
    if (score > best) {
      best = score;
      end = p;
    }
  }
  const route = [];
  for (let p = end; p !== start; p = parent[p]) route.push(p);
  return { route: route.reverse(), targets };
}
class Mission {
  constructor(id = 0, nearest = false) {
    this.truth = world(id);
    this.map = new Uint8Array(N);
    this.nearest = nearest;
    this.p = 6 + 6 * W;
    this.track = [this.p];
    this.route = [];
    this.scan();
  }
  scan() {
    this.map[this.p] = 1;
    this.ends = rays.map((ray) => {
      let q = this.p;
      for (const offset of ray) {
        q = this.p + offset;
        this.map[q] = this.truth[q] ? 2 : 1;
        if (this.truth[q]) break;
      }
      return q;
    });
    if (!this.route.length)
      Object.assign(this, plan(this.map, this.p, this.nearest));
  }
  step() {
    if (!this.route.length) return false;
    this.p = this.route.shift();
    this.track.push(this.p);
    this.scan();
    return true;
  }
  coverage() {
    return (
      (100 * this.map.filter((v) => v === 1).length) /
      this.truth.filter((v) => !v).length
    );
  }
}
if (typeof module !== "undefined")
  module.exports = { Mission, footprint, dirs, safe };
