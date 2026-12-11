
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Units: meters
    base_w = 0.767871
    top_w  = 1.04978
    height = 0.576632
    length = 0.012814  # extrusion length (thickness)

    # Build a centered isosceles trapezoid in the XY plane, then extrude along +Z
    # Trapezoid vertices (counter-clockwise), centered about the origin in X and Y
    # Y runs from -height/2 (bottom/base) to +height/2 (top)
    yb = -height / 2.0
    yt =  height / 2.0

    pts = [
        (-base_w / 2.0, yb),
        ( base_w / 2.0, yb),
        ( top_w  / 2.0, yt),
        (-top_w  / 2.0, yt),
    ]

    solid = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(length, centered=True)
    )

    # "Rotated for proper orientation" (common for putting length along X instead of Z):
    # Rotate so the extrusion (length) axis becomes +X.
    solid = solid.rotate((0, 0, 0), (0, 1, 0), 90)

    # Additional translation adjustments (placeholders):
    # If you have specific offsets, set them here.
    tx, ty, tz = 0.0, 0.0, 0.0
    solid = solid.translate((tx, ty, tz))

    final_result = solid
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00520570/gpt_generated.stl")