# M12 (S-mount) class lenses from published patents

Small camera lenses of the kind sold in M12 x 0.5 (S-mount) barrels for vehicle and security cameras.
Makers do not publish these prescriptions, but their patents print full numerical examples. Each file
here is one patent example, entered exactly as printed: radii, thicknesses, nd / vd and aspheric
coefficients. **No vendor data is used**, and none of these files is a specific commercial product.

| File | Patent (assignee) | Example | Use |
|---|---|---|---|
| `US7903349_Ex1_Fujinon_6.5mm_F2.lens.json` | [US 7,903,349 B2](https://patents.google.com/patent/US7903349) (Fujinon Corp.) | Example 1, Table 1 | in-vehicle forward camera (lane, sign and obstacle detection); 5 spherical glass lenses |
| `US8040618_Ex1_Fujinon_4.7mm_F2.lens.json` | [US 8,040,618 B2](https://patents.google.com/patent/US8040618) (Fujinon Corp.) | Example 1, Table 1 | in-vehicle forward camera behind the rear-view mirror; 6 spherical glass lenses |
| `US11442251_Ex1_Sunny_4.1mm_120deg.lens.json` | [US 11,442,251 B2](https://patents.google.com/patent/US11442251) (Ningbo Sunny Automotive Optech) | Example 1, Tables 1-3 | forward-looking ADAS camera, 120°, high resolution in the centre; 6 lenses, 3 of them aspheric, a cemented doublet, IR filter and cover glass |

## Checked against the patents (`summary_table.md`, `m12_gallery.png`)

| File | f patent / file | F/# | Full FOV | TTL patent / file | Image height at full field | Distortion vs f tan w | RMS spot centre / edge | Lenses |
|---|---|---|---|---|---|---|---|---|
| US 7,903,349 Ex. 1 | 6.53 / 6.539 mm | 2.00 | 42.7° | not stated / 21.44 mm | 2.402 mm | -6.0% | 9.7 / 41.5 µm | 5 |
| US 8,040,618 Ex. 1 | 4.74 / 4.745 mm | 2.00 | 57.1° | not stated / 21.55 mm | 2.402 mm | -7.0% | 6.2 / 9.9 µm | 6 |
| US 11,442,251 Ex. 1 | 4.125 / 4.125 mm | 2.00 (assumed) | 120° | 26.9933 / 26.993 mm | 3.426 mm (patent: H = 6.852 mm, so 3.426 mm) | -52% | 2.6 / 206 µm | 6 |

* Every effective focal length matches the patent within 0.15% (6.539 against a printed 6.53 is the largest gap). The Sunny lens also matches the
  stated total track and image height (real chief ray at 60° lands at H/2 = 3.426 mm) to the last digit.
* Both Fujinon lenses put the full-field chief ray at 2.40 mm, half the 4.8 mm width of a 1/3" sensor, so
  their 2ω is the horizontal field of a 1/3" (4.8 x 3.6 mm) camera.
* The fields are 0, 0.5, 0.7, 0.85 and 1.0 of the patent's half field angle. The 120° lens uses real ray aiming.
* US 11,442,251 gives no F-number. F/2.0 is an assumption. Its central field is sharp, as the patent
  intends, but its tangential field curves away beyond about 45° (0.2 mm at 48°, 2 mm at 60°), so the
  edge spots are large. The patent prints no aberration plots to compare with.
* No filter or cover glass was added. US 11,442,251 has its own filter (0.55 mm) and cover glass (0.4 mm),
  both nd 1.517, and they are kept, because the patent's focus includes them.

## Assumptions and conventions

* Wavelengths F, d, C (0.4861, 0.5876, 0.6563 µm), the same as `examples/arducam-lk004`. Object at infinity.
* Glasses: a patent's nd / vd printed to 4 or 5 decimals is matched to a catalog glass with the same values
  (OHARA first, then HOYA, Schott, CDGM...; a current glass before an obsolete one). Each file's notes list the
  matches, for example nd 1.92286 / vd 18.9 -> OHARA S-NPH2. US 11,442,251 prints nd to 3 decimals only, so
  its materials are model glasses (nd, vd).
* Aspheres: `z = c h² / (1 + sqrt(1 - (1+k) c² h²)) + A h⁴ + B h⁶ + C h⁸ + D h¹⁰ + E h¹²`, stored as
  EVENASPH surfaces with coefficients `[0, A, B, C, D, E]`.
* Clear apertures are not in these patents: semi-diameters are the traced beam plus 5%.

## Left out

US 10,746,962 B2 (Sunny Automotive, a 4.8 mm F/1.8 vehicle / monitoring lens) was also entered. Its printed
tables give the stated focal length and track, but not the field curvature, distortion and MTF in the
patent's own figures (its radii are printed to only 2 or 3 significant figures), so it was not added.
Patents whose examples need diffractive surfaces (US 7,495,845 B2) or fields beyond 90° (the
230° fisheye of US 11,796,767 B2) were not used.

## Files

* `<patent>_<example>_<assignee>_<f>.lens.json`: open with `lf.load(...)`, the Qt app, or
  Examples > M12 Lenses from Patents. Each file's notes cite the patent, example and table.
* `scripts/build_patent_lenses.py`: the prescriptions as typed from the patents, and the code that writes the files.
* `scripts/analyse.py`: writes `summary_table.md` and `m12_gallery.png`.

## Rights

US patent documents are public domain, but a design in a patent that is still in force may be protected.
The MIT license of lensforge grants no rights to these designs. They are here for study and modelling.
