
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (units as given)
    height = 0.010714
    outer_d = 1.5
    inner_d = outer_d - 0.342858  # 0.171429*2
    hole_d = 0.105429

    outer_r = outer_d / 2.0
    inner_r = inner_d / 2.0
    ring_thickness_radial = outer_r - inner_r

    # Hole centers radius: (outer diameter/2 - (outer diameter - inner diameter)/4)
    hole_center_r = (outer_d / 2.0) - ((outer_d - inner_d) / 4.0)

    # Build ring
    ring = (
        cq.Workplane("XY")
        .circle(outer_r)
        .circle(inner_r)
        .extrude(height)
    )

    # Three holes in an equilateral-triangle layout (0, 120, 240 degrees)
    angles_deg = [0.0, 120.0, 240.0]
    pts = [
        (hole_center_r * math.cos(math.radians(a)),
         hole_center_r * math.sin(math.radians(a)))
        for a in angles_deg
    ]

    result = (
        ring
        .faces(">Z").workplane()
        .pushPoints(pts)
        .hole(hole_d)
        .rotate((0, 0, 0), (0, 0, 1), -90)  # rotate -90 deg about Z
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00521000/gpt_generated.stl")