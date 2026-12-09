"""
Topological data analysis for Lesson 5, from scratch (numpy only), kept apart from the drawing code.

  Vietoris-Rips complex   R_eps: a simplex for every set of points whose pairwise distances are all <= eps
  boundary over Z/2       d[a,b] = a + b,  d[a,b,c] = [b,c] + [a,c] + [a,b],  and d(d(x)) = 0
  Betti numbers           b_k = dim ker d_k - rank d_{k+1}    (b0 pieces, b1 loops, b2 voids)
  Euler characteristic    chi = V - E + F = b0 - b1 + b2
  persistence             add simplices in order of the scale at which they appear and record when each
                          piece/loop is born and when it dies (the standard column-reduction algorithm)

Images (the second half of the lesson):
  cubical complex         keep every pixel at least as bright as eps; each kept pixel is a closed unit square,
                          so kept pixels touching at an edge OR a corner are joined (8-connectivity, the
                          "T-construction"); a hole is a dark region sealed off from the outside, and dark
                          pixels only join through edges (4-connectivity), so a diagonal gap can't leak
  Euler characteristic    chi = V - E + F of the union of squares = b0 - b1  (no voids in the plane)
  Betti curves            eps -> b0(eps), b1(eps);  b_k(eps) = number of barcode bars that contain eps
"""
from __future__ import annotations

from itertools import combinations

import numpy as np


# ---------------------------------------------------------------------------
# point clouds
# ---------------------------------------------------------------------------
def noisy_circle(n=40, r=1.0, noise=0.08, seed=1, center=(0.0, 0.0)):
    rng = np.random.default_rng(seed)
    t = np.sort(rng.uniform(0, 2 * np.pi, n))
    pts = np.c_[np.cos(t), np.sin(t)] * r + rng.normal(0, noise, (n, 2))
    return pts + np.asarray(center)


def blobs(centers, n_each=10, spread=0.12, seed=2):
    rng = np.random.default_rng(seed)
    return np.vstack([rng.normal(c, spread, (n_each, 2)) for c in centers])


def pairwise(pts):
    d = pts[:, None, :] - pts[None, :, :]
    return np.sqrt((d ** 2).sum(-1))


# ---------------------------------------------------------------------------
# Rips complex at one scale, and Betti numbers by linear algebra over Z/2
# ---------------------------------------------------------------------------
def rips(pts, eps, max_dim=2):
    D = pairwise(pts)
    n = len(pts)
    edges = [(i, j) for i, j in combinations(range(n), 2) if D[i, j] <= eps]
    tris = []
    if max_dim >= 2:
        nb = {i: set() for i in range(n)}
        for i, j in edges:
            nb[i].add(j); nb[j].add(i)
        for i, j in edges:
            for k in nb[i] & nb[j]:
                if k > j:
                    tris.append((i, j, k))
    return list(range(n)), edges, tris


def boundary_matrix(faces, simplices):
    """Rows: (k-1)-simplices, columns: k-simplices, entries 0/1 (mod 2)."""
    index = {f: r for r, f in enumerate(faces)}
    M = np.zeros((len(faces), len(simplices)), dtype=np.uint8)
    for c, s in enumerate(simplices):
        for f in combinations(s, len(s) - 1):
            M[index[f if len(f) > 1 else f[0]], c] = 1
    return M


def rank_mod2(M):
    M = M.copy() % 2
    rows, cols = M.shape
    r = 0
    for c in range(cols):
        pivot = next((i for i in range(r, rows) if M[i, c]), None)
        if pivot is None:
            continue
        M[[r, pivot]] = M[[pivot, r]]
        for i in range(rows):
            if i != r and M[i, c]:
                M[i] ^= M[r]
        r += 1
        if r == rows:
            break
    return r


def betti(vertices, edges, tris):
    d1 = boundary_matrix(vertices, edges) if edges else np.zeros((len(vertices), 0), np.uint8)
    d2 = boundary_matrix(edges, tris) if tris else np.zeros((len(edges), 0), np.uint8)
    r1, r2 = rank_mod2(d1), rank_mod2(d2)
    b0 = len(vertices) - r1
    b1 = (len(edges) - r1) - r2
    return b0, b1


