
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (units as given)
    cyl_d = 0.95
    cyl_r = cyl_d / 2.0
    cyl_h = 0.475

    rect_w = 0.76   # ~4/5 of circle diameter
    rect_l = 0.70
    rect_extrude_h = 0.2375  # ~half the cylinder height

    # Base cylinder
    base = (
        cq.Workplane("XY")
        .circle(cyl_r)
        .extrude(cyl_h)
    )

    # Rectangular boss centered on the top face
    boss = (
        base
        .faces(">Z").workplane(centerOption="CenterOfBoundBox")
        .rect(rect_w, rect_l, centered=True)
        .extrude(rect_extrude_h)
    )

    final_result = boss
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00672355/gpt_generated.stl")