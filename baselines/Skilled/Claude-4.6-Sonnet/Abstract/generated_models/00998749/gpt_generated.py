
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    base_width  = 120.0   # width of the box (X direction)
    base_height = 60.0    # height of the box (Y direction) — width is twice height
    base_depth  = 4.0     # thickness of the base
    wall_thickness = 5.0  # thickness of the walls
    wall_height    = 40.0 # height of the walls
    inner_fillet   = 3.0  # fillet radius for inside corners of the wall profile

    # --- Step 1: Create the base ---
    # Sketch a rectangle (width = 2 × height) and extrude to base_depth
    base = (
        cq.Workplane("XY")
        .rect(base_width, base_height)
        .extrude(base_depth)
    )

    # --- Step 2: Sketch the wall profile on top of the base ---
    # Two concentric rectangles define the wall cross-section.
    # Outer rectangle matches the base footprint.
    # Inner rectangle is inset by wall_thickness on all sides.
    inner_width  = base_width  - 2 * wall_thickness
    inner_height = base_height - 2 * wall_thickness

    # Use the Sketch API so we can apply a fillet to the inner rectangle corners
    wall_sketch = (
        cq.Sketch()
        # Outer rectangle (additive)
        .rect(base_width, base_height)
        # Inner rectangle (subtractive — creates the hollow)
        .rect(inner_width, inner_height, mode="s")
        # Select only the inner vertices and apply a fillet
        # The inner corners sit at ±(inner_width/2), ±(inner_height/2)
        .reset()
        .vertices(
            cq.selectors.BoxSelector(
                (-inner_width / 2 - 0.1, -inner_height / 2 - 0.1, -0.1),
                ( inner_width / 2 + 0.1,  inner_height / 2 + 0.1,  0.1),
            )
        )
        .fillet(inner_fillet)
    )

    # --- Step 3: Place the wall sketch on the top face of the base and extrude ---
    result = (
        base
        .faces(">Z")
        .workplane()
        .placeSketch(wall_sketch)
        .extrude(wall_height)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00998749/gpt_generated.stl")