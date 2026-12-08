"""R1-G (revision): bit accounting and realised changes per benchmark (IXI T2 test, seed 0). Run from the project root."""
import os, sys, json, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lab24 as L
from exp24 import octave_stego
if __name__ == "__main__":
    X = L.load_split("ixi", "test")["images"]; ids = np.arange(len(X)); out = []
    for sch, bpp in (("RANDSEQ", 0.0027), ("RANDSEQ", 0.01), ("RANDSEQ", 0.02), ("HILLR", 0.01), ("SUNIR", 0.01), ("HILLR", 0.02), ("SUNIR", 0.02), ("HILLR", 0.032), ("SUNIR", 0.032)):
        chars = max(1, (int(bpp * X[0].size) - 32) // 8); channel = L.payload_bits(bpp, X[0].size)
        if sch == "RANDSEQ": S = [L.make_stego(im, sch, L.message(0, bpp, 2, i, im.size), 0, bpp, 2, i)[0] for i, im in enumerate(X)]
        else: S = octave_stego("ixi", "test", ids, X, "hill" if sch == "HILLR" else "suni", bpp, 0, 2)
        ch = float(np.mean([(s != im).sum() for s, im in zip(S, X)]))
        out.append(dict(scheme=sch, nominal_bpp=bpp, chars=chars, useful_bits=8 * chars, framing_bits=32, channel_bits=channel, channel_bpp=channel / X[0].size, changed_px=ch, changed_pct=100 * ch / X[0].size, useful_per_change=8 * chars / ch)); print(out[-1], flush=True)
    json.dump(out, open("results/e57_payload/summary.json", "w"), indent=1)
