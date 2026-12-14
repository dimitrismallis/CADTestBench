
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    block_length = 0.448905   # X dimension
    block_width  = 0.75       # Y dimension (the "height" of the face)
    block_depth  = 0.136861   # Z extrusion depth (~1/4 of block_width)

    hole_length  = 0.328467   # X dimension of each hole
    hole_width   = 0.229927   # Y dimension of each hole
    gap_between  = 0.104015   # gap between the two holes (along Y)
    fillet_r     = 0.015      # corner fillet radius for holes

    # The two holes are symmetrical about the vertical (Y) centerline of the rectangle.
    # "Vertical centerline" here means the line at X=0 (center of block_length).
    # The gap_between is the space between the two holes along Y.
    # Each hole is centered at Y = ±(gap_between/2 + hole_width/2)

    hole_y_offset = gap_between / 2 + hole_width / 2

    # Build the sketch using the Sketch API
    s = (
        cq.Sketch()
        # Outer rectangle
        .rect(block_length, block_width)
        # First hole (positive Y side)
        .push([(0, hole_y_offset)])
        .rect(hole_length, hole_width, mode="s")
        .reset()
        # Second hole (negative Y side)
        .push([(0, -hole_y_offset)])
        .rect(hole_length, hole_width, mode="s")
        .reset()
    )

    # Extrude the sketch
    result = (
        cq.Workplane("XY")
        .placeSketch(s)
        .extrude(block_depth)
    )

    # Apply fillets to the hole edges (vertical edges of the holes)
    # We'll fillet the inner edges using edge selection
    try:
        result = result.edges("|Z").fillet(fillet_r)
    except Exception:
        pass  # skip fillet if it fails

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00997878/gpt_generated.stl")