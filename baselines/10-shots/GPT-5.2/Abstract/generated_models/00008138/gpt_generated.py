
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Your CAD generation code goes here ---
    # "Very long" tube with a "medium sized" inner radius (in mm)
    height = 300.0
    inner_radius = 20.0
    wall_thickness = 5.0
    outer_radius = inner_radius + wall_thickness

    final_result = (
        cq.Workplane("XY")
        .circle(outer_radius)
        .circle(inner_radius)
        .extrude(height)
    )
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00008138/gpt_generated.stl")