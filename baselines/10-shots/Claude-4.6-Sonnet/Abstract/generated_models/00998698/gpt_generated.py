
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Desk surface dimensions
    desk_width = 200   # X direction
    desk_depth = 80    # Y direction
    desk_thickness = 8 # Z (small extrusion)

    # Corner triangle cutout size
    tri_cut = 15  # size of right-angle triangle legs

    # Hexagon parameters
    hex_radius = 28  # circumradius of hexagon
    leg_height = 120  # height of hexagonal legs (extruded downward = outward since inverted)

    # Leg placement: symmetrically on opposite ends along X axis
    leg_offset_x = desk_width / 2 - hex_radius - 5
    leg_offset_y = 0

    # --- Create octagonal desk surface ---
    # Start with rectangle and cut corners
    hw = desk_width / 2
    hd = desk_depth / 2

    # Octagon points: rectangle with corners cut
    # Going around: start from top-left corner area, clockwise
    pts = [
        (-hw + tri_cut,  hd),
        ( hw - tri_cut,  hd),
        ( hw,            hd - tri_cut),
        ( hw,           -hd + tri_cut),
        ( hw - tri_cut, -hd),
        (-hw + tri_cut, -hd),
        (-hw,           -hd + tri_cut),
        (-hw,            hd - tri_cut),
    ]

    desk_surface = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(desk_thickness)
    )

    # --- Create hexagonal legs ---
    # Legs extrude downward (negative Z) from the bottom face of the desk
    # Since desk is "inverted", legs protrude outward (downward)

    def make_hex_points(cx, cy, r, flat_top=False):
        """Generate hexagon vertices."""
        pts = []
        for i in range(6):
            if flat_top:
                angle = math.radians(30 + 60 * i)
            else:
                angle = math.radians(60 * i)
            pts.append((cx + r * math.cos(angle), cy + r * math.sin(angle)))
        return pts

    # Left leg
    left_hex_pts = make_hex_points(-leg_offset_x, leg_offset_y, hex_radius, flat_top=True)
    # Right leg
    right_hex_pts = make_hex_points(leg_offset_x, leg_offset_y, hex_radius, flat_top=True)

    # Create left hexagonal leg extruded downward from Z=0 (bottom of desk surface)
    left_leg = (
        cq.Workplane("XY")
        .polyline(left_hex_pts)
        .close()
        .extrude(-leg_height)  # extrude downward
    )

    right_leg = (
        cq.Workplane("XY")
        .polyline(right_hex_pts)
        .close()
        .extrude(-leg_height)  # extrude downward
    )

    # Combine all parts
    result = desk_surface.union(left_leg).union(right_leg)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00998698/gpt_generated.stl")