
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Define the polyline points for the 'h' shape
    points = [
        (-0.05430806, 0.05735744),
        (-0.05430806, -0.05851911),
        (-0.04704762, -0.05851911),
        (-0.0383351,  -0.00217813),
        ( 0.00232334, -0.00217813),
        ( 0.0116167,  -0.06200412),
        ( 0.01742505, -0.06200412),
        ( 0.01452087,  0.01030982),
        (-0.02875133,  0.01030982),
        (-0.0450147,   0.05735744),
        (-0.05430806,  0.05735744),
    ]

    # Create the sketch on the XY plane
    result = (
        cq.Workplane("XY")
        .polyline(points)
        .close()
        .extrude(0.1016)
    )

    # Scale by the given factor
    scale_factor = 7.38186180173805
    result = result.val().scale(scale_factor)
    result = cq.Workplane("XY").add(result)

    # Rotate -90 degrees around X-axis, then -90 degrees around Z-axis
    result = result.rotate((0, 0, 0), (1, 0, 0), -90)
    result = result.rotate((0, 0, 0), (0, 0, 1), -90)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00037135/gpt_generated.stl")