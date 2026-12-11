
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (units as provided)
    side = 0.929516
    cut_diam = side * (2.0 / 3.0)  # ~0.619677
    cut_r = cut_diam / 2.0
    height = 0.3

    # Equilateral triangle geometry (pointing down)
    h = (math.sqrt(3) / 2.0) * side  # triangle height
    A = (0.0, 0.0)        # bottom vertex (points down)
    B = (-side / 2.0, h)  # top-left
    C = ( side / 2.0, h)  # top-right

    # Build 2D profile: triangle minus a semicircle cut at the bottom vertex.
    # Semicircle: diameter is horizontal chord through A, arc bulges upward into the triangle.
    profile = (
        cq.Workplane("XY")
        .polyline([A, B, C, A])
        .close()
        .moveTo(-cut_r, 0.0)
        .threePointArc((0.0, cut_r), (cut_r, 0.0))  # arc from left to right, bulging upward
        .lineTo(-cut_r, 0.0)                        # close with the diameter chord
        .close()
        .cutThruAll()  # no-op in 2D; kept out; we'll cut by using .cut() on an extrude below
    )

    # Instead of relying on 2D cutThruAll, extrude triangle and subtract extruded semicircle
    triangle_solid = (
        cq.Workplane("XY")
        .polyline([A, B, C, A])
        .close()
        .extrude(height)
    )

    semicircle_solid = (
        cq.Workplane("XY")
        .moveTo(-cut_r, 0.0)
        .threePointArc((0.0, cut_r), (cut_r, 0.0))
        .lineTo(-cut_r, 0.0)
        .close()
        .extrude(height)
    )

    final_result = triangle_solid.cut(semicircle_solid)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00998714/gpt_generated.stl")