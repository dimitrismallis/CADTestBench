
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    rect_width  = 80.0   # main rectangle width (X)
    rect_height = 40.0   # main rectangle height (Y)
    extrude_depth = 5.0  # slight extrusion depth (Z)

    # Hole dimensions: 1/8th the area of the original rectangle
    # Keep the same aspect ratio: hole_w = rect_width/2√2, hole_h = rect_height/2√2
    # Simpler: hole is 1/8th by splitting each dimension by ~2.83
    # Instead, let's make hole_width = rect_width/4, hole_height = rect_height/2
    # so area = (rect_width/4) * (rect_height/2) = rect_width*rect_height/8  ✓
    hole_width  = rect_width  / 4.0   # 20.0 mm
    hole_height = rect_height / 2.0   # 20.0 mm  → area = 20*20 = 400 = 80*40/8 ✓

    # Position the hole near the bottom of the rectangle
    # The main rect is centered at (0,0), so it spans Y from -rect_height/2 to +rect_height/2
    # "Close to the bottom" → center the hole at a Y offset near the bottom edge
    margin = 4.0   # gap from the bottom edge to the hole edge
    hole_center_y = -rect_height / 2.0 + margin + hole_height / 2.0

    # --- Build the model ---
    result = (
        cq.Workplane("XY")
        # Create and extrude the main rectangle
        .rect(rect_width, rect_height)
        .extrude(extrude_depth)
        # Select the top face to place the cut
        .faces(">Z")
        .workplane()
        # Move to the hole center position (horizontally centered, near bottom)
        .center(0, hole_center_y)
        # Draw the rectangular hole and cut through all
        .rect(hole_width, hole_height)
        .cutThruAll()
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00521025/gpt_generated.stl")