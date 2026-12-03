# qwiic-power-injector

A small board that powers a Qwiic / STEMMA QT chain from USB-C, with a button that
power-cycles the chain. It is a 40 × 30 mm KiCad 10 design for JLCPCB assembly, built
entirely from scripts with [kicad-jlc-toolchain](https://github.com/ivano5342/kicad-jlc-toolchain)
(mounted at `scripts/` as a submodule) as a test of that toolchain on a new board.

![3D render, 4-layer board](render/iso.png)

## Circuit

```
USB-C 5 V ── PTC 1.5 A ── TLV62569 buck ── 3.3 V ── SY6280 switch ── Qwiic 3.3 V ── J2, J3
(power only)                                  │      (≈0.57 A limit)
                                         status LED   SW1: hold to cut port power
I2C (SDA/SCL): J2 ⇄ J3, straight through, 4.7 kΩ pull-ups on the switched rail
```

| Ref | Part | Role |
|---|---|---|
| J1 | HRO TYPE-C-31-M-12 | USB-C receptacle, power only; R1/R2 5.1 kΩ sink termination |
| F1 | 1206 PTC, 1.5 A hold | Input fuse |
| U1, L1 | TI TLV62569, 2.2 µH | 5 V → 3.33 V buck |
| U2 | Silergy SY6280 | Current-limited port switch, limit ≈ 0.57 A typ. (R6 12 kΩ) |
| SW1 | Tactile switch | Holds U2's EN low while pressed: the Qwiic ports lose power |
| D1 | Red 0603 LED | 3.3 V present |
| J2, J3 | JST SM04B-SRSS-TB | Qwiic ports (1 GND, 2 3V3, 3 SDA, 4 SCL) |
| R8, R9 | 4.7 kΩ | I²C pull-ups |

Every part has an LCSC number; the parts library is in `lib/`.

## Boards and variants

| Folder | Board |
|---|---|
| `hardware/qwinject/` | 4 layers (JLC04161H-7628 stackup), GND and 3V3 planes inside |
| `hardware/qwinject2l/` | The same circuit on 2 layers, GND routed then poured on both sides and stitched |

Each board has three builds: the default, `NOLED` (no D1/R5) and `NOPULL` (no I²C
pull-ups, for a host that already has them).

## Status

**Not fabricated or tested.** Both boards are clean on ERC, DRC (with schematic parity),
per-variant DRC and the toolchain's DFM check. Component values follow a datasheet-cited
design from another project and have not been re-derived for this board: review them
before ordering. [REPORT.md](REPORT.md) is the full test record and lists the open items.

## Build

Needs KiCad 10 and Git Bash (Windows); see [`scripts/README.md`](scripts/README.md) for setup.

```sh
git clone --recursive https://github.com/ivano5342/qwiic-power-injector.git
cd qwiic-power-injector
bash build.sh qwinject                  # 4 layers: schematic, ERC, board, place, route, DRC
bash build.sh qwinject2l --layers 2     # 2 layers
bash scripts/export.sh hardware/qwinject/qwinject.kicad_pcb all   # Gerbers, BOM, CPL, STEP per variant → output/
```

The build is deterministic: rebuilding gives a byte-identical board, so any diff after a
rebuild is a real change. Close the board in KiCad before running the scripts.

The schematics are generated from each board's `design.py`; don't edit the `.kicad_sch`
files by hand. Placement is in `place.py`, routing settings in `<board>.route.json`.

The images in `render/` come from an earlier build; the committed boards have the same
parts and placement but slightly different routing.
