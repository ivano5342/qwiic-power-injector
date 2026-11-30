# qwiic-power-injector

@scripts/README.md

The toolchain reference above comes from the `scripts/` submodule. Project-specific notes
go below: what the boards are, decisions made, and anything that overrides the toolchain
defaults.

## Project notes

A "Qwiic power injector" built as a reuse test of the toolchain: USB-C 5 V in, PTC fuse,
TLV62569 3.3 V buck, SY6280 current-limited port switch with a power-cycle button (SW1),
status LED, and two Qwiic ports with I2C wired straight through. Variants: `NOLED`, `NOPULL`.

- `hardware/qwinject/`: 4 layers (GND / +3V3 planes on the inner layers).
- `hardware/qwinject2l/`: the same circuit on 2 layers; its `design.py` reuses
  `../qwinject/design.py`. GND is routed as tracks, then poured on both layers and stitched.
- Rebuild a board from nothing: `bash build.sh <board> [--layers 2]`.
- `REPORT.md` is the test record and has the open items. Component values follow a
  datasheet-cited design from another project and have not been re-derived for this board:
  review before ordering.
