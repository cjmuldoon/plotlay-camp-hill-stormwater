# Ground heights for a box from Plotlay's terrain tiles (app.plotlay.io/terrain, Terrarium-encoded WebP, 512 px; in
# Australia the Geoscience Australia 5 m LiDAR DEM through Mapterhorn, CC BY 4.0). Writes a JSON grid in Web Mercator
# pixels at zoom 14: { z, x0, y0 (global pixel of the top-left cell), w, h, heights (row major, top row first) }.
#   python3 dem.py south west north east out.json
import sys, math, json, io, urllib.request
from PIL import Image
import numpy as np
s, w, n, e = map(float, sys.argv[1:5]); out = sys.argv[5]; Z = int(sys.argv[6]) if len(sys.argv) > 6 else 14; TS = 512
def px(lat, lng):
    k = TS * 2 ** Z; si = math.sin(math.radians(lat))
    return ((lng + 180) / 360 * k, (0.5 - math.log((1 + si) / (1 - si)) / (4 * math.pi)) * k)
x0, y0 = px(n, w); x1, y1 = px(s, e)
X0, Y0, X1, Y1 = int(x0), int(y0), int(math.ceil(x1)), int(math.ceil(y1))
H = np.full((Y1 - Y0, X1 - X0), np.nan)
for ty in range(Y0 // TS, (Y1 - 1) // TS + 1):
    for tx in range(X0 // TS, (X1 - 1) // TS + 1):
        url = f'https://app.plotlay.io/terrain/{Z}/{tx}/{ty}.webp'
        req = urllib.request.Request(url, headers={'User-Agent': 'Plotlay showcase build'})
        im = np.array(Image.open(io.BytesIO(urllib.request.urlopen(req).read())).convert('RGB')).astype(float)
        h = im[..., 0] * 256 + im[..., 1] + im[..., 2] / 256 - 32768
        gx0, gy0 = tx * TS, ty * TS
        ax0, ay0, ax1, ay1 = max(gx0, X0), max(gy0, Y0), min(gx0 + TS, X1), min(gy0 + TS, Y1)
        H[ay0 - Y0:ay1 - Y0, ax0 - X0:ax1 - X0] = h[ay0 - gy0:ay1 - gy0, ax0 - gx0:ax1 - gx0]
json.dump({'z': Z, 'ts': TS, 'x0': X0, 'y0': Y0, 'w': X1 - X0, 'h': Y1 - Y0, 'heights': [round(v, 2) for v in H.ravel().tolist()]}, open(out, 'w'))
print(out, H.shape, np.nanmin(H), np.nanmax(H))
