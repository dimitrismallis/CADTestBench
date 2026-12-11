
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (mm)
    big_d = 100.0          # large cylinder diameter
    big_h = 20.0           # large cylinder length/height (extrusion)
    small_d = big_d / 2.0  # half the diameter
    small_h = big_h * 5.0  # five times the length

    # Large cylinder (extruded from XY plane in +Z)
    big_cyl = (
        cq.Workplane("XY")
        .circle(big_d / 2.0)
        .extrude(big_h)
    )

    # Smaller, longer cylinder attached to the bottom face of the large cylinder
    small_cyl = (
        big_cyl
        .faces("<Z").workplane()
        .circle(small_d / 2.0)
        .extrude(-small_h)  # extrude downward from the bottom face
    )

    final_result = small_cyl
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00521217/gpt_generated.stl")