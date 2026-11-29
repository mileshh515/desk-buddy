# Ready-to-print parts

Binary STLs for the monitor mount, rendered from `../lump_monitor_mount.scad`. They're sized for the **stock case**
of the Waveshare/SpotPear ESP32-S3-LCD-1.3 prism (33.4 W × 50.1 D × 37.2 H mm; the case stays on).
Every file is watertight and lies flat on the bed.

If your case measures differently, change the numbers at the top of the `.scad` and run
`tools/export_stl.sh` to regenerate this folder.

## Monitor mount (`lump_monitor_mount.scad`)

A small adjustable shelf that sticks to the back of your monitor, so Lump peeks over the top at eye
level against a dark background. A plate sticks on, an arm hinges off it (tilt), and a cradle for
the case swivels on the arm. The thumbscrews are printed too, so you set the angle by hand.

| File | What it is |
|---|---|
| `mount_thread_test.stl` | **Print this first** (~15 min): one short screw and one knob nut, to check the printed threads on your printer |
| `mount_print_all.stl` | Everything on one plate: plate, arm, cradle, and the three thumbscrew parts |
| `mount_plate.stl` | Sticks to the monitor (double-sided foam tape such as 3M VHB on the flat lower part) |
| `mount_arm.stl` | Hinges off the plate; the cradle swivels on its end |
| `mount_cradle.stl` | Holds the case; slot at the back for the USB-C cable |
| `mount_hinge_bolt.stl` + `mount_hinge_nut.stl` | Tilt hinge: through the plate's knuckles and the arm |
| `mount_swivel_bolt.stl` | Swivel: up through the arm into the cradle's threaded hole |

Print notes: PLA or PETG, 0.2 mm layers, **supports off** (every overhang bridges or is 45° or
less). If the test nut is tight, raise `th_clear` to 0.4 in the `.scad`; if it's sloppy, drop it to 0.2.

Assembly: stick the plate to the monitor's back with the knuckles at the top, slot the arm between
the knuckles, push the hinge bolt through and spin the nut on. Screw the swivel bolt up through the
arm into the cradle, drop Lump in with the cable out the back slot, and tighten both knobs once he
looks right.


## Shell for the bare board (`../lump_shell.py`)

This is for the plain **ESP32-S3-LCD-1.3** without the prism. It's a raised block that leans back 20°, so his face
looks up at you from the desk. The angle is `TILT` in the script, and 15–25° all look right.

- **Inside:** the screen sits near the top. Below it there's a hollow for the USB-C plug, which goes into the
  port on his bottom edge. The cable runs 40 mm straight down from the board before it meets the plinth and has
  to bend. That's `CABLE_STRAIGHT` in the script, and the hollow is sized from it. For a stiffer or softer
  cable, change it: each extra millimetre makes him about a millimetre taller. At 40 mm he's 81 mm tall.
- **Cable:** it drops through a 12.5 × 7.5 mm hole in his foot and the plinth, which a USB-C plug fits through,
  then runs out the back in a channel under the plinth, so he still sits flat.
- **Plinth:** it reaches 20 mm behind him, so the lean can't tip him over.
- **Files:** the model is a CadQuery script (`pip install cadquery`, Python 3.10–3.12). It writes these STLs and
  `../lump_shell.step`, which opens in Fusion as solid bodies you can edit.

| File | What it is |
|---|---|
| `shell_body.stl` | The body and plinth in one piece. Print it as it stands, plinth on the bed, supports off. The roof over the board inside is a short sloped bridge; it's hidden and has 1 mm of headroom. |
| `shell_cover.stl` | The back plate. Print it flat with the two snap arms pointing up (counterbores on the bed), supports off. The hook tab along its top edge is a 1.2 mm overhang, which prints fine without support. |

You also need four **M2×4 or M2×5 socket-head screws**, through the cover into the board's brass standoffs.

The cover hooks in at the top and snaps in at the bottom. A tab along its top edge hooks into a slot under the
roof. Two arms on its inside, near the bottom, have barbs that click into grooves in the side walls. The grooves
stop a touch short, so the arms stay slightly bent and pull the cover in tight. The cover's top back edge and
the roof lip's front corner are bevelled, so the cover can swing in under the lip.

Assembly:
1. Screw the board to the cover, screen facing away from the cover's counterbores.
2. Thread the cable's far end down through the hole in his floor and out under the plinth, then lay it in the
   channel to the back.
3. Plug the USB-C end into the board.
4. With the cover tilted out at the bottom (about 20°), push its top tab up into the slot under the roof.
5. Swing the bottom in until both arms click. The glass drops into its pocket behind the window.

To take the cover off, put a small flat screwdriver in the notch under its bottom edge and lever. The barbs'
back faces are 45°, so a firm pull lets them go. Then swing the bottom out and unhook the top.

If the snap is too stiff or too loose, change these in `lump_shell.py`:
- `BARB` (0.6 mm) is how far the barbs stick out. Smaller makes it easier to snap in and easier to pull off.
- `ARM_T` (1.2 mm) is the arms' thickness. Thinner makes them bend more easily.
- `PRELOAD` (0.1 mm) is how hard the cover is pulled in once it's seated.

Before printing, check the numbers marked `*` at the top of `lump_shell.py` with calipers: the standoff spacing,
the glass size, and where the USB-C port sits along the bottom edge.

The firmware draws for a bare screen (`PRISM_MIRROR = false` in `firmware/src/main.cpp`). For the prism, set it
back to `true`.