# ---------------------------------------------------------------------------
# persistence of a Rips filtration (dimensions 0 and 1)
# ---------------------------------------------------------------------------
def rips_persistence(pts, max_eps):
    """
    Barcodes for H0 (pieces) and H1 (loops) of the Rips filtration up to max_eps.
    Returns {0: [(birth, death), ...], 1: [(birth, death), ...]}; death = inf if still alive.
    """
    D = pairwise(pts)
    n = len(pts)
    simplices = [((i,), 0.0) for i in range(n)]
    for i, j in combinations(range(n), 2):
        if D[i, j] <= max_eps:
            simplices.append(((i, j), D[i, j]))
    edge_ok = {s for s, _ in simplices if len(s) == 2}
    for i, j, k in combinations(range(n), 3):
        if (i, j) in edge_ok and (i, k) in edge_ok and (j, k) in edge_ok:
            simplices.append(((i, j, k), max(D[i, j], D[i, k], D[j, k])))
    simplices.sort(key=lambda s: (s[1], len(s[0])))
    index = {s: k for k, (s, _) in enumerate(simplices)}
    cols = []
    for s, _ in simplices:
        cols.append(sorted((index[f if len(f) > 1 else (f[0],)] for f in combinations(s, len(s) - 1)), reverse=True)
                    if len(s) > 1 else [])
    low_of = {}
    pairs = {0: [], 1: []}
    paired = set()
    for j, col in enumerate(cols):
        col = set(col)
        while col:
            low = max(col)
            if low not in low_of:
                break
            col ^= set(cols[low_of[low]])
        cols[j] = sorted(col, reverse=True)
        if col:
            low = max(col)
            low_of[low] = j
            dim = len(simplices[low][0]) - 1
            b, d = simplices[low][1], simplices[j][1]
            if d > b and dim in pairs:
                pairs[dim].append((b, d))
            paired.update((low, j))
    for k, (s, v) in enumerate(simplices):
        dim = len(s) - 1
        if k not in paired and dim in pairs:
            pairs[dim].append((v, np.inf))
    return pairs


def betti_at(pairs, eps):
    return {k: sum(1 for b, d in v if b <= eps < d) for k, v in pairs.items()}


# ---------------------------------------------------------------------------
# small exact complexes for the "counting" scenes
# ---------------------------------------------------------------------------
def euler(V, E, F):
    return V - E + F


def torus_grid(m=3):
    """A triangulated torus from an m x m grid with opposite sides glued."""
    idx = lambda i, j: (i % m) * m + (j % m)  # noqa: E731
    edges, tris = set(), set()
    for i in range(m):
        for j in range(m):
            a, b, c, d = idx(i, j), idx(i + 1, j), idx(i, j + 1), idx(i + 1, j + 1)
            for e in [(a, b), (a, c), (a, d)]:
                edges.add(tuple(sorted(e)))
            tris.add(tuple(sorted((a, b, d)))); tris.add(tuple(sorted((a, c, d))))
    return list(range(m * m)), sorted(edges), sorted(tris)


if __name__ == "__main__":
    print("cube", euler(8, 12, 6), "tetrahedron", euler(4, 6, 4), "octahedron", euler(6, 12, 8))
    V, E, T = torus_grid(3)
    print("torus grid V E F", len(V), len(E), len(T), "chi", euler(len(V), len(E), len(T)), "betti", betti(V, E, T))
    sq_v, sq_e = [0, 1, 2, 3], [(0, 1), (1, 2), (2, 3), (0, 3)]
    print("square betti", betti(sq_v, sq_e, []))
    print("filled square betti", betti(sq_v, sq_e + [(0, 2)], [(0, 1, 2), (0, 2, 3)]))
    pts = noisy_circle()
    pairs = rips_persistence(pts, 1.6)
    h1 = sorted(pairs[1], key=lambda p: p[0] - p[1])
    print("H1 bars (longest first):", [(round(b, 3), round(d, 3)) for b, d in h1[:4]], "count", len(h1))
    print("H0 infinite:", sum(1 for b, d in pairs[0] if d == np.inf))
    for e in (0.2, 0.4, 0.8, 1.5):
        V, E, T = rips(pts, e)
        print(f"eps {e}: direct betti {betti(V, E, T)} persistence {betti_at(pairs, e)}")


# ---------------------------------------------------------------------------
# images: threshold a brightness grid, count pieces and holes, draw Betti curves
# ---------------------------------------------------------------------------
N8 = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
N4 = [(-1, 0), (1, 0), (0, -1), (0, 1)]


def _components(mask, nbrs):
    """Label the True cells of a boolean grid by connectivity (iterative flood fill). Returns (labels, count)."""
    H, W = mask.shape
    lab = -np.ones((H, W), int)
    n = 0
    for i in range(H):
        for j in range(W):
            if mask[i, j] and lab[i, j] < 0:
                stack = [(i, j)]
                lab[i, j] = n
                while stack:
                    a, b = stack.pop()
                    for da, db in nbrs:
                        x, y = a + da, b + db
                        if 0 <= x < H and 0 <= y < W and mask[x, y] and lab[x, y] < 0:
                            lab[x, y] = n
                            stack.append((x, y))
                n += 1
    return lab, n


