
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Main square dimensions
    square_size = 60.0
    square_thickness = 5.0

    # Tiny rectangle cutout dimensions
    rect_width = 10.0
    rect_height = 5.0
    cutout_depth = square_thickness  # through-hole

    # Create the main square (box)
    square = (
        cq.Workplane("XY")
        .box(square_size, square_size, square_thickness)
    )

    # Cut a tiny empty rectangle in the center
    result = (
        square
        .faces(">Z").workplane()
        .rect(rect_width, rect_height)
        .cutThruAll()
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00037161/gpt_generated.stl")