
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as provided)
    length = 0.25
    width = 0.75
    plate_h = 0.02

    cyl_d = 0.07
    cyl_r = cyl_d / 2.0
    cyl_h = 0.04

    # Cylinder placement: on one end of the rectangle (along +X end),
    # next to each other along Y, slightly inset from the edge.
    end_inset = cyl_r * 1.2
    x_cyl = (length / 2.0) - end_inset
    y_spacing = cyl_d * 1.05
    y1, y2 = -y_spacing / 2.0, y_spacing / 2.0

    # Base plate
    plate = (
        cq.Workplane("XY")
        .rect(length, width)
        .extrude(plate_h)
    )

    # Two cylinders on the top face at one end
    cylinders = (
        plate.faces(">Z").workplane()
        .pushPoints([(x_cyl, y1), (x_cyl, y2)])
        .circle(cyl_r)
        .extrude(cyl_h)
    )

    final_result = cylinders
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00986814/gpt_generated.stl")