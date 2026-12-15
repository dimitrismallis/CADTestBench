
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    side = 60.0                      # triangle side length
    thickness = 12.0                 # extrusion height
    semi_d = (2.0 / 3.0) * side      # semicircle diameter
    r = semi_d / 2.0

    # Equilateral triangle geometry (pointing down)
    h = (math.sqrt(3) / 2.0) * side  # triangle height
    # Vertices: top-left, top-right, bottom (apex)
    v1 = (-side / 2.0,  h / 3.0)
    v2 = ( side / 2.0,  h / 3.0)
    v3 = (0.0,         -2.0 * h / 3.0)  # bottom corner (downward point)

    # Semicircle cutout centered on the bottom corner, opening upward into the triangle
    # Use a D-shape: flat edge along a horizontal chord through the apex, arc above it.
    chord_y = v3[1]
    left_pt  = (v3[0] - r, chord_y)
    right_pt = (v3[0] + r, chord_y)
    arc_mid  = (v3[0], chord_y + r)  # point on arc (above chord)

    profile = (
        cq.Workplane("XY")
        # Triangle (CCW)
        .polyline([v1, v2, v3]).close()
        # Semicircle cutout (subtract)
        .moveTo(*left_pt)
        .threePointArc(arc_mid, right_pt)
        .lineTo(*left_pt)
        .close()
        .extrude(thickness, combine=False)
    )

    # Cut the semicircle from the triangle by building as two solids then subtracting
    triangle_solid = cq.Workplane("XY").polyline([v1, v2, v3]).close().extrude(thickness)
    semicut_solid = (
        cq.Workplane("XY")
        .moveTo(*left_pt)
        .threePointArc(arc_mid, right_pt)
        .lineTo(*left_pt)
        .close()
        .extrude(thickness)
    )

    final_result = triangle_solid.cut(semicut_solid)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00998714/gpt_generated.stl")