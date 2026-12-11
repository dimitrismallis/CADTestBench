
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    handle_length = 120.0   # length of the handle rectangle
    handle_width  = 12.0    # width of the handle

    # Circle ends (larger than handle width)
    small_end_radius = 10.0   # smaller circular end radius
    large_end_radius = 14.0   # larger circular end radius

    # Hole diameters (inside the circular ends)
    small_hole_radius = 5.5
    large_hole_radius = 8.0

    thickness = 8.0  # extrusion thickness

    # The handle rectangle spans from x = -handle_length/2 to +handle_length/2
    # Small end circle centered at x = -handle_length/2
    # Large end circle centered at x = +handle_length/2

    small_cx = -handle_length / 2.0
    large_cx =  handle_length / 2.0

    # --- Build the 2D profile using the Sketch API ---
    s = (
        cq.Sketch()
        # Handle rectangle
        .rect(handle_length, handle_width)
        # Small end circle (fused)
        .push([(small_cx, 0)])
        .circle(small_end_radius, mode="a")
        .reset()
        # Large end circle (fused)
        .push([(large_cx, 0)])
        .circle(large_end_radius, mode="a")
        .reset()
        # Small hole (subtracted)
        .push([(small_cx, 0)])
        .circle(small_hole_radius, mode="s")
        .reset()
        # Large hole (subtracted)
        .push([(large_cx, 0)])
        .circle(large_hole_radius, mode="s")
        .reset()
    )

    # --- Extrude the sketch ---
    result = (
        cq.Workplane("XY")
        .placeSketch(s)
        .extrude(thickness)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00997229/gpt_generated.stl")