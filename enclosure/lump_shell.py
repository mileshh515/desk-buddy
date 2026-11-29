"""Lump's shell for the bare Waveshare ESP32-S3-LCD-1.3 (no prism): a raised block with the screen at the top,
a hollow below it for the USB-C plug, and the cable dropping through the floor and out the back under a plinth.

Two printed parts:
  shell  the body and plinth in one piece. Print it standing up, plinth on the bed, no supports
         (the roof over the board and the top of the window are short bridges).
  cover  the back plate. Print it flat, counterbores up. Four M2 socket-head screws (M2x4 or M2x5) go through
         it into the board's brass standoffs, which also hold the board against the window.

Run with CadQuery (pip install cadquery; Python 3.10-3.12):
    python enclosure/lump_shell.py            # writes enclosure/print/shell_*.stl and enclosure/lump_shell.step
The STEP file opens in Fusion as solid bodies, so you can fillet, resize or remodel it there.

Coordinates: x across his face, y from the front face (y = 0) toward the back, z up from the desk.
Board numbers are from Waveshare's drawing (wiki: ESP32-S3-LCD-1.3, "Dimensions"). Check the starred ones
with calipers before printing; they're the ones the drawing doesn't pin down.
"""
import os
import cadquery as cq

# --- which way the board sits -------------------------------------------------------------------------
# The board is turned on its side so the USB-C port points down. USB_SIDE is the edge the port is on when
# the board is upright (screen's dark glass strip at the bottom): "right" or "left". It decides which side
# the strip ends up on, so the window lines up with the picture. The firmware rotates the picture to match.
USB_SIDE = "right"

# --- the board, upright (Waveshare drawing) -----------------------------------------------------------
PCB_W, PCB_H = 26.25, 29.22        # board outline
STACK = 11.8                        # screen glass front to the end of the brass standoffs
GLASS_W, GLASS_H = 23.4, 26.2       # screen module glass, including the dark strip along its bottom   *
ACTIVE = 23.4                       # the lit 240x240 area (square, at the top of the glass)
HOLE_DX, HOLE_DY = 23.72, 26.68     # standoff centres, across x up (upright)                          *
USB_X = 0.0                         # USB-C port centre along its edge, from the edge's middle         *

# --- the shell ---------------------------------------------------------------------------------------
CL = 0.3            # fit clearance around the board and glass
WALL = 2.4          # side and top walls
FRONT = 2.2         # front wall; the window is cut through it
RECESS = 1.0        # how deep the glass sits into the front wall
COVER = 3.0         # back cover thickness
LIP = 1.2           # the cover sits in a rebate this deep and this wide around the back opening
PLUG_ROOM = 26.0    # hollow below the board for the USB-C plug's body and the cable's bend
FLOOR = 2.0
PLINTH_W, PLINTH_D, PLINTH_H = 42.0, 32.0, 6.0
CABLE = 5.0         # cable channel width (most USB-C cables are 3.5-4.5 mm thick)
ROUND = 3.0         # outer corner radius
LEDGE, LEDGE_D = 2.5, 4.0   # ledges under the board's bottom corners: how far in from the walls, how deep from the front

# board turned on its side: across = its upright height, up = its upright width
BX, BZ = PCB_H + 2 * CL, PCB_W + 2 * CL
GX, GZ = GLASS_H + 2 * CL, GLASS_W + 2 * CL
strip = GLASS_H - ACTIVE
win_dx = (strip / 2) * (1 if USB_SIDE == "right" else -1)   # turning the board moves the strip to one side
hx, hz = HOLE_DY / 2, HOLE_DX / 2

W = BX + 2 * WALL
cav_d = STACK - RECESS                       # board cavity depth, front wall to cover
D = FRONT + cav_d + COVER
z0 = PLINTH_H                                # body starts on top of the plinth
board_z0 = z0 + FLOOR + PLUG_ROOM            # bottom edge of the board
H_body = FLOOR + PLUG_ROOM + BZ + WALL
board_zc = board_z0 + BZ / 2
y_back = D                                   # back face of the shell (cover flush with it)
y_cover = D - COVER                          # inner face of the cover


def box(x0, x1, y0, y1, z0_, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0_, centered=False).translate((x0, y0, z0_))


