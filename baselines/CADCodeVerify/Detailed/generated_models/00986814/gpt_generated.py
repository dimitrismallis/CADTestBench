import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters
    length = 0.25
    width = 0.75
    height = 0.02
    cyl_d = 0.07
    cyl_r = cyl_d / 2
    cyl_h = 0.04

    # Base rectangle
    base = cq.Workplane("XY").rect(length, width).extrude(height)

    # Positioning for cylinders: on one end (let's use -Y edge), spaced along X
    cyl_y = -(width / 2) + cyl_r  # offset inward by radius from -Y edge
    cyl_x1 = - (cyl_d / 2)
    cyl_x2 = + (cyl_d / 2)
    cyl_centers = [(cyl_x1, cyl_y), (cyl_x2, cyl_y)]

    # Add cylinders on top face at one end, extending above the rectangle
    result = (
        base
        .faces(">Z").workplane()
        .pushPoints(cyl_centers)
        .circle(cyl_r)
        .extrude(cyl_h)
    )

    return result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00986814/gpt_generated.stl')