
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Page-like plate dimensions (mm)
    width = 100.0   # X direction
    height = 140.0  # Y direction
    thickness = 2.0 # Z direction (small extrusion)

    # Hole-punch details (mm)
    hole_d = 6.0
    hole_offset_x = 10.0   # distance from left edge to hole center
    hole_offset_y = 15.0   # distance from top/bottom edge to hole center

    # Base "page"
    plate = (
        cq.Workplane("XY")
        .rect(width, height)
        .extrude(thickness)
    )

    # Add two holes on the left side (near top and bottom)
    # Use the top face workplane; place hole centers relative to the plate center.
    x_hole = -width / 2 + hole_offset_x
    y_top =  height / 2 - hole_offset_y
    y_bot = -height / 2 + hole_offset_y

    result = (
        plate
        .faces(">Z").workplane()
        .pushPoints([(x_hole, y_top), (x_hole, y_bot)])
        .hole(hole_d)
    )

    final_result = result
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00670454/gpt_generated.stl")