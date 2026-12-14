
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    outer_size = 100.0   # outer dimension of the frame (mm)
    frame_width = 15.0   # width of the frame border
    frame_height = 10.0  # thickness/height of the frame

    inner_size = outer_size - 2 * frame_width  # inner opening dimension

    # --- Build the frame ---
    # Create the outer box, then cut out the inner opening
    frame = (
        cq.Workplane("XY")
        .rect(outer_size, outer_size)
        .extrude(frame_height)
        .faces(">Z")
        .workplane()
        .rect(inner_size, inner_size)
        .cutThruAll()
    )

    # --- Optional: fillet the outer and inner edges for a cleaner look ---
    frame = (
        frame
        .edges("|Z")
        .fillet(3.0)
    )

    return frame

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00038614/gpt_generated.stl")