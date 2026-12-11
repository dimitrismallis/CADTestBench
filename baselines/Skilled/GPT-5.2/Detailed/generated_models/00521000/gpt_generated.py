
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    height = 0.010714
    od = 1.5
    wall_total = 0.342858  # 0.171429*2
    id_ = od - wall_total

    hole_d = 0.105429

    # Hole center radius: (od/2 - (od - id)/4)
    hole_r = (od / 2.0) - ((od - id_) / 4.0)

    # --- Base ring (washer) ---
    ring = (
        cq.Workplane("XY")
        .circle(od / 2.0)
        .circle(id_ / 2.0)
        .extrude(height)
    )

    # --- Three holes in triangular (120°) pattern ---
    hole_pts = [
        (hole_r * math.cos(math.radians(a)), hole_r * math.sin(math.radians(a)))
        for a in (0, 120, 240)
    ]

    ring_with_holes = (
        ring
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .pushPoints(hole_pts)
        .hole(hole_d)
    )

    # --- Rotate final object about Z by -90 degrees ---
    final_result = ring_with_holes.rotate((0, 0, 0), (0, 0, 1), -90)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00521000/gpt_generated.stl")