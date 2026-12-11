
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Define vertices of an obtuse scalene triangle
    # All three sides different lengths, one angle > 90 degrees
    # Vertices chosen to ensure obtuse scalene properties:
    # A = (0, 0), B = (60, 0), C = (10, 20)
    # Side AB = 60, Side AC = sqrt(100+400) ≈ 22.4, Side BC = sqrt(2500+400) ≈ 53.9
    # Angle at C is obtuse (> 90 degrees)

    A = (0, 0)
    B = (60, 0)
    C = (10, 20)

    result = (
        cq.Workplane("XY")
        .moveTo(A[0], A[1])
        .lineTo(B[0], B[1])
        .lineTo(C[0], C[1])
        .close()
        .extrude(5)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00005721/gpt_generated.stl")