"""Deterministic grid LiDAR and frontier exploration."""

from collections import deque
from math import sin, cos, radians

W, H = 72, 48
CELL = 0.25
DIRS = (1, W, -1, -W)
FOOTPRINT = (0, *DIRS, W + 1, W - 1, -W + 1, -W - 1)
EDGE = set(d + k for d in DIRS for k in FOOTPRINT) - set(FOOTPRINT)
SCENES = ("Warehouse", "Office", "Switchbacks")
POLICIES = ("Information gain", "Nearest frontier")
LAYOUTS = [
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
]


def world(scene):
    walls = bytearray(W * H)
    border = [(0, 0, W, 1), (0, H - 1, W, 1), (0, 0, 1, H), (W - 1, 0, 1, H)]
    for x, y, w, h in border + LAYOUTS[scene]:
        for row in range(y, y + h):
            start = row * W + x
            walls[start : start + w] = bytes([1]) * w
    return walls


def beam(angle):
    """Grid offsets in the order a ray crosses cell boundaries."""
    x, y = cos(angle), sin(angle)
    dx, dy = abs(1 / x), abs(1 / y)
    a, b = dx / 2, dy / 2
    offset = 0
    while min(a, b) <= 15:
        if a < b:
            offset += 1 if x > 0 else -1
            a += dx
        else:
            offset += W if y > 0 else -W
            b += dy
        yield offset


RAYS = [tuple(beam(radians(i + 0.5))) for i in range(360)]


def safe(grid, p):
    return (
        0 < p % W < W - 1
        and 0 < p // W < H - 1
        and all(grid[p + k] == 1 for k in FOOTPRINT)
    )


def gain(grid, p):
    y, x = divmod(p, W)
    return sum(
        grid.count(0, row * W + max(0, x - 6), row * W + min(W, x + 7))
        for row in range(max(0, y - 6), min(H, y + 7))
    )


def plan(grid, start, nearest):
    """BFS over observed free space. Break ties by discovery order."""
    parent = {start: None}
    queue = deque([(start, 0)])
    best, end = -1, start
    while queue:
        p, distance = queue.popleft()
        for delta in DIRS:
            q = p + delta
            if q not in parent and safe(grid, q):
                parent[q] = p
                queue.append((q, distance + 1))
        if p == start or not any(grid[p + k] == 0 for k in EDGE):
            continue
        if nearest:
            end = p
            break
        score = gain(grid, p) / (10 + distance)
        if score > best:
            best, end = score, p
    route = deque()
    while end != start:
        route.appendleft(end)
        end = parent[end]
    return route


class Mission:
    def __init__(self, scene=0, nearest=False):
        self.scene = scene
        self.nearest = nearest
        self.truth = world(scene)
        self.grid = bytearray(W * H)
        self.p = 6 + 6 * W
        self.track = [self.p]
        self.route = deque()
        self.scan()

    def scan(self):
        self.grid[self.p] = 1
        self.ends = []
        for ray in RAYS:
            for offset in ray:
                q = self.p + offset
                self.grid[q] = 1 + self.truth[q]
                if self.truth[q]:
                    break
            self.ends.append(q)
        if not self.route:
            self.route = plan(self.grid, self.p, self.nearest)

    def step(self):
        if not self.route:
            return False
        self.p = self.route.popleft()
        self.track.append(self.p)
        self.scan()
        return True

    @property
    def coverage(self):
        return 100 * self.grid.count(1) / self.truth.count(0)

    @property
    def distance(self):
        return CELL * (len(self.track) - 1)

    def export(self):
        return dict(
            scene=SCENES[self.scene],
            planner=POLICIES[self.nearest],
            width=W,
            height=H,
            metersPerCell=CELL,
            coveragePercent=self.coverage,
            map=list(self.grid),
            track=self.track.copy(),
            route=list(self.route),
        )
