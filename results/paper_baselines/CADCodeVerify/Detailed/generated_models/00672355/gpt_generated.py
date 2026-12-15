import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters
    cyl_diameter = 0.95
    cyl_height = 0.475

    rect_width = 0.76      # Noticeably less than cylinder diameter
    rect_length = 0.7      # Slightly less than width
    rect_height = 0.0275   # Thin rectangle (about 1/10th the width)

    # Create base cylinder
    result = (
        cq.Workplane("XY")
        .circle(cyl_diameter / 2)
        .extrude(cyl_height)
    )

    # Add thin rectangle on top, centered
    result = (
        result
        .faces(">Z")
        .workplane()
        .rect(rect_width, rect_length, centered=True)
        .extrude(rect_height)
    )

    return result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00672355/gpt_generated.stl')