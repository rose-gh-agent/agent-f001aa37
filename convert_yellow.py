import numpy as np
from PIL import Image

# Load image
img = Image.open('/home/user/attachments/rs.jpeg').convert('RGB')
data = np.array(img, dtype=np.float32) / 255.0

# Convert RGB to HSV vectorized
r, g, b = data[:, :, 0], data[:, :, 1], data[:, :, 2]

maxc = np.maximum(np.maximum(r, g), b)
minc = np.minimum(np.minimum(r, g), b)
v = maxc
s = np.where(maxc != 0, (maxc - minc) / maxc, 0)

delta = maxc - minc
h = np.zeros_like(maxc)

mask = delta != 0
# Red max
rm = mask & (maxc == r)
h[rm] = ((g[rm] - b[rm]) / delta[rm]) % 6
# Green max
gm = mask & (maxc == g)
h[gm] = (b[gm] - r[gm]) / delta[gm] + 2
# Blue max
bm = mask & (maxc == b)
h[bm] = (r[bm] - g[bm]) / delta[bm] + 4

h = h / 6.0  # normalize to 0-1

# Shift hue to yellow for non-background pixels
non_bg = (s > 0.05) & (v > 0.05)
h[non_bg] = 0.167  # yellow hue

# Convert HSV back to RGB
h6 = h * 6.0
i = np.floor(h6).astype(int) % 6
f = h6 - np.floor(h6)
p = v * (1 - s)
q = v * (1 - s * f)
t = v * (1 - s * (1 - f))

result = np.zeros_like(data)
for idx, (ri, gi, bi) in enumerate([(v, t, p), (q, v, p), (p, v, t), (p, q, v), (t, p, v), (v, p, q)]):
    mask_i = (i == idx)
    result[:, :, 0][mask_i] = ri[mask_i]
    result[:, :, 1][mask_i] = gi[mask_i]
    result[:, :, 2][mask_i] = bi[mask_i]

# Keep background black
result[~non_bg] = data[~non_bg]

# Save
result_img = Image.fromarray((result * 255).astype(np.uint8), 'RGB')
result_img.save('/home/user/output/rs_yellow.jpeg', quality=95)
print("Done! Saved rs_yellow.jpeg")
print("Shape:", data.shape)
print("Non-bg pixels:", int(non_bg.sum()), "/", non_bg.size)
