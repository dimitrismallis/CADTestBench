
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    base_w = 80.0          # triangle base width
    tri_h  = 70.0          # triangle height (before top cut)
    corner_r = 8.0         # rounding radius for the two bottom corners

    top_cut_y = 55.0       # y position of the straight cut that removes the top corner
    thickness = 8.0        # extrusion thickness

    hole_d = 3.0           # small hole diameter
    hole_offset = 8.0      # offset distance from each corner along the angle bisector-ish direction

    # --- 2D profile: isosceles triangle with rounded bottom corners and a flat top edge ---
    # Coordinate system: sketch on XY, extrude +Z
    # Triangle vertices:
    A = (-base_w / 2.0, 0.0)     # bottom-left
    B = ( base_w / 2.0, 0.0)     # bottom-right
    C = (0.0, tri_h)             # top

    # Build triangle wire, fillet bottom corners, then cut off the top with a horizontal line
    base = (
        cq.Workplane("XY")
        .moveTo(*A).lineTo(*B).lineTo(*C).close()
        .vertices(cq.selectors.NearestToPointSelector(A)).fillet(corner_r)
        .vertices(cq.selectors.NearestToPointSelector(B)).fillet(corner_r)
    )

    # Cut off the top corner: subtract a big rectangle above top_cut_y
    # (leaves a straight edge at y = top_cut_y)
    cut_top = (
        cq.Workplane("XY")
        .center(0, top_cut_y + 1000)  # far above
        .rect(5000, 2000)             # huge rectangle
    )

    profile = base.cut(cut_top)

    # --- Holes near each corner (bottom-left, bottom-right, and near the truncated top) ---
    # For the top "corner", use the midpoint of the new top edge and offset slightly downward.
    # Determine approximate top edge endpoints after cut: intersection of triangle sides with y=top_cut_y
    # Left side from A->C: x = -base_w/2 + (base_w/2)*(y/tri_h)
    # Right side from B->C: x =  base_w/2 - (base_w/2)*(y/tri_h)
    x_left_top  = -base_w / 2.0 + (base_w / 2.0) * (top_cut_y / tri_h)
    x_right_top =  base_w / 2.0 - (base_w / 2.0) * (top_cut_y / tri_h)
    top_mid = ((x_left_top + x_right_top) / 2.0, top_cut_y)

    # Hole centers (simple, robust offsets inward)
    hole_pts = [
        (A[0] + hole_offset, A[1] + hole_offset),                 # near bottom-left
        (B[0] - hole_offset, B[1] + hole_offset),                 # near bottom-right
        (top_mid[0], top_mid[1] - hole_offset * 0.8),             # near the (truncated) top
    ]

    sketch_with_holes = (
        profile
        .pushPoints(hole_pts)
        .circle(hole_d / 2.0)
        .cutThruAll()  # will cut after extrusion if we extrude first; so instead we will extrude then cut
    )

    # The above cutThruAll needs a solid; so do it in two steps:
    solid = profile.extrude(thickness)

    solid = (
        solid.faces(">Z")
        .workplane(centerOption="CenterOfMass")
        .pushPoints(hole_pts)
        .hole(hole_d)  # through hole
    )

    final_result = solid
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00998356/gpt_generated.stl")