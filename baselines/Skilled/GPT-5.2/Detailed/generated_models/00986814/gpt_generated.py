
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt) ---
    length = 0.25
    width = 0.75
    base_h = 0.02

    cyl_d = 0.07
    cyl_r = cyl_d / 2.0
    cyl_h = 0.04

    # Place the two cylinders on one end of the rectangle (near +X edge),
    # next to each other along the width (Y direction).
    end_margin_x = 0.03  # distance from the +X edge to cylinder centers
    y_spacing = cyl_d * 1.15  # center-to-center spacing so they are adjacent but not overlapping

    x_c = (length / 2.0) - end_margin_x
    y1 = -y_spacing / 2.0
    y2 = +y_spacing / 2.0

    # --- Base plate ---
    base = cq.Workplane("XY").rect(length, width).extrude(base_h)

    # --- Two cylinders on top of one end ---
    bosses = (
        base.faces(">Z")
        .workplane(centerOption="CenterOfMass")
        .pushPoints([(x_c, y1), (x_c, y2)])
        .circle(cyl_r)
        .extrude(cyl_h)
    )

    final_result = bosses
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00986814/gpt_generated.stl")