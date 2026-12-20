"""Gera o agregado e o desgaste do pavimento em uma textura repetível."""
import numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image

rng=np.random.default_rng(42)
tile=np.full((512,512),203.)
for scale,amount in [(.4,26),(1,9),(4,7),(23,8),(62,8)]:
    z=gaussian_filter(rng.normal(size=tile.shape),scale,mode="wrap")
    tile+=z*amount/z.std()
Image.fromarray(np.uint8(tile.clip(0,255))).save("mundo/asfalto.png")
