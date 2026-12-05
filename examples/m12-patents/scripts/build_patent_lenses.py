"""Build the M12 (S-mount) class example lenses from published patent prescriptions.

Each lens is entered exactly as printed in the patent's numerical example (radii, thicknesses,
nd / vd, aspheric coefficients). Glasses are matched to a catalog glass with the same nd and vd
(OHARA / HOYA / Schott / CDGM ...); a material no catalog has (an optical plastic, or a value
printed to only three decimals) becomes a model glass with that nd / vd. The wavelengths are
F, d, C, as in examples/arducam-lk004. No vendor data is used.

The patents give no clear apertures, so semi-diameters are set from the traced
beams with a 5% margin.

usage: python build_patent_lenses.py [OUT_DIR]      (default: the folder above this script)
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".."))
import numpy as np
import lensforge as lf
from lensforge import surfaces as S

WAVES = [0.4861327, 0.5875618, 0.6562725]   # F, d, C (same as the Arducam examples)
INF = math.inf

# ---------------------------------------------------------------------------------------------
# Prescriptions. Rows: (radius, thickness, nd, vd, extra) with nd = None for air.
# extra: "stop", or a dict {"k": conic, "a": [A4, A6, ...]} for an even asphere
# (z = c h^2 / (1 + sqrt(1 - (1+k) c^2 h^2)) + A4 h^4 + A6 h^6 + ...).
# ---------------------------------------------------------------------------------------------

LENSES = []

# US 7,903,349 B2 (Fujinon Corp., 2011), Example 1 (Table 1): 5 spherical glass lenses,
# in-vehicle forward camera. f = 6.53, Fno 2.00, 2w = 42.7 deg.
LENSES.append(dict(
    file="US7903349_Ex1_Fujinon_6.5mm_F2.lens.json",
    name="Fujinon in-vehicle camera lens 6.5 mm F/2 (US 7,903,349 B2, Example 1)",
    patent="US 7,903,349 B2", example="Example 1 (Table 1)", assignee="Fujinon Corporation",
    use="in-vehicle forward-monitoring camera (lane, sign and obstacle detection)",
    f=6.53, fno=2.00, full_fov=42.7, ttl=None,
    rows=[
        (-10.06, 1.00, 1.51823, 58.9, None),
        (5.320, 2.96, None, None, None),
        (-90.88, 1.71, 1.83481, 42.7, None),
        (-10.16, 0.20, None, None, None),
        (8.204, 3.09, 1.83481, 42.7, None),
        (-30.64, 0.10, None, None, None),
        (INF, 1.10, None, None, "stop"),
        (-22.23, 0.79, 1.92286, 18.9, None),
        (5.557, 0.47, None, None, None),
        (9.699, 2.59, 1.83481, 42.7, None),
        (-8.053, 7.43, None, None, None),
    ]))

# US 8,040,618 B2 (Fujinon Corp., 2011), Example 1 (Table 1): 6 spherical glass lenses,
# in-vehicle forward camera. f = 4.74, Fno 2.00, 2w = 57.1 deg.
LENSES.append(dict(
    file="US8040618_Ex1_Fujinon_4.7mm_F2.lens.json",
    name="Fujinon in-vehicle camera lens 4.7 mm F/2 (US 8,040,618 B2, Example 1)",
    patent="US 8,040,618 B2", example="Example 1 (Table 1)", assignee="Fujinon Corporation",
    use="in-vehicle forward-monitoring camera behind the rear-view mirror",
    f=4.74, fno=2.00, full_fov=57.1, ttl=None,
    rows=[
        (10.78, 2.10, 1.77250, 49.6, None),
        (2.891, 1.80, None, None, None),
        (26.77, 2.50, 2.00330, 28.3, None),
        (-7.428, 0.10, None, None, None),
        (INF, 1.45, None, None, "stop"),
        (-10.71, 0.81, 1.92286, 18.9, None),
        (11.19, 0.75, None, None, None),
        (INF, 2.31, 1.74100, 52.6, None),
        (-5.705, 0.20, None, None, None),
        (11.75, 2.89, 1.72916, 54.7, None),
        (-8.062, 1.04, None, None, None),
        (-6.052, 0.65, 1.92286, 18.9, None),
        (-10.02, 4.95, None, None, None),
    ]))

# Tried and left out: US 10,746,962 B2 (Ningbo Sunny Automotive Optech), embodiments 1 and 2. Their
# printed tables give the stated f and TTL, but not the field curvature, distortion or MTF plotted in the
# patent's own figures (radii are printed to only 2-3 significant figures), so they would mislead.

# US 11,442,251 B2 (Ningbo Sunny Automotive Optech, 2022), Example 1 (Tables 1-3): 6 lenses,
# L1, L2, L6 aspheric, L4+L5 cemented, filter + cover glass. Forward-looking ADAS camera.
# F = 4.125, FOV = 120 deg (full), TTL = 26.9933, H = 6.852. No F-number is given.
LENSES.append(dict(
    file="US11442251_Ex1_Sunny_4.1mm_120deg.lens.json",
    name="Sunny Automotive ADAS wide-angle lens 4.1 mm 120 deg (US 11,442,251 B2, Example 1)",
    patent="US 11,442,251 B2", example="Example 1 (Tables 1, 2 and 3)",
    assignee="Ningbo Sunny Automotive Optech Co., Ltd.",
    use="vehicle forward-looking camera for driver assistance (high central resolution)",
    nd_decimals=3,
    f=4.125, fno=None, fno_assumed=2.0, full_fov=120.0, ttl=26.9933, image_height=6.852,
    rows=[
        (-17.2637, 0.6503, 1.586, 61.124,
         {"k": -85.9805, "a": [-4.0807e-03, 6.7759e-04, -5.6625e-05, 2.6617e-06, -5.2994e-08]}),
        (4.1680, 2.2320, None, None,
         {"k": -3.7280, "a": [3.1409e-03, -3.5707e-04, 2.1055e-04, -3.2594e-05, 2.1287e-06]}),
        (-6.5943, 5.0517, 1.586, 61.124,
         {"k": -1.7463, "a": [-4.0791e-03, -4.8664e-05, -3.2665e-05, 5.1597e-06, -3.7506e-07]}),
        (-5.2880, -0.9755, None, None,
         {"k": 0.3097, "a": [2.2628e-04, 2.2270e-05, -1.0671e-06, 1.6254e-07, -3.2337e-09]}),
        (INF, 1.0568, None, None, "stop"),
        (12.7718, 4.7076, 1.497, 81.595, None),
        (-12.7718, 2.6978, None, None, None),
        (9.6479, 1.1976, 1.923, 18.895, None),
        (4.9888, 4.4824, 1.497, 81.595, None),
        (-9.3487, 0.6159, None, None, None),
        (27.9069, 2.8046, 1.586, 61.124,
         {"k": 32.1153, "a": [-1.4390e-03, -7.9356e-05, 2.0611e-06, -2.4114e-07, 1.8972e-09]}),
        (26.5754, 0.2439, None, None,
         {"k": 44.9449, "a": [-2.2446e-03, -2.6280e-04, 9.8622e-06, 1.3794e-07, -1.1812e-08]}),
        (INF, 0.5500, 1.517, 64.212, "filter"),
        (INF, 0.2439, None, None, None),
        (INF, 0.4000, 1.517, 64.212, "cover glass"),
        (INF, 1.0344, None, None, None),
    ]))


# ---------------------------------------------------------------------------------------------

LIB = lf.shared_library() if callable(lf.shared_library) else lf.shared_library
PREFERRED = ["OHARA", "HOYA", "SCHOTT", "CDGM", "SUMITA", "HIKARI"]


def match_glass(nd, vd, nd_decimals=5):
    """Catalog glass with the patent's nd / vd, else the model glass "nd,vd".

    nd_decimals is how many decimals the patent prints for nd. Three-decimal indices
    (US 11,442,251) are not specific enough to name a glass."""
    if nd_decimals <= 3:
        return f"{nd},{vd}", None
    tol_n = 0.6 * 10 ** -nd_decimals
    for cname in PREFERRED:   # first catalog (Japanese makers first) with a glass of this nd / vd
        cat = LIB.catalogs.get(cname)
        if not cat:
            continue
        best = None
        for g in cat:
            try:
                gn, gv = g.nd, g.vd
            except Exception:
                continue
            dn, dv = abs(gn - nd), abs(gv - vd)
            if dn <= tol_n and dv <= 0.15:
                score = dn / tol_n + dv / 0.15
                if (getattr(g, "extra", None) or {}).get("status") == "obsolete":
                    score += 2.0   # prefer a current glass over an obsolete one with the same nd / vd
                if best is None or score < best[0] - 1e-9:
                    best = (score, f"{cname}:{g.name}", gn, gv)
        if best:
            return best[1], best
    return f"{nd},{vd}", None


def build(spec):
    L = lf.OpticalSystem(spec["name"])
    L.set_wavelengths(WAVES, primary=1)
    glass_notes = []
    elem = 0
    for k, (r, t, nd, vd, extra) in enumerate(spec["rows"]):
        mat, comment = None, ""
        if nd is not None:
            mat, hit = match_glass(nd, vd, spec.get("nd_decimals", 5))
            if isinstance(extra, str) and extra not in ("stop",):
                comment = extra
            else:
                elem += 1
                comment = f"L{elem}"
            if hit:
                glass_notes.append(f"S{k + 1} nd {nd} vd {vd} -> {mat} ({hit[2]:.5f}/{hit[3]:.2f})")
            else:
                kind = "model glass"
                glass_notes.append(f"S{k + 1} nd {nd} vd {vd} -> model glass")
                comment += " (model glass)"
        if extra == "stop":
            comment = "STOP"
        if isinstance(extra, dict):
            surf = S.EvenAsphere(radius=r, conic=extra["k"], coefficients=[0.0] + list(extra["a"]),
                                 thickness=t, material=mat, comment=comment)
            L.add_surface(surf)
        else:
            L.add_surface(radius=r, thickness=t, material=mat, comment=comment, stop=(extra == "stop"))
    return L, glass_notes


def chief_height(L, angle):
    L.set_fields([0.0, angle])
    r = L.trace(hy=1.0)
    return float(r.image[0, 1])


def first_order(L):
    p = L.paraxial()
    return p.efl, p.bfl


def report(L, spec):
    efl, bfl = first_order(L)
    hw = spec["full_fov"] / 2
    yreal = chief_height(L, hw)
    yideal = efl * math.tan(math.radians(hw))
    dist = 100 * (yreal - yideal) / yideal
    track = sum(s.thickness for s in L.surfaces[1:L.image_index])
    return dict(efl=efl, bfl=bfl, y=yreal, dist=dist, track=track)


def set_aperture(L, spec):
    """The patent's F-number, or (US 11,442,251 gives none) an assumed one."""
    L.set_aperture("IMAGE_FNUM", spec.get("fno") or spec["fno_assumed"])


