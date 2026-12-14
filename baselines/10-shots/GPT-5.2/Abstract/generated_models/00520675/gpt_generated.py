
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    outer_d = 120.0
    inner_d = 80.0
    height = 40.0
    cap_thickness = 2.0  # thickness of the bottom "closing" disk

    outer_r = outer_d / 2.0
    inner_r = inner_d / 2.0

    # 1) Create an annulus sketch and extrude it into a hollow cylinder
    tube = (
        cq.Workplane("XY")
        .circle(outer_r)
        .circle(inner_r)
        .extrude(height)
    )

    # 2) Create a circle at the bottom to close it (a solid disk up to inner radius)
    #    This makes the part closed at the bottom while keeping the outer wall.
    bottom_cap = (
        cq.Workplane("XY")
        .faces("<Z").workplane()
        .circle(inner_r)
        .extrude(cap_thickness)
    )

    final_result = tube.union(bottom_cap)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00520675/gpt_generated.stl")