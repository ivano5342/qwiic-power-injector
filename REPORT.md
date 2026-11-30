# Script reuse test: the KiCad/JLC toolchain on a new board

> **Repository setup (2026-11-29):** `scripts/` is now the public submodule
> [ivano5342/kicad-jlc-toolchain](https://github.com/ivano5342/kicad-jlc-toolchain), and this
> project was set up with its `init_project.py`. Rebuild a board with `bash build.sh qwinject` or
> `bash build.sh qwinject2l --layers 2`. Built through the submodule, the 4-layer board is
> byte-identical to the board built in the original test folder, and the 2-layer board differs only in
> its two zone names (`GND pour` became `GND pour (route.py)`). The toolchain's own tests
> (`python scripts/test_gen_schematic.py`, `python scripts/test_router.py`) pass from here. The
> section below is the original test record; paths in it that point to `scripts/` files now mean the submodule.

2026-11-29 · KiCad 10.0.7

**Verdict: feasible.** The `scripts/` folder of an earlier board project, copied unchanged
(byte-identical), took a new board from a design file to DRC-clean Gerbers/BOM/CPL/STEP for two
variants with **no script edits**. Only the per-board inputs were written: `design.py`, `place.py`
and `qwinject.route.json`. What tied the scripts to their first project was naming and layout,
not logic (see "Coupling").

**Update (same day): the library name and layer count are now configurable** in this copy of
`scripts/` (see "Generalization" at the end). The library here is now named `parts`, and the same
circuit builds clean on 4 layers and on 2.

## The test board: `hardware/qwinject/`

A "Qwiic power injector", 40 × 30 mm, 4 layers, 25 parts: USB-C 5 V (power only) → PTC fuse →
TLV62569 3.3 V buck → SY6280 current-limited port switch (SW1 power-cycles the port) → two
Qwiic connectors with I²C wired straight through. Status LED. Variants: `NOLED`, `NOPULL`.
Parts reuse an already imported library, so nothing was downloaded. `lib/` now holds only the
parts these boards use. Pruning it changed the seeded footprint UUIDs, and so the order the router
takes footprints in: the committed boards are a fresh build on the pruned library (same parts,
positions and nets, ERC/DRC/parity/variants/DFM all clean), while the via counts below and the
images in `render/` are from the build before the pruning.

| Step | Script | Result |
|---|---|---|
| Link library | `link_lib.py` | OK |
| Schematic | `gen_schematic.py` | OK, 74 pins / 14 nets match the design file, 3 s |
| ERC | `erc.sh` | 1 real error (+3V3 fed through the inductor needs a PWR_FLAG), fixed in `design.py` → 0 |
| Board from schematic | `sync_pcb.py --size 40x30` | OK, 25 footprints, JLC rules and stackup, 3 s |
| Placement | `place.py` (adapted from the toolchain's `tests/router/smoketest/` example) | OK, edge check passed |
| Routing | `route.py` | 1st run: U2 GND pad (middle pin) not fanned out. With `fanout_first: true`: all routed, 44 vias, 1.2 s |
| DRC + parity | `drc.sh` | 3 silk-over-copper warnings (my label offsets) → moved → **0 / 0 unconnected / 0 parity** |
| Variant DRC | `drc_variants.py` | NOLED 0, NOPULL 0 |
| DFM | `dfm_check.py` | 0 flags. Facts: J1 courtyard 0.8 mm past the edge (intended, edge mount); C2 copper 1.0 vs 0.3 mm into its pads (0402 tombstone risk, worth a look) |
| Fab outputs | `export.sh all` | Gerbers, drill, zip, BOM, CPL, STEP per variant; LCSC on every line; BOM/CPL match. 29 s |
| Renders | `kicad-cli pcb render`, `plot_board.py` | `render/top.png`, `render/iso.png`, `render/copper.png` |

## Coupling to the first project (what to change for real reuse)

1. **(Fixed, see "Generalization")** **The library name was hard-coded** in `add_part.py`,
   `fix_models.py`, `fix_pin_types.py` and `link_lib.py`. It ends up in every footprint reference
   and in the BOM (`<lib>:C0402`). This was the main thing to make configurable.
2. **Repo layout is assumed:** `ROOT` = parent of `scripts/`; `lib/`, `reports/`, `output/` at the root;
   KiCad projects exactly two levels down (`${KIPRJMOD}/../../lib`). Copy the layout and it works.
3. **(Fixed for 2 and 4 layers, see "Generalization")** **Fab target is fixed to JLC 4-layer:** `sync_pcb.py` always creates 4 layers, and
   `apply_jlc_rules.py` refuses anything but 4 layers and writes JLC04161H-7628. A 2-layer or
   other-fab project needs a parameter here.
4. **Project-specific scripts:** a firmware pin-map generator was specific to the first project and
   was left out of the shared toolchain.
5. **(Fixed in the submodule)** **The regression tests did not come along:** `test_gen_schematic.py`,
   `test_router.py` and `make_test_board.py` needed fixtures from the first project. The
   toolchain now carries its own under `tests/`.
6. **Python dependencies:** the core pipeline needs only KiCad 10 (its bundled Python has pcbnew,
   numpy and PIL) plus any Python 3. `add_part`, `fix_models`, `check_stock` and `get_datasheet` need the
   venv (easyeda2kicad, build123d, requests), which isn't set up here. **The LCSC import path
   (`add_part.sh`) was not exercised**, because it downloads from EasyEDA.
7. **Limits that will hit other projects sooner:** `gen_schematic.py` does no symbol rotation or
   derived (`extends`) symbols, which rules out most stock KiCad op-amps and logic. The KiCad path
   fallback is `C:\Program Files\KiCad\10.0`, and variants need KiCad 10.

Minor (fixed): `plot_board.py` drew a rectangular board outline, the kind `sync_pcb.py` creates,
as one diagonal line. It now draws the rectangle.

## Per-board effort

Writing `design.py`, `place.py` and the route config is the real work for each board. Here that
took two router/DRC iterations, both settled by config or label offsets. `place.py` is a
copy-and-edit of the smoketest example; a shared, table-driven placer would remove that copy.

## Rebuild

```sh
python scripts/gen_schematic.py hardware/qwinject/design.py
bash scripts/erc.sh hardware/qwinject/qwinject.kicad_sch
rm -f hardware/qwinject/qwinject.kicad_pcb
"C:/Program Files/KiCad/10.0/bin/python.exe" scripts/sync_pcb.py hardware/qwinject/qwinject.kicad_pcb --size 40x30
"C:/Program Files/KiCad/10.0/bin/python.exe" hardware/qwinject/place.py
"C:/Program Files/KiCad/10.0/bin/python.exe" scripts/route.py hardware/qwinject/qwinject.kicad_pcb
bash scripts/drc.sh hardware/qwinject/qwinject.kicad_pcb
"C:/Program Files/KiCad/10.0/bin/python.exe" scripts/drc_variants.py hardware/qwinject/qwinject.kicad_pcb
bash scripts/export.sh hardware/qwinject/qwinject.kicad_pcb all
```

## Generalization (library name, layer count)

All changes were made in this project's copy of `scripts/`, which is now the public [kicad-jlc-toolchain](https://github.com/ivano5342/kicad-jlc-toolchain) submodule (see "Repository setup").

| File | Change |
|---|---|
| `project.py` (new) | Repo settings from `hwproject.json` at the root, all keys optional: `lib_name`, `lib_descr`, `layers` (2 or 4, for new boards). Without `lib_name`, it uses the single `lib/*.kicad_sym` it finds, so an existing single-library project needs no config file. Unknown keys and bad values are errors. `python scripts/project.py` prints the resolved settings. |
| `add_part.py`, `fix_models.py`, `fix_pin_types.py` | Use `project.lib_name()` instead of a fixed name |
| `link_lib.py` | Table entries use the configured name and description |
| `rename_lib.py` (new) | `rename_lib.py <old> <new>`: renames `lib/<old>.*` and the references inside it (symbol Footprint fields, 3D model paths, `parts.csv`). Then it sets `lib_name` in `hwproject.json`, rewrites every project's lib tables, and rewrites footprint ids in every `.kicad_pcb`, so a routed board survives. It lists the schematics to regenerate. For seeding a new repo with another project's library. |
| `apply_jlc_rules.py` | A profile for each copper count, picked from the board. **4 layers:** unchanged. **2 layers:** JLC 1-2 layer minimums (track and space 0.10/0.10 mm, everything else as multilayer), and a 1.6 mm FR-4 stackup (1.51 mm core, 1 oz outer). The 2-layer limits come from jlcpcb.com/capabilities/pcb-capabilities, checked 2026-11-29. The Dk of 4.5 is a nominal value, not JLC's. |
| `sync_pcb.py` | `--layers 2\|4` for a new board; the default is `layers` in `hwproject.json`, else 4 |
| `route.py` | New `pours` key, e.g. `{"GND": ["F.Cu", "B.Cu"]}`: board-sized pours of that net, added **after** routing. The net is still routed as tracks, so connectivity never depends on the pour; the pour only adds copper. Islands are removed, as with planes. Pours are named `<net> pour`, and `--clear` deletes them along with the tracks, so a re-route doesn't treat the old GND pour as an obstacle. A layer that is already a plane layer, a layer given as a string instead of a list, and an unknown net are all errors. For 2-layer boards, where a plane cannot share a signal layer. New `stitch` key, e.g. `{"GND": 3.0}` (net: pitch in mm): stitching vias on that lattice, placed after the zones are filled. A site is used only where a via of that net is legal (the same check as plane fan-out: clearance to all other copper on the signal layers, board edge, keep-outs, hole spacing, not in an SMD pad) and lies wholly inside the net's filled copper on every layer that net has a zone on, so each via joins at least two pours. A net without zones on 2 or more layers, or a pitch under 1 mm, is an error. |
| `add_part.sh` | Wording only |
| `plot_board.py` | Draws rectangle outlines correctly |

### How it was verified

- **No regression:** the 4-layer board, rebuilt from nothing with the changed scripts (still on the
  original library name), is **byte-identical** to the build from the original scripts. The
  build is deterministic: two clean builds with the original scripts matched.
- **Rename in place:** `rename_lib.py <old> parts` on the routed board. Afterwards
  `gen_schematic` and then `sync_pcb` reported 0 changes, and DRC gave 0 violations and 0 parity issues.
- **4 layers on `parts`, from nothing** (`bash build.sh qwinject`): ERC 0, DRC 0, both
  variants 0. The BOM reads `parts:C0603`, and the old library name is gone from the board and the outputs.
- **2 layers** (`hardware/qwinject2l/`, same circuit; `bash build.sh qwinject2l --layers 2`):
  2-layer stackup and 0.10 mm rules written to the board and project, ERC 0, DRC 0, both variants
  0, DFM 0 flags. The export has 12 Gerber/drill files and no inner layers.
  `render/copper-2l.png` shows the routing; `render/top-2l.png` and `render/bottom-2l.png` show the pour.
- **GND pour (2 layers):** with `"pours": {"GND": ["F.Cu", "B.Cu"]}` the build is still clean on DRC
  (0 violations, 0 unconnected, 0 parity), both variants and DFM. The pour fills 974 mm² on F.Cu (2 pieces,
  both on GND) and 1097 mm² on B.Cu (1 piece) of the 1200 mm² board. Two fresh builds are byte-identical. A
  `route.py --clear` on the poured board leaves 2 zones, not 4, and gives the same routing; the
  file differs from a fresh build only in UUIDs. The 4-layer build, which sets no `pours`, is
  byte-identical to the build before this change.
- **Stitching (2 layers):** with `"stitch": {"GND": 3.0}` the router adds 81 stitching vias (114 vias in
  all), on a regular lattice that skips tracks, pads and the edge (`render/copper-2l.png`). DRC
  still has 0 violations and 0 warnings, so no dangling vias; both variants and DFM are clean. Two
  fresh builds are byte-identical, and the 4-layer build, which sets no `stitch`, is still
  byte-identical. A `stitch` net with no zones, and a 0.5 mm pitch, are refused before anything is written.
- `fix_pin_types.py` and `fix_models.py` find the renamed library. `fix_models.py` gives exactly
  the same result as the original script on a copy under the old name (see "fix_models.py
  findings"). The library was restored afterwards.
- Config errors: `layers: 3` and a misspelled key both stop with a clear message.

### Still open

- **Router, 2 layers (pour added, see above):** `route.py` still cannot put a plane on a layer it
  also routes signals on, so on 2 layers GND is routed as tracks first and the `pours` fill the rest,
  tied together by `stitch` vias. Stitching checks clearance only on the signal layers and the zones.
  That is enough for what the router itself lays, but a hand-drawn track on an inner layer would not
  be avoided (DRC would catch it).
- 6 or more layers: no profile. Add one to `PROFILES` in `apply_jlc_rules.py` with its stackup.
- `add_part.sh` (EasyEDA download) is still not exercised here (Coupling item 6).

### fix_models.py findings (seen while testing, not caused by these changes)

`fix_models.py` on the original library, run with the original scripts on a copy:
- It flags `USB-C_SMD-TYPE-C-31-M-12_1` as MISMATCH (model centre 0.99 mm off). Yet
  `lib/LAND_PATTERNS.md` and `model_offsets.json` record that offset as intentional, so every
  library-wide run exits 1.
- It deletes the F.Fab body outline from that footprint and from one other.
- It rewrites every footprint with CRLF line endings. A `.gitattributes` rule
  (`*.kicad_mod eol=lf`) hides this from git; in a repo without it every footprint shows as changed.
