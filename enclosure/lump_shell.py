"""Lump's shell for the bare Waveshare ESP32-S3-LCD-1.3 (no prism): a raised block leaning back so his face looks up
at you from the desk, with a hollow below the board for the USB-C plug, and a hole down through his foot and the plinth
(wide enough to thread a USB-C plug through) into a channel that takes the cable out the back.

Two printed parts:
  shell  the body and plinth in one piece. Print it as it stands, plinth on the bed, supports off. The roof
         inside over the board is a short sloped bridge (hidden; it has a millimetre of headroom), and the
         window's top edge is bevelled so it prints cleanly at the lean.
  cover  the back plate. Print it flat, inside face down (the hook tab sits on the bed), supports off. It
         presses the board against the front wall, so the board needs no screws. A tab along its top edge
         hooks into a slot under the roof; swing the cover's bottom in and two low bumps on its side edges click
         into grooves in the rebate walls. A slit beside each bump lets the edge flex. The cover's top back edge
         is bevelled so it can swing under the roof's lip. To take it off, put a small flat screwdriver in the
         notch under its bottom edge and lever.

Run with CadQuery (pip install cadquery; Python 3.10-3.12):
    python enclosure/lump_shell.py            # writes enclosure/print/shell_*.stl and enclosure/lump_shell.step
The STEP file opens in Fusion as solid bodies, so you can fillet, resize or remodel it there.

Coordinates: x across his face, y from the front toward the back, z up from the desk. The body is modelled
upright and then leaned back by TILT about its bottom back edge.
Board numbers are from Waveshare's drawing (wiki: ESP32-S3-LCD-1.3, "Dimensions"). Check the starred ones
with calipers before printing; they're the ones the drawing doesn't pin down.
"""
import math
import os
import cadquery as cq

TILT = 20.0         # how far he leans back, in degrees (15-25 looks right on a desk)

# --- the board, upright: USB-C port on the bottom edge (Waveshare drawing) ------------------------------
PCB_W, PCB_H = 26.25, 29.22        # board outline
STACK = 11.8                        # screen glass front to the end of the brass standoffs
GLASS_W, GLASS_H = 23.4, 26.2       # screen module glass, including the dark strip along its bottom   *
ACTIVE = 23.4                       # the lit 240x240 area (square, at the top of the glass)
HOLE_DX, HOLE_DY = 23.72, 26.68     # standoff centres, across and up                                  *
USB_X = 0.0                         # USB-C port centre along the bottom edge, from the middle          *

# --- the shell ---------------------------------------------------------------------------------------
CL = 0.3            # fit clearance around the board and glass
WALL = 2.4          # side walls
ROOF = 3.3          # roof above the cover's top edge; it holds the slot for the cover's hook
HEADROOM = 1.0      # extra room over the board's top edge (the roof above it is a sloped bridge)
FRONT = 2.2         # front wall; the window is cut through it
RECESS = 1.0        # how deep the glass sits into the front wall
COVER = 3.0         # back cover thickness
LIP = 1.2           # the cover sits in a rebate this deep and this wide around the back opening
CABLE_STRAIGHT = 40.0   # how far the cable runs straight down from the board's bottom edge before it reaches the
                        # plinth and has to start bending; set it to what your cable needs (the hollow is sized from it)
FLOOR = 6.0         # thick enough that the cover clears the plinth as it goes straight in
PLINTH_W, PLINTH_H = 42.0, 8.0         # tall enough for the cable channel underneath, with a 2.5 mm roof
PLINTH_FRONT, PLINTH_BACK = 4.0, 20.0   # how far the plinth reaches in front of and behind his foot
PLUG_W, PLUG_D = 12.5, 7.5   # hole down through his foot and the plinth, big enough to pass a USB-C plug through
CABLE = 5.0         # cable channel width under the plinth (most USB-C cables are 3.5-4.5 mm thick)
ROUND = 3.0         # outer corner radius
LEDGE, LEDGE_D = 2.5, 4.0   # ledges under the board's bottom corners: how far in from the walls, how deep from the front
HOOK_H, HOOK_T = 1.2, 1.4   # the tab on the cover's top edge: how far it reaches up into the roof, and how thick
HOOK_PLAY = 0.5     # room behind the tab in its slot, so it can tip as the cover swings in
BEVEL = 1.8         # how far the cover's top back edge is bevelled down, so it clears the roof's lip as it swings
# detents near the cover's bottom: a low bump on each side edge clicks into a groove in the rebate wall. A slit
# beside each bump leaves a thin beam along the edge that flexes as the bump rides over the wall.
BUMP = 0.6          # how far the bumps stand out from the cover's edge (the edge gap is CL, so they overlap by BUMP - CL)
BUMP_L = 4.0        # bump length along the edge
BEAM = 1.2          # the flexing beam's thickness; thinner is easier to click in
SLIT, SLIT_L = 0.8, 18.0   # the slit behind it: width, and length (longer is easier)

