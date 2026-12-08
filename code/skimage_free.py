"""Mean SSIM with a 7x7 uniform window (same definition and constants as scikit-image's default), numpy/scipy only."""
import numpy as np
from scipy.ndimage import uniform_filter
def ssim(a, b, win=7, L=255.0):
    x, y = a.astype(np.float64), b.astype(np.float64); f = lambda z: uniform_filter(z, win); nc = win * win / (win * win - 1)
    mx, my = f(x), f(y); vx = nc * (f(x * x) - mx * mx); vy = nc * (f(y * y) - my * my); cxy = nc * (f(x * y) - mx * my); c1, c2 = (0.01 * L) ** 2, (0.03 * L) ** 2
    S = ((2 * mx * my + c1) * (2 * cxy + c2)) / ((mx ** 2 + my ** 2 + c1) * (vx + vy + c2)); p = win // 2; return float(S[p:-p, p:-p].mean())
