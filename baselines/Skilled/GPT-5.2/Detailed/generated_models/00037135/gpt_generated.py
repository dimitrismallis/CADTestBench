
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Points given (assumed meters in prompt). Convert to mm for CadQuery.
    pts_m = [
        (-0.05430806, 0.05735744),
        (-0.05430806, -0.05851911),
        (-0.04704762, -0.05851911),
        (-0.0383351, -0.00217813),
        (0.00232334, -0.00217813),
        (0.0116167, -0.06200412),
        (0.01742505, -0.06200412),
        (0.01452087, 0.01030982),
        (-0.02875133, 0.01030982),
        (-0.0450147, 0.05735744),
        (-0.05430806, 0.05735744),
    ]
    m_to_mm = 1000.0
    pts = [(x * m_to_mm, y * m_to_mm) for x, y in pts_m]

    extrude_m = 0.1016
    extrude_mm = extrude_m * m_to_mm

    scale_factor = 7.38186180173805

    # Sketch polyline on XY, close, extrude along +Z
    bench = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(extrude_mm)
    )

    # Scale about origin, then rotate: -90° about X, then -90° about Z
    bench = (
        bench
        .val()
        .Scale(scale_factor)
        .rotate((0, 0, 0), (1, 0, 0), -90)
        .rotate((0, 0, 0), (0, 0, 1), -90)
    )

    final_result = cq.Workplane("XY").newObject([bench])
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00037135/gpt_generated.stl")