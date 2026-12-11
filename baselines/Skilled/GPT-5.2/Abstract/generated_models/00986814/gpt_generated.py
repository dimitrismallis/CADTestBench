
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    rect_len = 80.0
    rect_wid = 25.0
    thickness = 6.0

    cyl_d = 10.0
    cyl_spacing = 14.0          # center-to-center spacing between the two cylinders
    end_margin = 12.0           # distance from rectangle end to cylinder centers (in X)
    cyl_y_offset = 0.0          # keep centered in Y; change if you want them near an edge

    # --- Base rectangle (sketch then extrude) ---
    base = cq.Workplane("XY").rect(rect_len, rect_wid).extrude(thickness)

    # --- Two circles on one end of the rectangle, extruded same amount upward ---
    # Place circles on the top face near the +X end
    x_center = rect_len / 2.0 - end_margin
    bosses = (
        base
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .pushPoints([
            (x_center, cyl_y_offset - cyl_spacing / 2.0),
            (x_center, cyl_y_offset + cyl_spacing / 2.0),
        ])
        .circle(cyl_d / 2.0)
        .extrude(thickness)  # same amount upwards as the base thickness
    )

    final_result = bosses
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00986814/gpt_generated.stl")