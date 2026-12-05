# lensforge

A sequential optical design toolkit in the spirit of Zemax OpticStudio, written in
pure Python + NumPy so the same core runs as a standalone program, inside a web
tool (in the browser via Pyodide, see [Web application](#web-application-browser)), and from user scripts.

Status: **v0.3**: lens data model, materials, paraxial optics, the real ray
tracer, a full analysis layer, and optimisation + tolerancing (merit function
editor, solves, damped least squares, orthogonal descent, global search / hammer, glass
substitution, sensitivity and Monte Carlo tolerancing); see the tables below.

## Quick start

```bash
pip install numpy pytest matplotlib # numpy is the only hard dependency; matplotlib only for lensforge.plot
python -m pytest tests              # 275 tests (84 for the Qt app, offscreen), ~70 s
python examples/scripting_demo.py   # build, analyse and run a scripted design study
python examples/optimization_demo.py # Cooke triplet: optimise, hammer, glass substitution, tolerancing (~2 min)
python examples/spot_size_merit.py  # hand-built merit function minimising RMS spot size (the help's example)
python examples/analysis_demo.py    # report + 16-panel plot gallery (examples/output/analysis_gallery.png)
python examples/point_source_demo.py # rays from 3-D object points to the image plane
python -m lensforge some_lens.zmx [--report]  # prescription, first-order data, spots [full analysis report]
```

```python
import lensforge as lf

lens = lf.OpticalSystem("Singlet")
lens.set_aperture("EPD", 20)
lens.set_fields([0, 5, 10])                       # degrees
lens.set_wavelengths([0.4861, 0.5876, 0.6563], primary=1)
lens.add_surface(radius=52.6, thickness=5, material="N-BK7", stop=True)
lens.add_surface(radius=-383, thickness=88)

print(lens.paraxial())                            # EFL, BFL, pupils, F/#, ...
res = lens.trace(hx=0, hy=1, px=[0, 0.5, 1], py=0)  # normalised field/pupil coords
spot = lf.spot_diagram(lens, field=2)
fan = lf.ray_fan(lens, field=1)
w = lf.wavefront(lens, field=0)                   # OPD map in waves
lf.save(lens, "singlet.lens.json")

# analyses return dicts of NumPy arrays; plotting is separate
m = lf.fft_mtf(lens, field=2)                     # m["freq"], m["tangential"], m["sagittal"], ...
print(lf.seidel_table(lens), lf.strehl(lens, 0), lf.distortion(lens, 1.0))
import lensforge.plot as P; P.mtf(m)              # optional matplotlib helpers

from lensforge.analysis import metrics            # scalar operands for optimisation / tolerancing
metrics.evaluate(lens, "MTFT", 50, field=1)
metrics.sensitivity(lens, [(1, "curvature"), (2, "thickness")], metrics.rms_spot)
```

## Desktop application (Qt)

`lensforge_qt` is a Zemax-style desktop front end (PySide6 + matplotlib) over the same public API;
the `lensforge` core has no UI code. Screenshots: `examples/output/qt/`.

```bash
pip install PySide6 matplotlib                      # pytest-qt too, for its tests
python -m lensforge_qt                              # empty lens
python -m lensforge_qt examples/output/cooke_triplet.lens.json --analyses layout,spot,mtf
python -m lensforge_qt --sample achromat            # singlet, achromat, parabola, cassegrain, triplet
```

| Window | What it does |
|---|---|
| Menus | File (New, Open, Open Recent, Save, Save As, Insert Lens, Insert Stock Lens, Inspect Lens File, System Explorer, Fields, Wavelengths, Input Rays, samples, AGF catalogs), Edit (Undo, Redo, surface editing), Analysis (all plots and reports), Tools (Optimization, Tolerancing, Python Shell, Merit Function Editor, Multi-Configuration Editor, Next / Previous Configuration), Examples (every lens file under `examples/`, grouped by folder: the example scripts' lenses, the Arducam LK004 models, M12 lenses from patents and Smith's *Modern Lens Design* by chapter; each opens as an untitled copy, and Browse Examples... opens the file dialog there), View (toolbar on/off, Customize Toolbar), Help (Help Contents, What's This?, Keyboard Shortcuts). The menu bar is inside the window on every platform, macOS included. |
| Lens Data Editor (centre) | Spreadsheet of surfaces: type (combo), comment, radius, thickness, material (glass name completion that matches any part of the name, ignoring case and hyphens, so `bk7` offers N-BK7; `nd,vd` model glass, index, MIRROR, or the material picker: "..." button in the cell, right-click or Ctrl+G opens a dialog with the catalog table, a clickable glass map, model glass and air/mirror/constant index), semi-diameter (automatic in grey, typed = fixed `U`), conic, Par 1-8 with headers per surface type (asphere terms, toroid radius X, coordinate-break decentres/tilts, paraxial focal length, binary-2 terms, grating lines/um and order). Cell markers: `V` variable, `M`/`C`/`F`/`E`/`T`/`S`/`P` solves, `=` formula. Type `=2*T2 - 0.5` in a numeric cell to make it a formula of other cells (spreadsheet style: `R3 C3 T3 K3 SD3 N3 PAR3_2`, `T(s-1)` relative to this surface, maths functions). Edit > Solve (Ctrl+Shift+L) or right-click (press and hold on a touch screen): make variable, solves (marginal/chief ray height and angle, F/#, concentric, edge thickness, position, pickup, formula), surface type, stop, surface properties (apertures, obscurations, XY-polynomial terms). Insert / Ctrl+Insert / Shift+Delete insert and delete surfaces, renumbering variables, solves and merit operands. |
| Input Rays (F5) | Rays drawn in the layout (rays per fan, fan plane, fields, wavelengths), pupil sampling of spot diagrams (with a live diagram of the pattern and ray count), fans and footprints, and user-defined rays (Hx, Hy, Px, Py, wavelength) drawn in red on the layout and listed in Analysis > Reports > User Ray Trace. Saved in the lens file's `"ui"` section and undoable. |
| System Explorer (F2-F4) | Aperture type/value, ray aiming, field type and field table (weights, vignetting factors VDX/VDY/VCX/VCY and angle VAN with Set Vignetting / Clear Vignetting, Equal-Area Fields dialog: count in the half field, minimum and maximum field, optional full field; `lens.set_equal_area_fields(5, 20, full=True)`), wavelengths with presets and primary, units, title, notes. |
| Multi-Configuration Editor (F7) | Table of configurations (zoom positions, focus settings ...): one row per operand (THIC, CRVT, CONN, GLSS, SDIA, PARM, STPS, APER, XFIE/YFIE, FLWT, vignetting factors FVDX..FVAN, WAVE, WLWT, PRWV, MOFF), one column per configuration. The current configuration (shaded, starred header; also in the status bar) is what the Lens Data Editor and the analyses show; switch with a header double-click or Tools > Next / Previous Configuration (Ctrl+] / Ctrl+[). Editing the lens updates the current column. Add, delete and rename configurations, insert and delete operands, toggle cells as optimisation variables (Ctrl+Shift+V); rows referring to a missing surface or field are shown red. Every analysis window gets a Config box (Current, or a fixed configuration), and Analysis > Layout > Multi-Configuration Layout draws all configurations on one z axis. |
| Merit Function Editor (F6) | Operand spreadsheet (type with completion, `name=value` parameters, bound, target, weight, live value and % contribution computed in the background), wizard (default RMS or PTV merit: spot radius / X / Y / X+Y, wavefront, angular for afocal systems or MTF; centroid, chief-ray or unreferenced; Gaussian quadrature or rectangular-array pupil with obscuration; field / wavelength weighting, axial symmetry, delete vignetted; glass / air min / max centre and edge boundaries over a surface range; start at row; settings saved with the lens), searchable operand list, column and operand tooltips. Its help pages (Help button or F1 in the editor) cover the columns, the merit function formula, weights, Hx/Hy/Px/Py ray coordinates, a reference of every operand generated from the code, and a worked spot-size example (File > Sample Lenses > Spot Size Merit Example). |
| Toolbar | Hidden by default. Every menu command has its own icon and a tooltip saying what it does (name, shortcut, one-line description). View > Customize Toolbar (or right-click the toolbar) opens a dialog listing every menu command by menu; add, remove, reorder and separate buttons, choose icons only / icons with text / text only, or reset to the defaults. The layout, button style and whether the toolbar is shown are saved between sessions. |
| Insert Lens (Ctrl+I) | File > Insert Lens copies a range of surfaces from a `.json` or `.zmx` file into the current lens before a chosen surface, with a scale factor (all lengths, aspheric/freeform/phase terms) and an option to reverse the surface order (curvatures and sag terms change sign, thicknesses and media shift, coordinate breaks are inverted). "Copy semi-diameters" brings in the lens's semi-diameters as fixed values (automatic ones computed in the source lens), otherwise the inserted surfaces are automatic. Preview with the group's focal length; one undo step. Scripting: `lf.insert_lens(lens, 'file.json', at=3, scale=0.5, reverse=True, copy_semi_diameters=True)`, plus `lf.scale_surface`, `lf.scale_system`, `lf.reverse_surfaces`, `lf.lens_surfaces`. |
| Insert Stock Lens (Ctrl+Shift+I) | File > Insert Stock Lens searches stock lens catalogs by part number or text, vendor, type (plano-convex, bi-concave, meniscus, cemented doublet, ...), focal-length and diameter ranges, glass and element count, sorts by any column when you click its header, previews the chosen part and inserts its element surfaces before a chosen surface, normal or reversed (reversed parts get their own back focal distance). The first and last inserted surfaces carry the comment `part (vendor)`. Import Catalog adds Zemax `.ZMF` catalogs, single-part `.zmx` files downloaded from the makers (Thorlabs, Edmund Optics, Newport, ...) or a `.zip` of them; Load Folder adds every lens file in a folder and its sub-folders as one catalog, and loading the folder again picks up files added since; no vendor data is bundled, only generic "LensForge Demo" parts. Imported catalogs are kept in `~/.lensforge/stock_lenses.json` (the web app keeps them in the browser). Glasses missing from the loaded catalogs become an equivalent (C79-80 to F_SILICA) or a model glass with the maker's nd/vd. Scripting: `lib = lf.StockLibrary.default(); lib.import_file('THORLABS.ZMF'); lib.import_folder('~/Downloads/zmx'); lib.save(); hits = lib.search(kind='plano-convex', efl=(45, 55), diameter=(20, 30), glass='BK7'); lf.insert_stock_lens(lens, hits[0], at=3, reverse=True)`. Example: `examples/stock_lens_demo.py`. |
| Delete Surfaces (Ctrl+Shift+Delete) | Edit > Delete Surfaces deletes a contiguous range of surfaces chosen by first and last surface (prefilled from the rows selected in the Lens Data Editor, where shift-click selects a range; Shift+Delete on a multi-row selection does the same). The object and image surfaces cannot be deleted. A confirmation prompt lists the surfaces and the variables and solves that will be dropped; merit operands on deleted surfaces move to the surface before the range and later references are renumbered. One undo step. Scripting: `lf.delete_surfaces(lens, 2, 4)`. |
| Inspect Lens File (Ctrl+Shift+O) | File > Inspect Lens File shows the System Report of a `.json` or `.zmx` file in its own non-modal window without changing the current lens; open several to compare designs. Copy, Save, or Open in Editor. Scripting: `lf.system_report(lf.load('file.json'))`. |
| Help (F1) | Help > Help Contents is a searchable browser with a page for every menu command (icon, menu path, shortcut, description) and every menu. Status-bar tips, tooltips and Help > What's This? (Shift+F1) use the same text; Help > Keyboard Shortcuts is generated from the menus. |
| Wavelength colours | Wherever wavelengths share a plot they are coloured by rank: red for the longest, through green, to blue for the shortest (`lensforge.plot.wavelength_colors`). |
| Analysis windows | 41 dockable windows (Analysis menu): layout, 3D layout (drag to rotate, wheel to zoom), multi-configuration layout, footprint, sag; ray / OPD fans, spot (each field, or every field and wavelength in one plot), through-focus spot, RMS vs field; wavefront, interferogram, Zernike; FFT/Huygens PSF and cross-section; FFT/Huygens/geometric MTF, through-focus MTF, MTF vs field, encircled energy; field curvature/distortion, grid distortion, lateral colour, longitudinal aberration, chromatic focal shift, Seidel diagram and coefficients, pupil aberration; relative illumination, vignetting, polarisation pupil map, transmission; prescription, system report, single ray trace, cardinal points, glass dispersion, user ray trace; ghost focus generator, ghost image, ghost ray layout (Stray Light). Choosing an analysis that is already open brings its window to the front. Each has its own settings bar, matplotlib zoom/pan/save toolbar, and recomputes in a worker thread when the lens changes. |
| Diffractive surfaces | Diffraction Grating (`DGRATING`: linear grating on a conic surface, lines/um and order, transmissive or reflective, `n'M' = nM + m lambda T`; follow it with a coordinate break onto the diffracted order, see `examples/grating_demo.lens.json`) and Binary 2 (rotationally symmetric diffractive phase). |
| Optimization (Ctrl+U) | Damped least squares, orthogonal descent (derivative-free, for noisy merit functions such as the non-sequential NSDP / NSRR operands), hammer, global search, glass substitution (optionally from one maker's catalog), on a copy of the lens in the background with live merit plot and Stop (keeps the best design so far); the result is one undo step. |
| Tolerancing (Ctrl+Shift+T) | Tolerance wizard, editable tolerance table, criterion (RMS spot / wavefront / MTF / merit function), compensator, sensitivity analysis with worst offenders, Monte Carlo with histogram and "load worst lens". |
| Non-Sequential Component Editor (Ctrl+Shift+N) | Tools > Non-Sequential: the lens's non-sequential scene, laid out like Zemax's NSC Editor. Object and source tables with Type (a list), Comment, **Ref** (Ref Object: place a row in another object's frame), X, Y, Z, Tilt X/Y/Z, Material / Coating R (objects) or Rays / Power / Wavelengths / Sampling (sources), and Par 1.. columns named after the selected row's type. Ray Trace Control (split rays, Fresnel losses, minimum relative intensity, maximum segments, seed) and Trace (F5) with a power report. The scene is saved in the lens file and every edit is one undo step; a lens with a scene opens with the editor. Toolbar: New / Import / Export scene (`.ns.json`), From Current Lens, Add Object, Add Source, Duplicate, Move Up / Down (Ref numbers follow), Delete, Trace, NS Layout, Detector Viewer, Path Analysis, Help. Tools > Non-Sequential > Convert Lens to Non-Sequential makes the lens's scene from its sequential part. |
| Non-sequential analyses | Analysis > Non-Sequential: NS Layout (YZ / XZ sections, colour by reflections / source / wavelength / power, only direct light or ghosts, or one ray path), NS 3D Layout (wireframe objects and rays), Detector Viewer (irradiance, true colour, X / Y cross-sections, angle space; by reflections and source; log scale), Ray Path Analysis (the brightest ray paths to a detector, object by object and face by face: ghost and stray-light analysis), NS Trace Report (power balance, detector statistics). Windows of one scene share the trace. Examples > Non-Sequential has eight ready-made scenes. |
| Python script (F8) | Runs Python against the open lens (`lens`, `lf`, `opt`, `np`); changes become one undo step, a failing script leaves the lens unchanged. |

Also: undo/redo of every edit (Edit > Undo History), open `.json` / import `.zmx`, save, recent files,
sample lenses, AGF catalog loading, prescription export, quick focus, fix/auto semi-diameters,
vary all curvatures / air spaces. `lensforge_qt/edits.py` holds the Qt-free editing helpers (cell
parsing, surface type changes, insert/delete with renumbering) so a web front end can reuse them.

**Adding a menu command:** write its help in `lensforge_qt/help_text.py` (summary + description) and draw
its icon in `lensforge_qt/icons.py` (24 x 24 SVG). The Qt tests fail for a command without help or an icon,
for help or icons left behind by a removed command, for two commands sharing an icon, and for clashing
shortcuts, so the help cannot fall behind the menus. A new merit function operand must be filed in a group
in `OPERAND_GROUPS` (`lensforge_qt/mfe_help.py`); its reference entry is generated from the code.

## Web application (browser)

`lensforge_web` is the same program in a web page, laid out like the Qt window: the menu bar with the same
menus, items, help and icons; the Lens Data Editor in the centre; analysis windows docked on the right (tabbed,
floatable, with the same settings bars); the Merit Function Editor, Multi-Configuration Editor and Python Shell
docked at the bottom; the optional toolbar (View > Show Toolbar / Customize Toolbar); System Explorer, Input Rays,
material picker, Insert Lens, Insert Stock Lens, Inspect Lens File, Optimization (with Stop), Tolerancing, the Non-Sequential Component Editor (with the Analysis > Non-Sequential
windows), Help Contents, What's This? and Keyboard Shortcuts.

**Editors in their own tabs.** The Merit Function and Multi-Configuration Editors, the Python Shell, analysis
windows, Optimization, Tolerancing, the Non-Sequential Component Editor and Help can move into a browser tab of their own
(the &#8599; Open in New Tab button in their title bar), e.g. to put them on a second screen. The main tab keeps
running them, so both tabs show every change at once; closing the pop-out tab puts the editor back. The Type
column of both editors is a searchable menu of every operand with a one-line description.

**How it runs.** The `lensforge` core runs *in the browser* with [Pyodide](https://pyodide.org) (CPython compiled
to WebAssembly, with NumPy and matplotlib) inside a Web Worker, so the page never freezes during a long
computation. There is no server-side code: the site is static files, the same Python engine as the desktop
app produces the numbers and the plots, and lens data never leaves the computer. The first visit downloads
Python (about 15 MB from the jsDelivr CDN); later visits start from the browser cache in a few seconds.

**Where lens files go.** Designs are kept in the browser's own storage (IndexedDB, per web address), not
cookies, which hold only 4 KB. File > Save / Save As / Open use that storage. The Examples menu (as in the desktop
app) lists the example lenses bundled with the site, by folder; Open lists them too. File > Import from Disk and File > Export to Disk (or the Export button in the Open dialog)
move `.lens.json` (and imported `.zmx`) files to and from ordinary files; dropping a file on the page opens it.
The open lens, unsaved edits included, is kept too, so a reload or a closed tab comes back where it was. Loaded
AGF catalogs are stored and reloaded at start. Clearing the browser's site data deletes all of this, so export
designs you want to keep.

**Differences from the desktop app.** No File > Exit. Shortcuts the browser keeps for itself use Alt:
New (Alt+N), Wavefront Map (Alt+W), Tolerancing (Alt+Shift+T), Non-Sequential Component Editor (Alt+Shift+N), Delete
Surfaces (Alt+Shift+Del), Surface Properties (Alt+Shift+P), Inspect Lens File (Alt+Shift+O). On a Mac, Cmd works
wherever Ctrl is shown. Stop interrupts a running optimisation or tolerance run only when the page is
cross-origin isolated (the local server sends the headers; on GitHub Pages a small service worker adds them).

```bash
python -m lensforge_web                       # build into web-dist/ and open http://127.0.0.1:8000/
python -m lensforge_web --pyodide ~/pyodide   # use a local copy of the Pyodide release (offline)
python -c "from lensforge_web import build; build('site')"   # static site to host anywhere
```

The workflow `.github/workflows/pages.yml` publishes the site to GitHub Pages on every push to `main`
(repository Settings > Pages > Source: GitHub Actions). The web front end reuses the Qt app's Qt-free modules
(`lensforge_qt/help_text.py`, `icon_svgs.py`, `commands.py`, `edits.py`, `opt_runner.py`, `ns_table.py`,
`analyses.py`); `lensforge_web/session.py` is the Python side the page calls, `lensforge_web/static/` the page.
`tests/test_web_app.py` checks that every web menu command has help and its own icon, that the menus match the
Qt window, and the session the page calls.

## Analyses

All in `lensforge.analysis` (also exported at top level as `lf.<name>`). Each returns a dict;
plotting helpers with the same names are in `lensforge.plot`
(`P.psf(r, zoom=8)` or `zoom="auto"` magnifies the PSF; the PSF windows have the same Zoom setting
plus mouse-wheel and drag-box zoom).

| Zemax analysis | lensforge |
|---|---|
| Ray fan, OPD fan, wavefront map, spot diagram | `ray_fan`, `opd_fan`, `wavefront`, `spot_diagram` |
| Single ray trace from an arbitrary 3-D source point (any pupil pattern) | `point_source_trace` (see below) |
| Through-focus / full-field spot | `through_focus_spot`, `full_field_spot` |
| FFT PSF, Huygens PSF, PSF cross-section | `fft_psf`, `huygens_psf`, `psf_cross_section` |
| Strehl ratio | `strehl(method="fft" / "huygens" / "marechal")` |
| FFT / Huygens / geometric MTF (+ diffraction limit) | `fft_mtf`, `huygens_mtf`, `geometric_mtf`, `mtf`, `mtf_at`, `diffraction_limited_mtf` |
| Through-focus MTF, MTF vs field | `through_focus_mtf`, `mtf_vs_field` |
| Diffraction / geometric encircled, ensquared, line (x, y) energy | `diffraction_energy`, `geometric_energy`, `radius_for_energy` |
| Seidel coefficients and diagram (S1..S5, CL, CT; W040..W111; transverse; longitudinal) | `seidel`, `seidel_table` |
| Zernike Fringe and Standard coefficients | `zernike_coefficients`, `fit_zernike`, `evaluate_zernike` |
| Field curvature / distortion (f-tan and f-theta), grid distortion | `field_curvature`, `distortion`, `grid_distortion` |
| Lateral colour, longitudinal aberration, chromatic focal shift, pupil aberration | `lateral_color`, `longitudinal_aberration`, `chromatic_focal_shift`, `pupil_aberration` |
| Relative illumination (+ effective F/#), vignetting plot | `relative_illumination`, `vignetting` |
| 2-D/3-D layout data (global coordinates, through coordinate breaks: fold mirrors, tilted/decentred elements), footprint diagram, surface sag and best-fit-sphere departure | `layout`, `layout_3d`, `ray_paths`, `surface_profiles`, `surface_wireframes`, `footprint`, `surface_sag` |
| Interferogram, image simulation (isoplanatic) | `interferogram`, `image_simulation` |
| Polarisation ray trace, pupil map, transmission, diattenuation (Fresnel, uncoated) | `polarization_trace`, `polarization_pupil_map`, `transmission`, `diattenuation` |
| Cardinal points, single ray trace, dispersion, system report | `cardinal_points`, `ray_trace_table`, `dispersion`, `system_report` |
| Merit operands, sensitivities, universal plot | `metrics.OPERANDS` / `evaluate`, `sensitivity`, `sweep` |
| Ghost focus generator, ghost irradiance, ghost ray paths (two-bounce ghosts) | `ghost_focus`, `format_ghost_table`, `ghost_image`, `ghost_layout`, `ghost_system`, `ghost_trace`, `ghost_pairs` (see below) |

Diffraction analyses share one pupil sampler (`pupil_function`): real-ray OPD on an n x n
grid, vignetting as zero amplitude and image-space NA fitted from real ray directions (so
off-axis F/# changes are included). The FFT PSF uses a matrix Fourier transform so all
wavelengths land on one grid; PSFs are in fraction of energy per pixel and every PSF carries
its aberration-free counterpart, which gives the Strehl ratio and diffraction-limit curves.
Encircled/ensquared energies are integrated exactly through the OTF (no pixelation error).
If an aberrated PSF does not fit on the grid, the result's `warnings` says to raise `pupil_n`.

### Point-source trace

`point_source_trace` traces rays from one source point anywhere in object space, given as
(x, y, z), through a pupil sampling pattern and returns where each ray lands on the image plane.
The point does not have to lie on the object surface or match a field definition, so it covers
near and off-axis points, through-object-distance studies and lenses whose object is at infinity.

```python
r = lf.point_source_trace("examples/arducam-lk004/CS2308ZM05_8mm.lens.json",  # lens or file path
                          (0.0, 100.0, -500.0),   # x, y, z (lens units; surface 1 vertex at origin)
                          wavelength=0.5876,      # um; an int picks a system wavelength; None = primary
                          pattern="hexapolar", n=8,  # see below
                          size=1.0,               # fraction of the pupil radius filled
                          aiming="real")          # or "paraxial" (default: the lens's setting)
r["x"], r["y"]          # image-plane coordinates per ray (NaN where a ray failed)
r["valid"], r["vignetted"], r["status"], r["error_surface"], r["reasons"]
r["px"], r["py"]        # normalised pupil coordinates of each ray
r["chief"], r["centroid"], r["rms_radius"], r["geo_radius"], r["trace"]  # trace = full TraceResult
import lensforge.plot as P; P.point_source(r, scale=1000)
```

* `point=(x, y)` puts the point on the object surface; `frame="object"` measures z from the object
  surface instead of from surface 1.
* Patterns (from `lf.pupil_grid`): `"hexapolar"` (n rings), `"square"` / `"grid"` (n x n),
  `"random"` and `"dithered"` (n² points), `"ring"` (n points on the rim; with `size` < 1 a zone),
  `"cross"`, `"xfan"`, `"yfan"` (n points per fan). Explicit `px=`, `py=` arrays override the pattern.
* Status codes: 0 ok, 1 missed a surface, 2 total internal reflection, 3 clipped by an aperture;
  `apertures=False` ignores clear apertures. Real aiming maps pupil coordinates onto the stop exactly,
  which matters for wide-angle lenses with strong pupil aberration.

### Ghost analysis

A ghost reflects at surface `i`, travels back, reflects again at an earlier surface `j` and then
reaches the image. `ghost_system(lens, i, j)` unfolds that path into an ordinary sequential lens
(mirror copies of `i` and `j`, the surfaces in between traversed backwards), so every other
analysis works on it; `ghost.ghost_map[k]` names the original surface of each row.

```python
r = lf.ghost_focus(lens, coating=None,          # None: uncoated Fresnel; 0.005 for all; {3: 0.002} per surface
                   include_image=True, image_reflectance=0.04)   # ghosts off a reflective detector
print(lf.format_ghost_table(r))   # per pair: R_i, R_j, ghost focus from image, beam radius, F/#,
                                  # irradiance ratio (ranking estimate), real-ray RMS and throughput
im = lf.ghost_image(lens, field=1)     # ghost + nominal irradiance on the image, angle-dependent Fresnel
P.ghost_image(im); P.ghost_layout(lf.ghost_layout(lens, 4, 2))
t = lf.ghost_trace(lens, 4, 2, hx, hy, px, py)   # real rays from the lens's own pupil along a ghost
```

Pairs with coordinate breaks, mirrors, ideal or phase surfaces between the two reflections are
skipped; the non-sequential tracer covers those. In the desktop app: Analysis > Stray Light.

## Non-sequential ray tracing

`lensforge.nonseq` traces rays through objects placed anywhere in 3-D, in whatever order the rays
meet them, with optional ray splitting at every refracting face.

```python
from lensforge import nonseq as ns
scene = ns.NonSequentialSystem("Ball lens")
scene.add(ns.SourceEllipse(half_x=1, half_y=1, n_rays=20000, z=-20))       # collimated along +z
scene.add(ns.Sphere(radius=5, material="N-BK7"))                          # paraxial focus 7.34 from centre
scene.add(ns.Detector(half_x=0.5, half_y=0.5, nx=101, ny=101, z=7.34))
r = scene.trace(split=True, min_relative_intensity=1e-6)   # NSTraceResult
print(r.summary())                           # where the power ended; power per detector
d = r.detector(0)
d.image("ghost")                             # irradiance of light with 2+ Fresnel reflections
d.total_power("direct"), d.rms_radius(), d.select(2, tir=False)
r.paths(0)[:5]                               # brightest ray paths to the detector ("S -> 1 front T -> ...")
P.ns_layout(r, path=r.paths(0)[1]); P.ns_layout_3d(r); P.ns_detector(r, 0, rays="ghost", log=True)
scene = ns.from_sequential(lens)             # any sequential lens -> objects, sources, image detector
ns.save(scene, "scene.ns.json"); ns.load("scene.ns.json")
lens.nonseq = scene                          # kept with the lens: lf.save(lens, ...) writes it too
scene.trace_settings["split"] = True; scene.trace()   # trace with the scene's own settings
scene.add(ns.Rectangle(z=30, ref=1))         # Ref Object: pose given in object 1's frame
```

| Kind | Objects |
|---|---|
| Volumes (`material` = glass; faces refract, split by Fresnel or `coating=R`) | `StandardLens` (two faces of any sequential surface type + cylindrical edge), `Sphere`, `RectangularVolume`, `CylinderVolume`, `Prism` (base, apex angle: dispersing or right-angle TIR prism) |
| Surfaces (`material` = `"MIRROR"` or `"ABSORB"`) | `StandardSurface` (annular aperture), `Annulus`, `Rectangle` |
| Detectors | `Detector` (pixels, absorbing or `transparent`; records position, power, direction, wavelength, source, Fresnel reflections and TIR count of every hit) |
| Sources (rays along local +z, `random` or `grid` sampling, several wavelengths) | `SourcePoint` (cone), `SourceEllipse`, `SourceRectangle` (optional divergence); `cos_exponent` 1 = Lambertian |

Poses are position + tilts about local X, then Y, then Z (degrees). Volumes must not overlap,
except that touching faces (cemented doublets) pass light directly from glass to glass. Without
splitting, rays take the transmitted path (losing the Fresnel reflection with `fresnel=True`);
TIR is always followed. Checks in `tests/test_nonseq.py`: converted lenses reproduce the sequential
trace to 1e-9, two-reflection light matches `ghost_image`, energy is conserved, ball-lens focus,
TIR light pipe, fold mirror, coated plate, Ref Object placement, prism retroreflection and minimum
deviation, Lambertian emission, ray paths adding up to the detector power. In the apps: Tools > Non-Sequential
(the Non-Sequential Component Editor) and Analysis > Non-Sequential. `examples/non-sequential/` holds eight
example scenes (achromat ghosts, Cassegrain, ball lens, dispersing prism, retroreflecting prism, LED reflector,
light pipe, periscope with Ref-placed mirrors), built by `make_examples.py`.

## Optimisation and tolerancing

All in `lensforge.optimize` (`from lensforge import optimize as opt`). Variables, solves and an attached
merit function (`lens.merit_function`) are stored on the lens and saved in the `.lens.json` file.

```python
opt.set_variable(lens, 1, "curvature")                  # also "thickness", "conic", "coefficients[0]",
opt.set_variable(lens, 2, "glass.vd")                   #   "tilt_x", ... and model-glass nd / vd / dPgF
opt.set_solve(lens, opt.FNumber(6, 4.0))                # curvature solve: F/4
opt.set_solve(lens, opt.MarginalRayHeight(6))           # thickness solve: image at paraxial focus
mf = opt.default_merit(lens, "spot", glass_min=2, air_min=1)  # or "wavefront", "angular", "mtf", ...
mf.add("EFFL", 100.0, -1)                               # weight < 0: exact (Lagrange) constraint
mf.add("REAY", 0.0, 1.0, surf=4, hy=1, py=1)            # any operand, target, weight, bound
print(mf.table(lens))                                   # merit function editor listing
opt.optimize(lens, mf)                                  # damped least squares, in place
opt.orthogonal_descent(lens, mf)                        # derivative-free local optimiser (noisy merits)
opt.hammer(lens, mf, trials=50); opt.global_search(lens, mf, starts=20)
opt.glass_substitution(lens, mf, nearest=5)             # trial glasses + re-optimisation
tols = opt.default_tolerances(lens)
opt.sensitivity_analysis(lens, tols); opt.monte_carlo(lens, tols, trials=200)
```

### Multi-configuration

One lens can hold several configurations (`lensforge.multiconfig`, saved in the lens file under
`"multiconfig"`). The lens always shows the current configuration, so every analysis works on it unchanged;
switching stores the lens's values of the controlled parameters in the current column first.

```python
mc = lf.MultiConfig.create(lens, 3, names=["short", "mid", "long"])
mc.add_row(lens, "THIC", 8, values=[59.24, 31.64, 7.21])   # a moving air space
mc.add_row(lens, "APER", values=[28.6, 34.248, 41.8149])   # EPD per position
mc.add_row(lens, "YFIE", 2, values=[42.0, 36.6, 31.3])     # field 2 (counting from 0)
print(mc.table(lens))
lens.set_config(2)                                         # the lens now shows "mid"
long = lens.config_copy(3)                                 # a copy showing "long"; lens unchanged
spots = [lf.spot_diagram(c, field=0) for c in lf.config_systems(lens)]
opt.set_mc_variable(lens, row=0, config=3)                 # a table cell as a variable
mf = opt.default_merit(lens)                               # one CONF group of rows per configuration
mf.add("CONF", weight=0, cfg=2); mf.add("EFFL", 120.0, 1)  # rows after CONF use configuration 2
opt.optimize(lens, mf)
```

Operands: THIC, CRVT, CONN, GLSS, SDIA, PARM (any surface parameter by name), STPS, APER, XFIE, YFIE,
FLWT, FVDX/FVDY/FVCX/FVCY, WAVE, WLWT, PRWV, MOFF (`lf.MC_OPERANDS`). Configurations count from 1;
surfaces, fields and wavelengths use the usual lensforge indices. Inserting or deleting surfaces renumbers the
table. A lens variable on a parameter the table controls is refused by the optimiser (vary the cells instead).
Examples: `examples/ModernLensDesignSmith/Chapter 20 - Zoom Lenses/Figure 20.N zoom.lens.json`, one per Smith
zoom lens, built from the per-position files by `make_zoom_multiconfig.py`.

| Zemax feature | lensforge.optimize |
|---|---|
| Variables (V), bounds | `set_variable(sys, surface, param, min, max)`, `vary_curvatures`, `vary_thicknesses`; radius varied as curvature; catalog glass auto-converted to a model glass for `glass.nd` / `glass.vd` / `glass.dpgf` |
| Solves | `MarginalRayHeight` (paraxial or real at a pupil zone), `ChiefRayHeight`, `MarginalRayAngle`, `ChiefRayAngle`, `FNumber`, `Concentric`, `EdgeThickness`, `Position`, `Pickup` (any parameter or material, scale + offset), `Formula` (an expression of other cells, e.g. `opt.set_solve(lens, opt.Formula(3, 'thickness', '2*T2 - R(s-1)/10'))`; renumbered on insert/delete, circular references refused); re-applied at every evaluation, pickups and formulas after the cells they read |
| Merit function editor | `MeritFunction`: `add` / `insert` / `remove`, targets, weights, bounds (`=`, `>`, `<`), `table`, `evaluate` (values and % contribution), JSON |
| Operands (`operand_help()` lists ~80) | first order (EFFL, WFNO, ISFN, PMAG, TOTR, EPDI, EXPP, PIMH, POWR, PARY/PARB, AXCL), real rays (REAX/Y/Z/R, REAB, RANG, RAID, RAED, TRAX/Y/R, OPDC), image quality (RSCE, RSCH, GEOS, RWCE, STRH, MTFT/S/A, EERA, ZERN, DIST, LACL, RELI), Seidel (SPHA, COMA, ASTI, FCUR, DISW, SEID), construction (CT/ET/CV/CO VA/GT/LT, MNCT..MXEA, TTHI, PARV, INDX, ABBE), maths on rows (CONS, SUMM, DIFF, PROD, DIVI, ABSO, SQRT, OSUM, MAXX, MINN, OPGT, OPLT, OPVA), CONF (switch configuration), non-sequential (NSDP detector power fraction for all / direct / ghost light, NSRR RMS radius on the detector, from the lens converted with `nonseq.from_sequential`), USER (any Python function) |
| Default merit function | `default_merit(kind="spot" / "spot_x" / "spot_y" / "spot_xy" / "wavefront" / "angular" (/ "_x" / "_y" / "_xy") / "mtf", optimization="rms" / "ptv", reference="centroid" / "chief" / "unreferenced", pupil="gaussian" (rings, arms) / "rectangular" (grid), obscuration, symmetric, delete_vignetted, field_weighting / wavelength_weighting="system" / "equal", weight)`: glass / air min / max centre and edge thickness boundaries (`glass_min`, `glass_max`, `glass_edge`, `glass_max_edge`, `air_...`, `boundary_surfaces`, `boundary_weight`), one group per configuration of a multi-configuration lens (`configs`, `config_weights`). `apply_default_merit(lens, start_at=, keep=, ...)` attaches it, keeping the rows above `start_at` or your own rows; the options are saved with the lens as `merit_function.wizard` |
| Local optimisation | `optimize`: damped least squares (Levenberg-Marquardt with Marquardt scaling, several damping values per cycle), bound handling, Lagrange-multiplier hard constraints with second-order correction. `orthogonal_descent`: derivative-free, line searches along orthonormal directions rotated each cycle to follow the valley (Rosenbrock rotation, Palmer orthonormalisation, parabolic line search clipped to the bounds), hard constraints by a stiffening penalty; takes a `MeritFunction` or any `f(system)`. `minimize_od(f, x0, lo, hi)` runs it on a plain vector, e.g. object positions in a non-sequential scene |
| Global optimisation | `global_search` (Latin-hypercube multi-start, keeps the best distinct designs), `hammer` (perturb + re-optimise, optional glass moves) |
| Glass substitution | `glass_substitution` (trial substitution with re-optimisation), `nearest_glasses`, `snap_to_catalog` (model glass to nearest real glass) |
| Tolerancing | operands TRAD, TCUR, TFRN, TCON, TTHI, TPAR, TIND, TABB, TSDX/Y, TSTX/Y, TEDX/Y, TETX/Y; `default_tolerances`; compensators (back focus by optimisation, paraxial focus, or any list of parameters); criteria RMS spot / RMS wavefront / MTF / merit function / callable; `sensitivity_analysis` (+ RSS estimate, worst offenders), `inverse_sensitivity`, `monte_carlo` (normal / uniform / parabolic / endpoint, yield, percentiles, best and worst lenses) |

Decentres and tilts are modelled with coordinate breaks around the surface or element plus an exact
coordinate return, so the rest of the lens stays put (tested to 1e-14). Perturbed lenses are copies.

## Layout

| Module | Contents |
|---|---|
| `materials.py`, `glass_data.py` | Dispersion formulas (all 13 Zemax AGF formulas), built-in SCHOTT catalog (all 156 current preferred and inquiry glasses from the 2025 SCHOTT data sheet, `schott_catalog.py`, plus obsolete types such as SF58, FK54, KZFS1, LAF10, LAF21), the current OHARA, HOYA, CDGM, SUMITA and HIKARI catalogs (990 glasses from each maker's own data sheet, `vendor_catalogs.py`, regenerated by `tools/gen_vendor_catalogs.py`; plain names resolve in that catalog order, so `F2` is SCHOTT and `CDGM:F2` is CDGM) + fused silica, CaF2, sapphire, MgF2, PMMA, polycarbonate, and an INFRARED catalog (germanium, silicon, ZnSe, ZnS, AMTIR-1); model glasses (nd/Vd); AGF catalog loader; `MaterialLibrary` resolving names like `"N-BK7"`, `"SCHOTT:N-BK7"`, `"1.62,36.4"`, `1.5`, `"MIRROR"`; `library.search("bk7")` lists glass specs containing a substring. |
| `surfaces.py` | Standard (sphere/conic), EvenAsphere, OddAsphere, Toroidal (incl. cylinders), XYPolynomial freeform, Paraxial (ideal lens), BinaryPhase (diffractive), DiffractionGrating (linear grating), CoordinateBreak; circular/annular/rectangular/elliptical apertures and obscurations. |
| `system.py` | `OpticalSystem`: surfaces + aperture (EPD, image F/#, object NA, stop size, working F/#), fields (angle, object height, paraxial or real image height), wavelengths, ray aiming, global surface frames, JSON serialisation. |
| `paraxial.py` | y-nu trace; EFL/BFL/FFL, entrance/exit pupils, marginal and chief rays, magnification, F/#, NA, Lagrange invariant. Works with mirrors. |
| `raytrace.py` | Vectorised exact ray trace (N rays per call): intersections, normals, directions, cumulative OPL per surface, miss/TIR/vignetting flags; ray generation from normalised field/pupil coordinates with paraxial or real ray aiming. |
| `analysis/` | All analyses (table above); `metrics.py` holds scalar operands for optimisation and tolerancing. |
| `optimize/` | Variables, solves, operands and merit function editor, damped least squares, orthogonal descent, global search / hammer, glass substitution, tolerancing (see above). |
| `plot.py` | Optional matplotlib helpers that draw analysis dicts (no computation). |
| `io/` | Native JSON format; Zemax `.zmx` importer (common subset). |
| `multiconfig.py` | `MultiConfig` table (operand rows x configurations), switching, cell parsing shared by front ends. |
| `vignetting_factors.py` | Set Vignetting / Clear Vignetting: per-field pupil decentre, compression and angle so each field's beam passes every surface aperture and fixed semi-diameter (`lens.set_vignetting()`, `lf.set_vignetting(lens, angle='auto')`, `lens.clear_vignetting()`); the ray generator applies the factors at defined fields. |
| `compose.py` | Scale surfaces and systems, reverse a group of surfaces, insert one lens into another (`insert_lens`), delete a range of surfaces with variables, solves and merit operands renumbered (`delete_surfaces`). |
| `nonseq/` | Non-sequential objects, sources, scene + JSON (`system.py`), tracer with ray splitting (`trace.py`), sequential-to-non-sequential conversion (`convert.py`). |
| `samples.py` | Example systems (singlet, achromat, parabola, Cassegrain) and a paraxial focus solve. |

## Conventions

* Surface 0 = object, last = image; `thickness` is to the next surface; `material` is the medium after the surface.
* Radii positive with centre of curvature to the right. Mirrors use `material="MIRROR"` and negative thickness afterwards.
* Lens units mm by default; wavelengths in micrometres; field angles in degrees. A positive field angle means rays with positive slope (object at negative y), as in Zemax.
* OPD sign: `W = OPL(chief) - OPL(ray)` referenced to a sphere centred on the primary chief-ray image point through the paraxial exit pupil, so `ey = -(R/n') dW/dy`.

## Validation highlights (see `tests/`)

Glass indices match catalog nd/Vd for every built-in glass; thick-lens EFL/BFL match closed form to 1e-12;
single-surface spherical aberration matches the exact trigonometric formula; tilted-plate displacement exact;
parabola, classical Cassegrain and ellipsoidal mirror (finite conjugates) image perfectly (RMS < 1e-10, OPD < 1e-5 waves);
ideal lens is perfect off-axis; real rays converge to paraxial values; ray fans and OPD agree via ey = -(R/n') dW/dy;
fold mirrors, coordinate-break round trips, real ray aiming, real-image-height fields, diffractive lens dispersion.

Analysis tests (`tests/test_analysis_quality.py`): perfect-lens FFT and Huygens PSF peak = Airy peak (1%), Strehl 1;
FFT/Huygens MTF = analytic diffraction MTF (3e-3); Airy encircled energy 0.838 / 0.910 at the first two dark rings;
Strehl of a known defocus = Marechal and Zernike Z4 = W020/2; geometric MTF and encircled energy of a uniform blur disk
= 2 J1(x)/x and (r/b)^2; Seidel transverse/longitudinal spherical, distortion, lateral colour, field curvature and axial
colour agree with small-aperture real rays (<0.5%), W040/W131/W220 agree with the OPD map, parabola S1 = 0, asphere
term = 8 a4 y^4 dn; ideal-lens distortion 0 (f-tan) and tan(t)/t - 1 (f-theta); relative illumination = cos^4;
vignetting area fraction; Fresnel plate transmission (1-R)^2 and full p-transmission at Brewster's angle; thick-lens
principal planes; Zernike orthonormality and exact fit recovery.

## Not yet implemented

Thermal glass effects, gradient index, Zernike sag surfaces, object-space
telecentric systems, multi-configuration import from .zmx. Optimisation gaps vs Zemax: orthogonal descent, multi-start
genetic global search, TIRR (irregularity) tolerances, multi-configuration tolerancing.
Analysis gaps vs Zemax: physical optics propagation / Gaussian beams, extended-source geometric image
analysis, thin-film coatings and bulk absorption in polarisation/transmission, annular Zernikes, diffractive and
odd/XY-polynomial terms in the Seidel sums. The FFT PSF/MTF ignores off-diagonal pupil scaling (fields with both
x and y components on strongly anamorphic systems); use the Huygens PSF there. The ideal `Paraxial` surface's OPD
is exact only for collimated input, so diffraction results of ideal lenses at finite conjugates show spurious OPD.

## License

lensforge is released under the [MIT License](LICENSE): you may use, copy, modify, merge, publish,
distribute, sublicense and sell it, provided the copyright notice and license text are kept in copies or
substantial portions of it. It comes with no warranty.

### Third-party data

The license covers lensforge's own code and files. Some bundled data comes from other sources, which keep
whatever terms they have. Numerical constants such as dispersion coefficients and lens prescriptions are
generally treated as facts rather than creative works, but check the source yourself if you redistribute
the data on its own. This is a summary, not legal advice.

| Data | Where | Source and terms |
|---|---|---|
| SCHOTT glass catalog | `lensforge/schott_catalog.py` | SCHOTT "optical glass overview" data sheet (2025-11-13), freely downloadable from schott.com. The same coefficients are in the public-domain refractiveindex.info database. |
| Obsolete SCHOTT glasses | `lensforge/glass_data.py` (`_SCHOTT_LEGACY`) | Coefficients from the SCHOTT.AGF catalog files distributed with Zemax (2008 and 2018 releases). |
| OHARA, HOYA, CDGM, Sumita, Hikari catalogs | `lensforge/vendor_catalogs.py` | The makers' published Excel data sheets, as redistributed in the [`opticalglass`](https://pypi.org/project/opticalglass/) package (BSD license). Generated by `tools/gen_vendor_catalogs.py`. |
| Smith prescriptions | `examples/ModernLensDesignSmith/` | Taken from Warren J. Smith, *Modern Lens Design*, 2nd ed. (McGraw-Hill, 2005), which is copyrighted. Many of its designs come from patents, some may still be patented, and others may be protected in other ways. The MIT license does not cover these designs and grants no rights to them; check before using one commercially. The files are numerical models with figure references for study and validation; the book's text and figures are not reproduced. |
| Arducam LK004 models | `examples/arducam-lk004/` | lensforge's own designs fitted to Arducam's published specs (not Arducam prescriptions). The 6 mm model starts from US patent 6,549,344 B2; US patent texts are public domain. "Arducam" is a trademark of its owner. |
| M12 lenses from patents | `examples/m12-patents/` | Numerical examples of US patents 7,903,349 B2 and 8,040,618 B2 (Fujinon) and 11,442,251 B2 (Ningbo Sunny Automotive Optech), entered as printed. US patent texts are public domain, but the designs may still be patented: the MIT license grants no rights to them. No vendor data. |
| Stock lens catalogs | not bundled | Vendor stock lens data (Thorlabs, Edmund Optics, Newport and others, as `.zmx` files or Zemax `.ZMF` catalogs) is the makers' and Ansys's copyright and is not distributed with lensforge; File > Insert Stock Lens imports files you download yourself. The `.ZMF` reader (`lensforge/stock.py`) is lensforge's own implementation of the file layout. The "LensForge Demo" parts are generic designs computed by lensforge, not any maker's products. |
