
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Isosceles triangle dimensions
    base = 0.95149
    height = 0.15482
    thickness = 0.11183

    # Define vertices on the XY plane:
    # Base centered on X-axis, apex centered above the base.
    p1 = (-base / 2.0, 0.0)
    p2 = ( base / 2.0, 0.0)
    p3 = (0.0, height)

    final_result = (
        cq.Workplane("XY")
        .polyline([p1, p2, p3])
        .close()
        .extrude(thickness)
    )
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00520453/gpt_generated.stl")