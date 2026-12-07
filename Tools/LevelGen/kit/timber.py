"""The timber frame under a corrugated sheet roof (2026-12-05; user, of the yard's garage roof: "There is nothing holding those sheet
metals", a photo of a steel-framed lean-to, "like this image except wood", then "put this in the gen when dealing with currogated
awnings"). Used by story_ground's sheet_roof (the generator) and analysis/s3_roof_frame.py (the same frame into a handcrafted map).

Top down: the sheets rest on purlins running along the roof, the purlins on rafters running down the slope, the rafters on a beam
along each line of posts (or a plate along the high edge where nothing stands), and the posts stop under the beams. All of it from
Megapack's SM_wooden_beams_05 (12 tris, 737.6 cm along its own Y, 25.4 × 34.4 cm, pivot at its centre) scaled to the timber's size.
Everything is in Unreal cm."""
import math

BEAM = "/Game/Megapack/Meshes/MiddleEast/SM_wooden_beams_05"
BEAM_LEN, BEAM_W, BEAM_D = 737.6, 25.4, 34.4
PURLIN = (6.0, 6.0)          # width, depth
RAFTER = (7.0, 12.0)
PLATE = (10.0, 15.0)
RAFTER_GAP = 150.0           # rafters at most this far apart along the roof, the end ones 15 cm in
N_PURLINS = 3                # along the slope at 10%, 50% and 90% of the way down


def roof_frame(label, axis, a0, a1, s_hi, s_lo, z_hi, z_lo, post_lines=(), merge=25.0):
    """axis: the Unreal axis the roof runs along ('x' or 'y'); it falls along the other. a0..a1: its extent along `axis`. s_hi, s_lo:
    the high and low edges' coordinates on the slope axis; z_hi, z_lo: the sheets' underside there. post_lines: the slope-axis
    coordinates of the post rows. Returns (pieces, beam_bottom) where pieces are (label, mesh, (x, y, z), (pitch, yaw, roll),
    (sx, sy, sz)) and beam_bottom(s) gives the height a post standing at s should stop at."""
    a0, a1 = min(a0, a1), max(a0, a1)
    d = 1.0 if s_lo > s_hi else -1.0                       # the slope axis's direction going down the roof
    run = abs(s_lo - s_hi)
    theta = math.degrees(math.atan2(abs(z_hi - z_lo), run))

    def under(s):
        return z_hi + (s - s_hi) / (s_lo - s_hi) * (z_lo - z_hi)

    def at(a, s, z):
        return (a, s, z) if axis == "x" else (s, a, z)

    # local Y of the beam mesh: along the roof (yaw for the length axis) or down the slope (the other yaw, rolled to the pitch)
    yaw_along = -90.0 if axis == "x" else 0.0
    yaw_slope = 0.0 if axis == "x" else -90.0
    pieces = []
    # rafters, down the slope from edge to edge
    n = max(2, math.ceil((a1 - a0 - 30.0) / RAFTER_GAP) + 1)
    length = math.hypot(run, z_hi - z_lo)
    s_c = (s_hi + s_lo) / 2.0
    for i in range(n):
        a = a0 + 15.0 + (a1 - a0 - 30.0) * i / (n - 1)
        pieces.append(("%s_Rafter%d" % (label, i), BEAM, at(a, s_c, under(s_c) - PURLIN[1] - RAFTER[1] / 2.0),
                       (0.0, yaw_slope, theta * d), (RAFTER[0] / BEAM_W, length / BEAM_LEN, RAFTER[1] / BEAM_D)))
    # purlins, along the roof on the rafters
    for k in range(N_PURLINS):
        s = s_hi + d * run * (0.1 + 0.8 * k / max(1, N_PURLINS - 1))
        pieces.append(("%s_Purlin%d" % (label, k), BEAM, at((a0 + a1) / 2.0, s, under(s) - PURLIN[1] / 2.0),
                       (0.0, yaw_along, 0.0), (PURLIN[0] / BEAM_W, (a1 - a0) / BEAM_LEN, PURLIN[1] / BEAM_D)))
    # beams under the rafters: on each post row, and a plate along the high edge unless a post row stands within `merge` of it
    lines = sorted(set(round(s, 1) for s in post_lines))
    if not any(abs(s - s_hi) < merge for s in lines):
        lines.append(s_hi + d * PLATE[0] / 2.0)

    def beam_top(s):
        return under(s) - PURLIN[1] - RAFTER[1]

    for j, s in enumerate(lines):
        pieces.append(("%s_Beam%d" % (label, j), BEAM, at((a0 + a1) / 2.0, s, beam_top(s) - PLATE[1] / 2.0),
                       (0.0, yaw_along, 0.0), (PLATE[0] / BEAM_W, (a1 - a0) / BEAM_LEN, PLATE[1] / BEAM_D)))
    return pieces, (lambda s: beam_top(s) - PLATE[1])


CUBE = "/Game/LevelPrototyping/Meshes/SM_Cube"           # 100 cm, pivot at its min corner
TIMBER_MI = "/Game/ThirdPerson/BackAlleys/Materials/MI_BackAlleys_Timber_World"


def rest_blocks(label, spots, z0, z1):
    """Timber blocks standing on a wall's top (z0) up to a beam's underside (z1), where a roof's beam sits higher than the wall
    it rests on (the covered alley's front beam on the plywood rooms' studs). spots: (x0, y0, size_x, size_y) in cm, the block's
    corner and size. Returns (label, mesh, (x, y, z), (sx, sy, sz), mats) for SM_Cube in the studs' timber."""
    if z1 - z0 < 1.0:
        return []
    return [("%s_Block%d" % (label, i), CUBE, (x, y, z0), (sx / 100.0, sy / 100.0, (z1 - z0) / 100.0), [TIMBER_MI])
            for i, (x, y, sx, sy) in enumerate(spots)]
