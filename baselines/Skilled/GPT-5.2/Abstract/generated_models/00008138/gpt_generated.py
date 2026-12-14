
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Your CAD generation code goes here ---
    # Parameters (mm)
    height = 300.0          # very long
    inner_radius = 20.0     # medium sized inner radius
    wall_thickness = 3.0
    outer_radius = inner_radius + wall_thickness

    # Create a hollow cylinder (tube) by subtracting an inner cylinder
    outer = cq.Workplane("XY").cylinder(height, outer_radius)
    inner = cq.Workplane("XY").cylinder(height + 2.0, inner_radius)  # slightly longer for clean cut

    final_result = outer.cut(inner)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00008138/gpt_generated.stl")