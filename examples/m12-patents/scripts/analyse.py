"""Summary table (summary_table.md) and layout / spot gallery (m12_gallery.png) of the patent lenses.

usage: python analyse.py [FOLDER]      (default: the folder above this script)
"""
import glob
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".."))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import lensforge as lf
import lensforge.plot as P

sys.path.insert(0, HERE)
from build_patent_lenses import LENSES   # noqa: E402


def metrics(L, spec):
    p = L.paraxial()
    hw = L.fields[-1].y
    r = L.trace(hy=1.0)
    y = float(r.image[0, 1])
    dist = 100 * (y - p.efl * math.tan(math.radians(hw))) / (p.efl * math.tan(math.radians(hw)))
    rms = [lf.spot_diagram(L, k)["rms_radius"] * 1000 for k in (0, len(L.fields) - 1)]
    track = sum(s.thickness for s in L.surfaces[1:L.image_index])
    return dict(efl=p.efl, fno=p.image_space_fnum, fov=2 * hw, y=y, dist=dist, rms=rms, track=track,
                n=sum(1 for s in L.surfaces[1:L.image_index] if s.material and s.comment.startswith("L")))


def main():
    folder = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..")
    rows = ["| File | Patent | f patent / file | F/# | Full FOV | TTL patent / file | Image height at full field | "
            "Distortion vs f tan w | RMS spot centre / edge | Lenses |",
            "|---|---|---|---|---|---|---|---|---|---|"]
    fig, axes = plt.subplots(2, len(LENSES), figsize=(5.2 * len(LENSES), 8.5),
                             gridspec_kw={"height_ratios": [1.4, 1]})
    for j, spec in enumerate(LENSES):
        L = lf.load(os.path.join(folder, spec["file"]))
        m = metrics(L, spec)
        fno = f"{m['fno']:.2f}" + ("" if spec.get("fno") else " (assumed)")
        ttl = f"{spec['ttl']} / {m['track']:.3f}" if spec.get("ttl") else f"- / {m['track']:.2f}"
        yh = f"{m['y']:.3f} mm" + (f" (patent H/2 = {spec['image_height'] / 2:.3f})" if spec.get("image_height") else "")
        rows.append(f"| `{spec['file']}` | {spec['patent']} {spec['example'].split(' (')[0]} | {spec['f']} / {m['efl']:.3f} "
                    f"| {fno} | {spec['full_fov']}° | {ttl} | {yh} | {m['dist']:+.1f}% | "
                    f"{m['rms'][0]:.1f} / {m['rms'][1]:.1f} µm | {m['n']} |")
        P.layout(lf.layout(L), ax=axes[0, j])
        axes[0, j].set_title(f"{spec['patent']}\nf {m['efl']:.2f} mm  F/{m['fno']:.1f}  {spec['full_fov']}°", fontsize=10)
        spots = [lf.spot_diagram(L, k) for k in range(len(L.fields))]
        P.spot_combined(spots, ax=axes[1, j])
        axes[1, j].set_title("spots, all fields", fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(folder, "m12_gallery.png"), dpi=90)
    with open(os.path.join(folder, "summary_table.md"), "w") as f:
        f.write("\n".join(rows) + "\n")
    print("\n".join(rows))


if __name__ == "__main__":
    main()
