
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Isosceles triangle dimensions
    base = 0.150756
    height = 1.5
    extrude_height = 0.188445

    # Define the three vertices of the isosceles triangle
    # Base centered at origin along X axis, apex pointing up in Y
    half_base = base / 2.0

    # Vertices:
    # Bottom-left: (-half_base, 0)
    # Bottom-right: (half_base, 0)
    # Apex: (0, height)
    pts = [
        (-half_base, 0),
        (half_base, 0),
        (0, height),
    ]

    result = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(extrude_height)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00670466/gpt_generated.stl")