
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (mm)
    big_radius = 50.0
    big_height = 20.0

    small_radius = 40.0
    small_height = 10.0

    # Base (big) cylinder
    base = (
        cq.Workplane("XY")
        .circle(big_radius)
        .extrude(big_height)
    )

    # Top (smaller) cylinder, stacked on the base
    top = (
        cq.Workplane("XY")
        .workplane(offset=big_height)
        .circle(small_radius)
        .extrude(small_height)
    )

    final_result = base.union(top)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00004935/gpt_generated.stl")