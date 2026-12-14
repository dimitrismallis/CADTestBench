
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Pipe dimensions
    outer_width  = 40   # mm
    outer_height = 30   # mm
    wall_thickness = 4  # mm
    pipe_length  = 60   # mm

    inner_width  = outer_width  - 2 * wall_thickness
    inner_height = outer_height - 2 * wall_thickness

    result = (
        cq.Workplane("XY")
        .rect(outer_width, outer_height)   # outer profile
        .rect(inner_width, inner_height)   # inner cutout (hole)
        .extrude(pipe_length)
    )
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00670256/gpt_generated.stl")