# Rhythm Combiner

A passive trigger and gate combiner for 1U Eurorack rows: 4 inputs, 2 outputs, no power needed. Send several rhythms to one drum, and switch parts in and out by hand.

## How it works

Each input has a three-position switch:

- **One side:** the input goes to output A
- **Middle:** off
- **Other side:** the input goes to output B

Each output is a diode OR: it goes high when any input routed to it is high. The diodes keep the inputs from feeding back into each other.

Good to know:

- The output is one diode drop below the input: roughly 0.6 V with a silicon diode, less with Schottky.
- Overlapping gates merge into one longer gate.
- It is made for positive triggers and gates, not for audio or pitch CV.

## Parts

| Qty | Part |
|---|---|
| 6 | WQP-PJ398SM 3.5 mm mono jack |
| 4 | Sub-miniature SPDT switch, ON-OFF-ON |
| 8 | Small-signal diode, DO-35 (type not specified in the schematic) |
| 2 | 100 kΩ resistor, DIN 0207, mounted upright |

## Files

| Path | Contents |
|---|---|
| `rhythm-combiner-1u.kicad_pro` | KiCad 10 project, main board (80 × 22.15 mm) |
| `rhythm-combiner-1u frontpanel.kicad_pro` | KiCad project, front panel (80.9 × 39.65 mm) |
| `fab/` | Gerbers and drill file for the main board |
| `erc.txt`, `DRC.rpt`, `copper.txt` | Check reports |

The reports cover the design files only, not a finished board.

## License

[WTFPL](LICENSE), version 2. Do what the fuck you want to. Copyright © 2026 immoreel.

Provided as is, without any warranty. Building and using it is at your own risk.

KiCad library parts keep their own license.
