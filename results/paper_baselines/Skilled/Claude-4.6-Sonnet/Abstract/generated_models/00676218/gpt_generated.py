
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    outer_size = 40.0      # Side length of the larger (bottom) square
    inner_size = 32.0      # Side length of the smaller (top) square
    extrude_height = 4.0   # Height of each extrusion layer

    # Step 1: Create the bottom (larger) square and extrude it
    bottom_square = (
        cq.Workplane("XY")
        .rect(outer_size, outer_size)
        .extrude(extrude_height)
    )

    # Step 2: On top of the bottom square, create the smaller square and extrude it
    final_result = (
        bottom_square
        .faces(">Z")
        .workplane()
        .rect(inner_size, inner_size)
        .extrude(extrude_height)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00676218/gpt_generated.stl")