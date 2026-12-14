
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (mm)
    outer_radius = 20.0
    height = 30.0
    small_hole_radius = 0.5  # very small hole

    # Outer cylinder: draw outer circle and positive extrude
    solid = (
        cq.Workplane("XY")
        .circle(outer_radius)
        .extrude(height)
    )

    # Small hole: draw small circle on top face and negatively extrude (cut) through
    final_result = (
        solid
        .faces(">Z").workplane()
        .circle(small_hole_radius)
        .cutBlind(-height)  # negative extrusion to cut downward
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00520776/gpt_generated.stl")