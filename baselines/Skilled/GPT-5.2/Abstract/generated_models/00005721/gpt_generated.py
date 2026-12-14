
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Your CAD generation code goes here ---
    # Define a scalene, obtuse triangle in the XY plane.
    # Points chosen so that all sides differ and one angle is > 90°.
    # A(0,0), B(80,0), C(20,35) -> angle at C is obtuse.
    A = (0.0, 0.0)
    B = (80.0, 0.0)
    C = (20.0, 35.0)

    thickness = 5.0  # extrude height in +Z

    final_result = (
        cq.Workplane("XY")
        .polyline([A, B, C])
        .close()
        .extrude(thickness)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00005721/gpt_generated.stl")