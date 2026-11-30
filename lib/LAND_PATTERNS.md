# Land-pattern checks for `parts.pretty`

CLAUDE.md requires every imported (EasyEDA) footprint to be checked against the
datasheet's recommended land pattern before use. One row per footprint; add a row
when a footprint is imported, and note any fix in the commit that makes it.
Datasheets: `scripts/get_datasheet.py <C#>`, listed in `docs/datasheets/index.csv`.

"Span" is the pad's inner and outer edge, measured from the footprint centre along
the part. "Toe" is how far the pad extends past the chip end at nominal length.
The reference is KiCad's stock IPC-7351 nominal footprint (`C_0402_1005Metric` etc.).

| Footprint | Parts (LCSC) | Datasheet land pattern | Chip, from datasheet | Pads | Verdict |
|---|---|---|---|---|---|
| C0402 | C1525 CL05B104KO5NNNC | Samsung MLCC catalogue p76: rule only, land width 2/3 W < b < W, 2/3 T < a < T | 1.0 x 0.5, T 0.55 max (p25). Yageo, same size: terminations 0.15-0.35 | 0.50 x 0.54, span 0.17-0.67, toe 0.17 | OK, unchanged. Width 0.54 just over Samsung's b < W = 0.5 (KiCad's is 0.62). Terminations land fully on the pads |
| C0603 | C19702 CL10A106KP8NNNC (checked on C14663 CC0603KRX7R9BB104, same size) | Yageo X7R spec: none (p15 gives soldering method only) | 1.6 ±0.1 x 0.8 ±0.1 x 0.8; terminations 0.2-0.6, gap >= 0.4 (p3, code DA) | 0.80 x 0.90, span 0.30-1.10, toe 0.30 | OK, unchanged. Terminations land fully at the tolerance limits; KiCad: 0.90 x 0.95 at +/-0.775 |
| R0402 | C25744 0402WGF1002TCE (same series as the parts used here) | Uniroyal thick-film spec: none | 1.00 ±0.10 x 0.50 ±0.05 x 0.35; bottom termination 0.25 ±0.10 (p4) | 0.566 x 0.54, span 0.15-0.71, toe 0.21 | OK, unchanged. Terminations land fully at both length limits; KiCad: 0.54 x 0.64 at +/-0.51 |
| USB-C_SMD-TYPE-C-31-M-12_1 | C165948 | HRO drawing, "recommend PCB layout" (read at 400 dpi): 8 x 0.30 and 4 x 0.60 pads on 0.5 pitch, wide pads at ±2.40 and ±3.20; pads run 0.50 to 1.64 behind the peg centres; pegs ø0.60 on 5.78; shell slots on 8.65, drilled 0.60 x 1.70 (front, 0.54 behind the pegs) and 0.60 x 1.40 (rear, 3.72 in front), copper 0.90 wide. Board edge 5.79 in front of the pegs (footprint y +4.58) | 8.94 x 7.35 | Pads 0.3 x 1.3 running 0.61 to 1.91 behind the pegs (0.11 short at the front, 0.27 long at the back); slots drilled 0.8 x 1.5 and 0.8 x 1.2 at the drawing's positions; pegs were plated pads with no annular ring | **Fixed** the pegs: NPTH 0.6. 3D model moved 2.215 mm so its shell legs sit in the slots (`model_offsets.json`). **Kept** the pad row: KiCad's stock footprint sits further back still (0.72 to 2.17), and JLC assembles this part on EasyEDA's pattern; the extra length is toe for the fillet. **Fixed** (stage 3) the four wide pads (A1B12, A4B9, B1A12, B4A9): they were 0.6 x 1.3 polygons drawn with a 0.1 mm outline, so 0.7 wide with 0.10 between VBUS and GND; now plain 0.6 x 1.3 rectangles, 0.20 apart, as the drawing. **Kept** the slots: the shell legs are 0.3 thick and 1.05 long (from the STEP), so 0.8 x 1.5 only adds play; the pegs locate the part |
| SOT-23-5_..._BR | C141836 TLV62569DBVR | TI DBV: 1.1 x 0.6, rows 2.6 apart (from memory of the TI drawing; it is an image in the PDF) | | 1.1 x 0.6 at ±1.3 | OK, unchanged |
| SOT-23-5_..._BL | C55136 SY6280AAC | Silergy AN_SY6280 p6: 0.55 x 0.80, rows 2.40 apart, pitch 0.95 | lead span 2.7-3.0, foot 0.3-0.6, lead 0.3-0.5 wide | 0.49 x 1.157, rows 2.30 apart | OK, unchanged. Longer than recommended (covers the whole foot). Pad is 0.01 narrower than the widest lead |
| CONN-SMD_4P-P1.00_SM04B-SRSS-TB-LF-SN | C160404 | JST SH sheet; compared with KiCad `JST_SH_SM04B-SRSS-TB` | | 0.6 x 1.55; tabs 1.2 x 1.8 at ±2.8 | OK, unchanged. Equal to KiCad's |
| IND-SMD_L4.0-W4.0_LQH44PN2R2MP0L | C36409 SWPA4030S2R2MT | Sunlord SWPA table: a 1.9 (gap), b 1.1, c 3.7 | 4.0 x 4.0 x 3.0, terminals 0.95 ±0.2 | Imported 1.5 x 4.0 at ±1.8 (a Murata LQH44 pattern: gap 2.1, so a long terminal overhung the inner edge) | **Fixed.** 1.4 x 3.7 at ±1.65: Sunlord's gap and length, plus 0.3 toe |
| SW-SMD_4P-L5.1-W5.1-P3.70-LS6.5-TL_H1.5 | C318884 TS-1187A | XKB drawing: pads 1.0 x 0.75, 7.0 over all in x, 4.5 over all in y | 5.1 x 5.1 | 1.0 x 0.75 at ±3.0, ±1.85 | OK, unchanged. A-B and C-D are the two terminals |
| LED-SMD_L1.6-W0.8-R-RD | C2286 KT-0603R | Kento ds section 2: two 0.7 pads, 0.7 apart; terminal 2 is the cathode | 1.6 x 0.8 x 0.6 | 0.8 x 0.8 at ±0.75; pad 1 anode | OK, unchanged. Placement rotation to confirm at the DFM stage |
| C0805 | C45783 CL21A226MAQNNNE | Samsung catalogue rule (as C0402). KiCad: 1.0 x 1.45 at ±0.95 | 2.0 x 1.25 | 1.41 x 1.35 at ±1.0 | OK, unchanged. 0.2 more toe than KiCad |
| F1206 | C46970782 PTC | No datasheet at JLC. KiCad `Fuse_1206`: 1.25 x 1.75 at ±1.4 | | 1.19 x 1.728 at ±1.45 | OK, unchanged. Part dimensions unverified |
| C0402, C0603, R0402 (more parts) | C1548; C19702; C25741, C11702, C25900, C25905, C25768, C25752 | as the first rows | | | Same footprints, same chip sizes |

Where a row says "compared with KiCad", the reference is KiCad 10's stock footprint,
which is drawn from the manufacturer's sheet; it is a second source, not the datasheet.

The C0402, C0603 and R0402 patterns are EasyEDA's, the same land patterns JLC assembles
these LCSC parts on. They are slightly smaller than IPC-7351 nominal (less toe),
about IPC's "least" density level. That is fine for reflow, and Samsung's
crack-avoidance rule favours the smaller pads.

