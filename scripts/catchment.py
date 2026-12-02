# The catchment above a point on the Plotlay terrain (raw/dem_camphill.json, zoom 14, about 4.2 m cells): hollows filled
# (priority flood), then D8 steepest descent; every cell whose path passes within `snap` cells of the point counts.
# python3 catchment.py lat lng [snap]  -> area in hectares, and raw/catchment_<lat>_<lng>.json (the cells as lat/lng)
import json, math, sys, heapq
import numpy as np
d = json.load(open('raw/dem_camphill.json')); H = np.array(d['heights'], float).reshape(d['h'], d['w'])
k = d['ts'] * 2 ** d['z']; lat0, lng0 = float(sys.argv[1]), float(sys.argv[2]); snap = int(sys.argv[3]) if len(sys.argv) > 3 else 2
def gpx(lat, lng): si = math.sin(math.radians(lat)); return ((lng + 180) / 360 * k, (0.5 - math.log((1 + si) / (1 - si)) / (4 * math.pi)) * k)
def ll(px, py): return math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * py / k)))), px / k * 360 - 180
mpp = 156543.03392 * math.cos(math.radians(lat0)) / 2 ** d['z'] * 256 / d['ts']
h, w = H.shape; F = H.copy(); seen = np.zeros_like(H, bool); pq = []
for i in range(h):
    for j in (0, w - 1): heapq.heappush(pq, (F[i, j], i, j)); seen[i, j] = True
for j in range(w):
    for i in (0, h - 1):
        if not seen[i, j]: heapq.heappush(pq, (F[i, j], i, j)); seen[i, j] = True
N8 = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
eps = 1e-4
while pq:
    z, i, j = heapq.heappop(pq)
    for di, dj in N8:
        a, b = i + di, j + dj
        if 0 <= a < h and 0 <= b < w and not seen[a, b]:
            seen[a, b] = True; F[a, b] = max(F[a, b], z + eps); heapq.heappush(pq, (F[a, b], a, b))
down = -np.ones((h, w), int)
for i in range(1, h - 1):
    for j in range(1, w - 1):
        best, bi = 0, -1
        for n, (di, dj) in enumerate(N8):
            s = (F[i, j] - F[i + di, j + dj]) / math.hypot(di, dj)
            if s > best: best, bi = s, (i + di) * w + j + dj
        down[i, j] = bi
px, py = gpx(lat0, lng0); ci, cj = int(py - d['y0']), int(px - d['x0'])
target = set((ci + a) * w + cj + b for a in range(-snap, snap + 1) for b in range(-snap, snap + 1))
# cells draining into the target: walk up from it
up = {}
for idx in range(h * w):
    t = down.flat[idx]
    if t >= 0: up.setdefault(t, []).append(idx)
basin, stack = set(target), list(target)
while stack:
    for u in up.get(stack.pop(), []):
        if u not in basin: basin.add(u); stack.append(u)
area = len(basin) * mpp * mpp / 1e4
cells = [ll(d['x0'] + (i % w) + 0.5, d['y0'] + (i // w) + 0.5) for i in basin]
# the longest flow path (cells to the target, times the cell size) for a time of concentration
def dist(i):
    n = 0
    while i not in target and i >= 0 and n < 5000: i = down.flat[i]; n += 1
    return n
far = max((dist(i) for i in basin), default=0) * mpp * 1.2
top = max(H.flat[i] for i in basin)
json.dump({'lat': lat0, 'lng': lng0, 'area_ha': round(area, 2), 'cell_m': round(mpp, 2), 'longest_m': round(far), 'top': round(float(top), 1), 'at': round(float(H[ci, cj]), 1), 'cells': [[round(a, 6), round(b, 6)] for a, b in cells]}, open(f'raw/catchment_{lat0}_{lng0}.json', 'w'))
print(f'area {area:.2f} ha, cell {mpp:.2f} m, longest path about {far:.0f} m, from {top:.1f} m to {H[ci, cj]:.1f} m')
