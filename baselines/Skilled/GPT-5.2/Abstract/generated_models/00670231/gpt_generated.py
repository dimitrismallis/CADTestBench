
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    rect_len_x = 80.0   # X length
    rect_len_y = 40.0   # Y width
    thickness  = 10.0   # extrusion height in +Z

    hole_d = 12.0
    # Slightly left of center (negative X). Keep Y centered.
    hole_offset_x = -5.0
    hole_offset_y = 0.0

    # --- Model ---
    final_result = (
        cq.Workplane("XY")
        .rect(rect_len_x, rect_len_y)
        .extrude(thickness)
        .faces(">Z").workplane()
        .center(hole_offset_x, hole_offset_y)
        .hole(hole_d)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00670231/gpt_generated.stl")