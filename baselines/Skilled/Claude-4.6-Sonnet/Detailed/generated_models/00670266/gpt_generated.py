
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    length = 1.08869       # X dimension
    width = 0.870954       # Y dimension
    height = 0.108869      # Z extrusion height
    fillet_r = 0.217746    # fillet radius for top edges
    hole_dia = 0.195965    # diameter of circular cutout
    hole_offset_x = 0.228625  # offset from left edge

    # The tag rectangle is centered at origin by default with box,
    # but we'll build it via sketch for precise fillet control.
    # We'll place the rectangle centered at origin in XY plane.

    half_l = length / 2.0
    half_w = width / 2.0

    # Build the 2D profile using the Sketch API
    # We want to fillet only the TOP edges (the two corners at +Y side)
    # Strategy: draw the rectangle as a closed wire, then selectively fillet top vertices

    # Using Workplane fluent API:
    # Draw rectangle, then fillet only the top two corners
    # The rectangle is centered at origin: corners at (±half_l, ±half_w)
    # "Top" = +Y side corners: (-half_l, +half_w) and (+half_l, +half_w)

    # We'll use the Sketch API to selectively fillet top vertices
    sketch = (
        cq.Sketch()
        .rect(length, width)
        # Select only the top two vertices (at max Y) and fillet them
        .vertices(">Y")
        .fillet(fillet_r)
        .reset()
    )

    # Extrude the sketch
    tag = (
        cq.Workplane("XY")
        .placeSketch(sketch)
        .extrude(height)
    )

    # Add the circular cutout
    # "Centered just below the top edges" means near the top (+Y side)
    # "offset of 0.228625 from the left edge" means from the left edge (-X side)
    # Left edge is at x = -half_l, so hole center x = -half_l + hole_offset_x
    hole_x = -half_l + hole_offset_x
    # Place hole near the top: just below the top edge (+Y side)
    # "just below top edges" - position near top, leaving room for the hole
    hole_y = half_w - hole_offset_x  # symmetric offset from top edge

    tag = (
        tag
        .faces(">Z")
        .workplane()
        .center(hole_x, hole_y)
        .hole(hole_dia)
    )

    final_result = tag
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00670266/gpt_generated.stl")