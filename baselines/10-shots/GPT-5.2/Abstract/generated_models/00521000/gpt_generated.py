
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    outer_d = 40.0
    ring_width = 3.0          # small radial width
    height = 4.0              # ring thickness in Z

    inner_d = outer_d - 2.0 * ring_width

    # Small holes: diameter smaller than ring width
    small_hole_d = 2.0        # < ring_width (3.0)

    # Place the 3 holes on the mid-radius of the ring, 120° apart (triangular formation)
    mid_r = (outer_d / 2.0 + inner_d / 2.0) / 2.0
    angles_deg = [0.0, 120.0, 240.0]
    hole_pts = [(mid_r * math.cos(math.radians(a)), mid_r * math.sin(math.radians(a))) for a in angles_deg]

    ring = (
        cq.Workplane("XY")
        .circle(outer_d / 2.0)
        .circle(inner_d / 2.0)
        .extrude(height)
    )

    result = (
        ring
        .faces(">Z").workplane()
        .pushPoints(hole_pts)
        .hole(small_hole_d)
    )

    final_result = result
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00521000/gpt_generated.stl")