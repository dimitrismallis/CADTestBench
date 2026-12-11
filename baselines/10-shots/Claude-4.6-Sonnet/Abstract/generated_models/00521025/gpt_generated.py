
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Main rectangle dimensions
    rect_width = 80.0
    rect_height = 40.0
    extrude_depth = 3.0

    # Hole dimensions: 1/8th the size of the original rectangle
    hole_width = rect_width / 8.0   # 10.0 mm
    hole_height = rect_height / 8.0  # 5.0 mm

    # Position the hole near the bottom, centered horizontally
    # "Near the bottom" means offset from center downward
    # Center of main rect is at (0,0), bottom edge is at y = -rect_height/2
    # Place hole center close to the bottom
    hole_x = 0.0
    hole_y = -rect_height / 2.0 + rect_height * 0.15 + hole_height / 2.0  # near bottom

    result = (
        cq.Workplane("XY")
        .rect(rect_width, rect_height)
        .extrude(extrude_depth)
        .faces(">Z").workplane()
        .center(hole_x, hole_y)
        .rect(hole_width, hole_height)
        .cutThruAll()
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00521025/gpt_generated.stl")