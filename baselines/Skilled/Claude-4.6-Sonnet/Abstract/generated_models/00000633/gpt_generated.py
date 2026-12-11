
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    rect_length = 100.0   # mm
    rect_width  = 60.0    # mm
    rect_height = 10.0    # mm
    hole_diameter = 30.0  # mm

    # Create a rectangular box, then cut a circular hole through the center
    final_result = (
        cq.Workplane("XY")
        .box(rect_length, rect_width, rect_height)          # centered box
        .faces(">Z").workplane()                            # work on top face
        .hole(hole_diameter)                                # circular hole through center
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00000633/gpt_generated.stl")