BX, BZ = PCB_W + 2 * CL, PCB_H + 2 * CL
GX, GZ = GLASS_W + 2 * CL, GLASS_H + 2 * CL
win_dz = (GLASS_H - ACTIVE) / 2              # the dark strip is at the bottom, so the picture sits a little high
hx, hz = HOLE_DX / 2, HOLE_DY / 2

W = BX + 2 * WALL
cav_d = STACK - RECESS                       # board cavity depth, front wall to cover
D = FRONT + cav_d + COVER
z0 = PLINTH_H                                # the body's foot, on top of the plinth
t = math.radians(TILT)
# the hollow below the board for the USB-C plug and the cable: the cable runs down the middle of the cavity, through
# the floor, and on through the foot (which is longer there because he leans back) to the top of the plinth
PLUG_ROOM = CABLE_STRAIGHT - FLOOR - (D - (FRONT + cav_d / 2)) * math.tan(t)
board_z0 = z0 + FLOOR + PLUG_ROOM            # bottom edge of the board (before leaning)
cav_top = board_z0 + BZ + HEADROOM          # underside of the roof
z_reb = cav_top + LIP                        # top of the cover's rebate
H_body = z_reb + ROOF - z0
bump_z = z0 + FLOOR - LIP + CL + 3 + SLIT_L / 2   # height of the bumps: middle of the slits, which start 3 mm up
board_zc = board_z0 + BZ / 2
y_cover = D - COVER                          # inner face of the cover
bump_y = y_cover + 1.2                       # ... and how far into the rebate they sit (they're 45-degree ridges)
FOOT = D * math.tan(t) + 2                   # extra body below the floor, trimmed flat after leaning
y_foot = D - D / math.cos(t)                 # where his front edge meets the plinth after leaning
plug_y = FRONT + cav_d / 2                   # the plug hole's centre (front to back), in the upright body
plug_exit = D - (D - plug_y) / math.cos(t)   # ... and where it meets the top of the plinth
py0, py1 = y_foot - PLINTH_FRONT, D + PLINTH_BACK


def box(x0, x1, y0, y1, z0_, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0_, centered=False).translate((x0, y0, z0_))


def lean(shape):
    """Lean back by TILT about the body's bottom back edge."""
    return shape.rotate((0, D, z0), (1, D, z0), -TILT)


def body_upright():
    b = box(-W / 2, W / 2, 0, D, z0 - FOOT, z0 + H_body).edges("|Z").fillet(ROUND).faces(">Z").edges().fillet(2.0)
    # inside: board cavity and plug hollow, open at the back (the cover closes it)
    b = b.cut(box(-BX / 2, BX / 2, FRONT, D + 1, z0 + FLOOR, cav_top))
    b = b.cut(box(-BX / 2 - LIP, BX / 2 + LIP, y_cover, D + 1, z0 + FLOOR - LIP, z_reb))
    # slot under the roof for the cover's top tab (the tab sits on the cover's inner half, so the roof's back lip
    # holds it)
    hw = BX / 2 + LIP - 2
    b = b.cut(box(-hw, hw, y_cover - 0.2, y_cover + HOOK_T + HOOK_PLAY, z_reb - 0.01, z_reb + HOOK_H + 0.3))
    # and bevel the lip's lower front corner, so the cover's top edge rides under it as it swings in
    ly = y_cover + HOOK_T + HOOK_PLAY
    b = b.cut(cq.Workplane("YZ", origin=(-W, 0, 0)).polyline([(ly - 0.01, z_reb - 0.01), (ly + 1.0, z_reb - 0.01),
                                                                (ly - 0.01, z_reb + 1.0)]).close().extrude(2 * W))
    # V grooves in the rebate's side walls for the cover's bumps
    d, xw = BUMP - CL + 0.05, BX / 2 + LIP
    for sx in (-1, 1):
        b = b.cut(cq.Workplane("XY", origin=(0, 0, bump_z - BUMP_L / 2 - 0.5))
                  .polyline([(sx * (xw - 0.01), bump_y - d), (sx * (xw + d), bump_y), (sx * (xw - 0.01), bump_y + d)])
                  .close().extrude(BUMP_L + 1))
    # a notch under the cover's bottom edge, for a screwdriver to lever it out
    b = b.cut(box(-5, 5, y_cover - 0.01, D + 1, z0 + 0.05, z0 + FLOOR - LIP + 0.01))
    # glass pocket in the back of the front wall, and the window through it (bevelled outward so it doesn't
    # shadow the picture, and so its top edge isn't a flat overhang when he leans back)
    b = b.cut(box(-GX / 2, GX / 2, FRONT - RECESS, FRONT + 0.01, board_zc - GZ / 2, board_zc + GZ / 2))
    a, grow = ACTIVE + 0.4, FRONT - RECESS
    win = (cq.Workplane("XZ", origin=(0, FRONT - RECESS + 0.01, board_zc + win_dz)).rect(a, a)
           .workplane(offset=FRONT - RECESS + 0.02).rect(a + 2 * grow, a + 2 * grow).loft())
    b = b.cut(win)
    # ledges under the board's bottom corners, so it can't slide into the plug hollow while you fit the cover.
    # 45-degree undersides print without supports; they stay by the side walls, clear of the USB-C port.
    for sx in (-1, 1):
        tri = (cq.Workplane("XZ").polyline([(sx * BX / 2, board_z0), (sx * (BX / 2 - LEDGE), board_z0),
                                            (sx * BX / 2, board_z0 - LEDGE)]).close()
               .extrude(-LEDGE_D).translate((0, FRONT, 0)))
        b = b.union(tri)
    return b


