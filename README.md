# Case for the Treedix 6-channel LCD servo tester

Board: [Treedix RC Digital Servo Tester, LCD, 6 channels](https://www.amazon.com/dp/B0G3X138V7)
(Treedix TRX10-0075, Amazon B0G3X138V7), 83.1 x 60.7 mm.

Snap-fit printed case: base tray (board on 4 heat-set inserts), lid with
windows for the LCD, servo header and switch, slots for the 6 sliders,
and 6 captive button plungers. No supports, no brims.

| Assembled | Exploded | Base + board |
|---|---|---|
| ![assembled](images/assembled.png) | ![exploded](images/exploded.png) | ![base](images/base_with_board.png) |

## Layout

| Path | What |
|---|---|
| `cad/servo_tester_case.py` | parametric source (params block at top) + fit checks |
| `cad/servo_tester_case.FCStd` | generated model with a reference board |
| `stl/` | print-ready STLs in print orientation |
| `tools/build.sh` | full rebuild: CAD, checks, STLs, renders |
| `tools/render_asm.py` | headless Blender renders into `images/` |

## Rebuild

```
tools/build.sh                 # ~1 min; fails on any FAIL check
tools/build.sh --skip-renders
```

Needs AstoCAD/FreeCAD (`astocadcmd-iso` or `freecadcmd`, override with
`FREECAD_CMD`) and Blender (`BLENDER`). Logs land in `build/` (ignored).

## Parts

| File | Qty | Orientation | Supports | Notes |
|---|---|---|---|---|
| `stl/servo_tester_base.stl` | 1 | floor down | none | 4 x RX-M3x5.7 inserts |
| `stl/servo_tester_lid.stl` | 1 | top face down | none | 5 snap tabs |
| `stl/servo_tester_plunger_x6.stl` | 6 | stem top down | none | captive buttons |
| `stl/servo_tester_slider_cap_testset.stl` | 3 | top face down | none | socket +0.1/+0.2/+0.3, marked 1/2/3 grooves |
| `stl/servo_tester_slider_cap_fitNN.stl` | 6 | top face down | none | print 6 of the size that grips |

PLA, 0.2 mm layers, 3 walls, 20% infill. Outer size 91.2 x 68.3 x 21.8 mm.

## Hardware

| Item | Qty |
|---|---|
| ruthex RX-M3x5.7 heat-set insert (4.0 x 6.7 pilot) | 4 |
| M3x6 socket head screw (board to bosses) | 4 |

## Assembly

1. Press the 4 inserts into the base bosses.
2. Screw the board down with 4 x M3x6.
3. Drop the 6 plungers into the lid holes from the underside.
4. Hold the lid top-down, lower the base + board onto it (plungers stay
   seated), press until the 5 tabs click over the bumps.
5. Slider caps: press a test cap onto a lever through the slot (turn it
   90 deg if the cross socket doesn't line up with the blade). Use the
   loosest size that still holds, print 6 of it. Leave a small gap
   between cap and lid so it doesn't rub.

## Measure when the board arrives

XY positions were scaled from the listing's top-down photo; every height
is an estimate. Caliper from the PCB top, update the constants in
`cad/servo_tester_case.py`, then run `tools/build.sh`.

| Constant | Estimate | What to measure |
|---|---|---|
| `H_SLIDER_BODY` | 7.0 | slide pot metal body top |
| `H_LEVER_TIP` | 12.0 | lever tip (caps reach down the slot) |
| `LEVER_W`, `LEVER_T` | 1.6 x 3.1 | flat lever tab, across x along the slot (cap socket) |
| `H_BTN_TOP` | 8.0 | tactile plunger top (from print test: 5.0 left the lid ~3 mm open) |
| `H_HEADER`, `H_LCD`, `H_TERM`, `H_SWITCH` | 8.5, 3.5, 10, 6 | part tops |
| `UNDER`, `PCB_T` | 2.5, 1.6 | pins under board, PCB thickness |
| `HOLE_DX/DY`, `HOLE_D` | 77.3 x 54.8, 3.2 | hole spacing / dia |
| `SL_X`, `BTN_PY` | photo | slider/button centres (11.1 pitch) |

Plungers tolerate a button top from about 7.5 to 9.2 mm above the PCB
(`PL_PLAY` = 1.2 mm free lift before the seat).

Risks, most likely first: cap socket orientation/size vs the real lever
(`LEVER_W/T`, `CAP_FITS`); hole spacing off (insert bosses miss);
USB-C/switch protruding past the edge more than `GAP_L` = 1.0.

## License

MIT, see `LICENSE`.