def shell():
    py0 = (D - PLINTH_D) / 2
    plinth = box(-PLINTH_W / 2, PLINTH_W / 2, py0, py0 + PLINTH_D, 0, PLINTH_H)
    plinth = plinth.edges("|Z").fillet(ROUND + 1).faces(">Z").edges().fillet(1.2)
    body = box(-W / 2, W / 2, 0, D, z0 - 0.01, z0 + H_body).edges("|Z").fillet(ROUND).faces(">Z").edges().fillet(2.0)
    s = plinth.union(body)

    # inside: board cavity and plug hollow, open at the back (the cover closes it)
    s = s.cut(box(-BX / 2, BX / 2, FRONT, D + 1, z0 + FLOOR, board_z0 + BZ))
    # rebate for the cover
    s = s.cut(box(-BX / 2 - LIP, BX / 2 + LIP, y_cover, D + 1, z0 + FLOOR - LIP, board_z0 + BZ + LIP))
    # glass pocket in the back of the front wall, and the window through it (bevelled outward so it doesn't shadow)
    s = s.cut(box(-GX / 2, GX / 2, FRONT - RECESS, FRONT + 0.01, board_zc - GZ / 2, board_zc + GZ / 2))
    a = ACTIVE + 0.4
    win = (cq.Workplane("XZ", origin=(win_dx, FRONT - RECESS + 0.01, board_zc)).rect(a, a)
           .workplane(offset=FRONT - RECESS + 0.02).rect(a + 2 * (FRONT - RECESS), a + 2 * (FRONT - RECESS)).loft())
    s = s.cut(win)

    # two ledges under the board's bottom corners, so it can't slide into the plug hollow while you fit the cover.
    # 45-degree undersides print without supports; they stay by the side walls, clear of the USB-C port.
    for sx in (-1, 1):
        x_in = sx * (BX / 2 - LEDGE)
        tri = (cq.Workplane("XZ", origin=(0, 0, 0))
               .polyline([(sx * BX / 2, board_z0), (x_in, board_z0), (sx * BX / 2, board_z0 - LEDGE)]).close()
               .extrude(-LEDGE_D).translate((0, FRONT, 0)))
        s = s.union(tri)

    # cable: down through the floor and plinth from under the plug, open to the back so the cable slides in,
    # then out the back of the plinth in a channel on its underside
    cx = USB_X
    s = s.cut(box(cx - CABLE / 2, cx + CABLE / 2, FRONT + cav_d / 2 - CABLE / 2, D + 1, -1, z0 + FLOOR + 0.01))
    s = s.cut(box(cx - CABLE / 2, cx + CABLE / 2, FRONT + cav_d / 2 - CABLE / 2, py0 + PLINTH_D + 1, -1, CABLE + 0.5))
    return s


def cover():
    cw, ch = BX + 2 * LIP - 2 * CL, (board_z0 + BZ + LIP) - (z0 + FLOOR - LIP) - 2 * CL
    c = cq.Workplane("XY").box(cw, ch, COVER).edges("|Z").fillet(1.0)
    # in the cover's own frame: x across, y up (board centre at y = board_zc - cover centre), z out of the back
    cz_mid = ((board_z0 + BZ + LIP) + (z0 + FLOOR - LIP)) / 2
    by = board_zc - cz_mid
    pts = [(sx * hx, by + sz * hz) for sx in (-1, 1) for sz in (-1, 1)]
    c = (c.faces(">Z").workplane(origin=(0, 0, COVER / 2)).pushPoints(pts)
         .cboreHole(2.4, 4.3, 2.1))
    # cable notch at the bottom edge, matching the slot
    c = c.cut(box(USB_X - CABLE / 2, USB_X + CABLE / 2, -ch / 2 - 1, -ch / 2 + LIP + CL + 0.5, -COVER, COVER))
    return c


def placed_cover():
    """The cover where it sits on the shell (for the preview and the STEP assembly)."""
    cz_mid = ((board_z0 + BZ + LIP) + (z0 + FLOOR - LIP)) / 2
    return cover().rotate((0, 0, 0), (1, 0, 0), 90).translate((0, y_cover + COVER / 2, cz_mid))


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(here, "print"); os.makedirs(out, exist_ok=True)
    s, c = shell(), cover()
    cq.exporters.export(s, os.path.join(out, "shell_body.stl"), tolerance=0.02, angularTolerance=0.1)
    cq.exporters.export(c, os.path.join(out, "shell_cover.stl"), tolerance=0.02, angularTolerance=0.1)
    asm = cq.Assembly().add(s, name="shell").add(placed_cover(), name="cover")
    asm.save(os.path.join(here, "lump_shell.step"))
    print(f"shell {W:.1f} wide x {PLINTH_D:.1f} deep (plinth) x {z0 + H_body:.1f} tall; body {D:.1f} deep")
    print(f"window offset {win_dx:+.1f} mm (USB_SIDE={USB_SIDE}); board bottom edge at z={board_z0:.1f}")
