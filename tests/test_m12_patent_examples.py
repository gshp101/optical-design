"""The M12 patent example lenses reproduce the focal length, field and track printed in their patents."""
import json
import math
import os

import numpy as np
import pytest

import lensforge as lf

FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "examples", "m12-patents")

# file: (patent f, F/#, full FOV deg, patent TTL or None, patent image height at full field or None)
EXPECTED = {
    "US7903349_Ex1_Fujinon_6.5mm_F2.lens.json": (6.53, 2.0, 42.7, None, None),
    "US8040618_Ex1_Fujinon_4.7mm_F2.lens.json": (4.74, 2.0, 57.1, None, None),
    "US11442251_Ex1_Sunny_4.1mm_120deg.lens.json": (4.125, 2.0, 120.0, 26.9933, 6.852 / 2),
}
ARDUCAM_WAVES = os.path.join(FOLDER, "..", "arducam-lk004", "CS2308ZM05_8mm.lens.json")


def test_all_files_present():
    files = sorted(f for f in os.listdir(FOLDER) if f.endswith(".lens.json"))
    assert files == sorted(EXPECTED)


@pytest.mark.parametrize("name", sorted(EXPECTED))
def test_matches_patent(name):
    f, fno, fov, ttl, h = EXPECTED[name]
    lens = lf.load(os.path.join(FOLDER, name))
    p = lens.paraxial()
    assert p.efl == pytest.approx(f, rel=2e-3)          # patents print f to 3-4 digits from rounded radii
    assert p.image_space_fnum == pytest.approx(fno, abs=1e-6)
    assert 2 * lens.fields[-1].y == pytest.approx(fov)
    if ttl is not None:
        track = sum(s.thickness for s in lens.surfaces[1:lens.image_index])
        assert track == pytest.approx(ttl, abs=1e-4)
    y = float(lens.trace(hy=1.0).image[0, 1])
    assert np.isfinite(y)
    if h is not None:
        assert y == pytest.approx(h, abs=0.002)


@pytest.mark.parametrize("name", sorted(EXPECTED))
def test_same_wavelengths_as_arducam(name):
    ours = [w.value for w in lf.load(os.path.join(FOLDER, name)).wavelengths]
    ref = [w["value"] for w in json.load(open(ARDUCAM_WAVES))["wavelengths"]["values"]]
    assert ours == pytest.approx(ref)


@pytest.mark.parametrize("name", sorted(EXPECTED))
def test_axial_beam_passes_and_notes_cite_patent(name):
    lens = lf.load(os.path.join(FOLDER, name))
    g = np.linspace(-1, 1, 15)
    X, Y = np.meshgrid(g, g)
    m = X**2 + Y**2 <= 1
    for w in lens.wavelengths:
        assert lens.trace(0.0, 0.0, X[m], Y[m], wavelength=w.value).valid.all()
    patent = name.split("_")[0]   # e.g. US8040618
    digits = patent[2:]
    assert f"{digits[:-6]},{digits[-6:-3]},{digits[-3:]}" in lens.notes
    assert "Example 1" in lens.notes


def test_listed_in_examples_menu():
    from lensforge_qt.commands import EXAMPLE_FOLDER_LABELS, example_index
    assert EXAMPLE_FOLDER_LABELS["m12-patents"] == "M12 Lenses from Patents"
    names = {e["name"] for e in example_index() if e["folders"] == ["M12 Lenses from Patents"]}
    assert names == {n[:-len(".lens.json")] for n in EXPECTED}
