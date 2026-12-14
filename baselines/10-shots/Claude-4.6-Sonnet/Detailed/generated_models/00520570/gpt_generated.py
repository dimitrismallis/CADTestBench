
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    base_width = 0.767871   # meters (bottom width)
    top_width = 1.04978     # meters (top width)
    height = 0.576632       # meters (trapezoid height)
    length = 0.012814       # meters (extrusion depth/thickness)

    # Define the isosceles trapezoid profile in the XY plane
    # Centered at origin: base centered at bottom, top centered at top
    half_base = base_width / 2.0
    half_top = top_width / 2.0

    # Trapezoid vertices (bottom-left, bottom-right, top-right, top-left)
    # Centered horizontally, bottom at y=0, top at y=height
    pts = [
        (-half_base, 0),
        ( half_base, 0),
        ( half_top,  height),
        (-half_top,  height),
    ]

    # Build the trapezoid by extruding the profile along Z (length)
    trapezoid = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(length)
    )

    # Center the shape:
    # - Vertically: shift by -height/2 so it's centered in Y
    # - In Z: shift by -length/2 so it's centered in Z
    trapezoid = trapezoid.translate((0, -height / 2.0, -length / 2.0))

    # Rotate so the trapezoid stands upright:
    # The profile is in XY plane, extrusion along Z.
    # Rotate 90 degrees around X axis so height goes along Z (up),
    # and the length/thickness goes along Y.
    trapezoid = trapezoid.rotate((0, 0, 0), (1, 0, 0), 90)

    return trapezoid

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00520570/gpt_generated.stl")