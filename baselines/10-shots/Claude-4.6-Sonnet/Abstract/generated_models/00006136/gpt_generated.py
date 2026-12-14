
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Define the vertices of a right triangle
    # Right angle at the origin, with legs along X and Y axes
    leg_x = 60  # length of horizontal leg (mm)
    leg_y = 40  # length of vertical leg (mm)
    extrude_depth = 10  # extrusion depth (mm)

    # Build the right triangle using a closed polyline
    result = (
        cq.Workplane("XY")
        .moveTo(0, 0)
        .lineTo(leg_x, 0)
        .lineTo(0, leg_y)
        .close()
        .extrude(extrude_depth)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00006136/gpt_generated.stl")