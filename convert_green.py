from PIL import Image
import numpy as np

SRC = "/home/user/attachments/rs.jpeg"
OUT = "/home/user/output/rs_green.png"

img = Image.open(SRC).convert("RGB")
arr = np.array(img, dtype=np.float32) / 255.0
r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]

# Vectorized RGB -> HSV
mx = arr.max(axis=-1)
mn = arr.min(axis=-1)
diff = mx - mn

# Hue
hue = np.zeros_like(mx)
mask = diff > 1e-6
rm = (mx == r) & mask
gm = (mx == g) & mask & ~rm
bm = (mx == b) & mask & ~rm & ~gm
hue[rm] = ((g[rm] - b[rm]) / diff[rm]) % 6.0
hue[gm] = ((b[gm] - r[gm]) / diff[gm]) + 2.0
hue[bm] = ((r[bm] - g[bm]) / diff[bm]) + 4.0
hue = hue / 6.0  # 0..1

sat = np.where(mx > 1e-6, diff / np.maximum(mx, 1e-6), 0.0)
val = mx

# Shift colored (non-grey/non-black) pixels to green hue (120 deg = 1/3)
colored = sat > 0.05
hue[colored] = 1.0 / 3.0
# Boost saturation of colored areas so the green reads clearly
sat[colored] = np.clip(sat[colored] * 1.25, 0.0, 1.0)

# Vectorized HSV -> RGB
h6 = (hue * 6.0) % 6.0
i = np.floor(h6).astype(int)
f = h6 - i
p = val * (1.0 - sat)
q = val * (1.0 - sat * f)
t = val * (1.0 - sat * (1.0 - f))

out = np.zeros_like(arr)
for idx, (rr, gg, bb) in enumerate([
    (val, t, p), (q, val, p), (p, val, t),
    (p, q, val), (t, p, val), (val, p, q)]):
    m = i == idx
    out[..., 0][m] = rr[m]
    out[..., 1][m] = gg[m]
    out[..., 2][m] = bb[m]

# Extra green-channel emphasis on lit areas
lit = val > 0.05
out[..., 1][lit] = np.clip(out[..., 1][lit] * 1.1, 0.0, 1.0)

result = (np.clip(out, 0.0, 1.0) * 255).astype(np.uint8)
Image.fromarray(result).save(OUT)

chk = np.array(Image.open(OUT))
m2 = chk.max(2) > 40
print("Saved", OUT, "size", Image.open(OUT).size)
print("non-dark mean RGB", chk[m2].mean(0))