def betti_image(mask):
    """(b0, b1) of the kept pixels: pieces are 8-connected; holes are 4-connected dark regions that
    don't reach the border (in the plane, every bounded dark region is exactly one independent loop)."""
    mask = np.asarray(mask, bool)
    _, b0 = _components(mask, N8)
    dark = np.pad(~mask, 1, constant_values=True)        # a dark frame: everything outside is one region
    lab, n = _components(dark, N4)
    return b0, n - 1


def euler_image(mask):
    """V - E + F of the union of closed unit squares, one per kept pixel, counted directly."""
    m = np.pad(np.asarray(mask, bool), 1)
    F = int(m.sum())
    # a grid vertex is used if any of the 4 squares around it is kept; likewise for edges
    V = int((m[:-1, :-1] | m[:-1, 1:] | m[1:, :-1] | m[1:, 1:]).sum())
    E = int((m[:-1, :] | m[1:, :]).sum() + (m[:, :-1] | m[:, 1:]).sum())
    return V - E + F


def betti_curves(img, eps_values):
    """b0(eps) and b1(eps) for the sets {pixel >= eps}."""
    out = np.array([betti_image(img >= e) for e in eps_values])
    return out[:, 0], out[:, 1]


def h0_bars(img):
    """Pieces as eps sweeps DOWN from the brightest pixel (union-find, elder rule).
    A piece is born at its brightest pixel b and dies at the level d where it merges into an older
    (brighter) piece; it is present for every eps in (d, b].  The last piece never dies (d = -inf)."""
    H, W = img.shape
    order = np.argsort(-img, axis=None, kind="stable")
    parent = -np.ones(H * W, int)
    peak = np.zeros(H * W)

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    bars = []
    for idx in order:
        i, j = divmod(int(idx), W)
        v = img[i, j]
        parent[idx], peak[idx] = idx, v
        for di, dj in N8:
            x, y = i + di, j + dj
            if 0 <= x < H and 0 <= y < W and parent[x * W + y] >= 0:
                a, b = find(idx), find(x * W + y)
                if a == b:
                    continue
                young, old = (a, b) if peak[a] < peak[b] else (b, a)
                if peak[young] > v:                   # a real piece dies here
                    bars.append((peak[young], v))
                parent[young] = old
    bars.append((img.max(), -np.inf))
    return sorted(bars, key=lambda p: -(p[0] - p[1]))


def night_lights(n=48, seed=7, towns=11):
    """An invented night-time brightness image on [0, 1]^2 (no real place): a layered city with a bright
    core, residential neighbourhoods and a dim fringe; a ring road around a dark park; a lake; dim towns
    scattered over dark land; and one small, very bright site.  Values are clipped to [0, 1]."""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:n, 0:n] / (n - 1)
    g = lambda cx, cy, s: np.exp(-((x - cx) ** 2 + (y - cy) ** 2) / (2 * s * s))   # noqa: E731
    cx, cy = 0.40, 0.52
    img = 0.20 * g(cx, cy, 0.17)                                       # dim fringe
    for k in range(6):                                                 # neighbourhoods
        a = 2 * np.pi * k / 6 + 0.3
        img += 0.30 * g(cx + 0.15 * np.cos(a), cy + 0.15 * np.sin(a), 0.036)
    for dx, dy, h in [(0, 0, 0.45), (0.035, 0.02, 0.38), (-0.03, -0.025, 0.36)]:
        img += h * g(cx + dx, cy + dy, 0.022)                            # bright core
    r = np.hypot(x - 0.66, y - 0.70)                                   # ring road round a park
    img += 0.36 * np.exp(-((r - 0.075) ** 2) / (2 * 0.016 ** 2))
    img *= np.where(r < 0.055, 0.0, 1.0)
    img *= np.where(np.hypot(x - 0.24, y - 0.38) < 0.04, 0.0, 1.0)      # a lake
    pts = []
    while len(pts) < towns:                                            # dim towns on dark land
        p = rng.uniform(0.06, 0.94, 2)
        if np.hypot(p[0] - cx, p[1] - cy) > 0.33 and np.hypot(p[0] - 0.66, p[1] - 0.70) > 0.2 \
                and all(np.hypot(*(p - q)) > 0.12 for q in pts):
            pts.append(p)
    for p in pts:
        img += rng.uniform(0.10, 0.22) * g(p[0], p[1], 0.016)
    img += 0.95 * g(40 / 47, 7 / 47, 0.013)                                 # one very bright site
    img += rng.normal(0, 0.002, img.shape)
    return np.clip(img, 0, 1), np.array(pts)