def make(spec, out_dir):
    L, glass_notes = build(spec)
    hw = spec["full_fov"] / 2
    L.ray_aiming = "real" if hw > 40 else "paraxial"
    set_aperture(L, spec)
    rep = report(L, spec)
    fr = [0.0, 0.5, 0.7, 0.85, 1.0]
    L.set_fields([round(hw * t, 4) for t in fr])
    L.update_semi_diameters(margin=0.05)
    p = L.paraxial()
    lines = [
        f"Source: {spec['patent']} ({spec['assignee']}), {spec['example']}. Public patent prescription, "
        "entered as printed; not vendor data.",
        f"Use: {spec['use']}.",
        f"Patent: f = {spec['f']}" + (f", Fno = {spec['fno']}" if spec.get("fno") else ", no F-number given")
        + f", full FOV = {spec['full_fov']} deg" + (f", TTL = {spec['ttl']}" if spec.get("ttl") else "")
        + (f", image height H = {spec['image_height']}" if spec.get("image_height") else "") + ".",
        f"This file: EFL = {rep['efl']:.3f} mm, BFL = {rep['bfl']:.3f}, track = {rep['track']:.3f}, "
        f"chief ray at {hw} deg lands at {rep['y']:.3f} mm (distortion {rep['dist']:+.1f}% vs f tan w).",
        "Wavelengths F, d, C. Glasses: " + "; ".join(glass_notes) + ".",
    ]
    if not spec.get("fno"):
        lines.append(f"Aperture: the patent gives no F-number; F/{spec['fno_assumed']} is an assumption.")
    L.notes = "\n".join(lines)
    path = os.path.join(out_dir, spec["file"])
    lf.save(L, path)
    return L, rep


def main():
    out_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..")
    for spec in LENSES:
        L, rep = make(spec, out_dir)
        print(f"{spec['file']}: EFL {rep['efl']:.3f} (patent {spec['f']}), "
              f"track {rep['track']:.3f} (patent {spec.get('ttl')}), y({spec['full_fov'] / 2}) {rep['y']:.3f}, "
              f"dist {rep['dist']:+.1f}%, F/# {L.paraxial().image_space_fnum:.2f}")
        print("   " + L.notes.splitlines()[4][:400])


if __name__ == "__main__":
    main()