def shell():
    body = lean(body_upright()).cut(box(-50, 50, py0 - 50, py1 + 50, z0 - 50, z0))   # trim the foot flat
    plinth = box(-PLINTH_W / 2, PLINTH_W / 2, py0, py1, 0, PLINTH_H + 0.01)
    plinth = plinth.edges("|Z").fillet(ROUND + 1).faces(">Z").edges().fillet(1.2)
    s = plinth.union(body)
    # the cable goes straight down from the port, through his floor, foot and the plinth, in a hole wide enough to
    # thread a USB-C plug through; then it runs out the back in a channel under the plinth
    s = s.cut(lean(box(USB_X - PLUG_W / 2, USB_X + PLUG_W / 2, plug_y - PLUG_D / 2, plug_y + PLUG_D / 2,
                       z0 - FOOT - 20, z0 + FLOOR + 0.01)))
    s = s.cut(box(USB_X - CABLE / 2, USB_X + CABLE / 2, plug_exit - 4, py1 + 1, -1, CABLE + 0.5))
    return s


def cover_dims():
    z_lo, z_hi = z0 + FLOOR - LIP, z_reb
    return BX + 2 * LIP - 2 * CL, (z_hi - z_lo) - 2 * CL, (z_hi + z_lo) / 2


def cover():
    cw, ch, cz_mid = cover_dims()
    c = cq.Workplane("XY").box(cw, ch, COVER).edges("|Z").fillet(1.0)
    # in the cover's own frame: x across, y up (y = height - cz_mid), z out of the back
    # tab along the top edge, on the inner half, that hooks into the slot under the roof
    tw = cw / 2 - 2
    c = c.union(box(-tw, tw, ch / 2 - 0.5, ch / 2 + HOOK_H, -COVER / 2, -COVER / 2 + HOOK_T))
    # bevel the top back edge (behind the tab), so it swings in under the roof's lip
    bev = (cq.Workplane("YZ", origin=(-cw, 0, 0))
           .polyline([(ch / 2 + 0.01, -COVER / 2 + HOOK_T), (ch / 2 + 0.01, COVER / 2 + 0.01),
                      (ch / 2 - BEVEL, COVER / 2 + 0.01)]).close().extrude(2 * cw))
    c = c.cut(bev)
    # bumps on the side edges (45-degree ridges, so they print flat and ride in and out), each on a thin beam
    # left by a slit through the cover
    yb, zb = bump_z - cz_mid, -COVER / 2 + (bump_y - y_cover)
    for sx in (-1, 1):
        e = sx * cw / 2
        c = c.union(cq.Workplane("XZ", origin=(0, yb + BUMP_L / 2, 0))
                    .polyline([(e - sx * 0.01, zb - BUMP), (e + sx * BUMP, zb), (e - sx * 0.01, zb + BUMP)])
                    .close().extrude(BUMP_L))
        xi = e - sx * BEAM
        c = c.cut(box(min(xi, xi - sx * SLIT), max(xi, xi - sx * SLIT), yb - SLIT_L / 2, yb + SLIT_L / 2, -COVER, COVER))
    return c


def placed_cover():
    """The cover where it sits on the shell (for the preview and the STEP assembly)."""
    _, _, cz_mid = cover_dims()
    # stand it up (its y becomes z) and turn it so the counterbores face out the back
    c = cover().rotate((0, 0, 0), (1, 0, 0), 90).rotate((0, 0, 0), (0, 0, 1), 180)
    return lean(c.translate((0, y_cover + COVER / 2, cz_mid)))


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(here, "print"); os.makedirs(out, exist_ok=True)
    s, c = shell(), cover()
    cq.exporters.export(s, os.path.join(out, "shell_body.stl"), tolerance=0.02, angularTolerance=0.1)
    cq.exporters.export(c, os.path.join(out, "shell_cover.stl"), tolerance=0.02, angularTolerance=0.1)
    asm = cq.Assembly().add(s, name="shell").add(placed_cover(), name="cover")
    asm.export(os.path.join(here, "lump_shell.step"))
    bb = s.val().BoundingBox()
    print(f"shell {bb.xlen:.1f} wide x {bb.ylen:.1f} deep x {bb.zlen:.1f} tall, leaning back {TILT:g} degrees")
