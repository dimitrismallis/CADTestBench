
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    # First cylinder (middle)
    cyl1_diameter = 40.0
    cyl1_height   = 60.0

    # Second cylinder (narrower, connects to bottom of first)
    cyl2_diameter = 20.0
    cyl2_height   = cyl1_height  # same height as first

    # Third cylinder (wider but shorter, connects to bottom of second)
    cyl3_diameter = 55.0
    cyl3_height   = 25.0

    # Central cut-out (runs through all three cylinders)
    cutout_diameter = 8.0

    # --- Z positions ---
    # Stack from bottom to top:
    #   Third cylinder: z = 0  to  cyl3_height
    #   Second cylinder: z = cyl3_height  to  cyl3_height + cyl2_height
    #   First cylinder:  z = cyl3_height + cyl2_height  to  cyl3_height + cyl2_height + cyl1_height

    total_height = cyl3_height + cyl2_height + cyl1_height

    # Third cylinder (bottom, widest, shortest)
    cyl3 = (
        cq.Workplane("XY")
        .cylinder(cyl3_height, cyl3_diameter / 2.0, centered=(True, True, False))
    )

    # Second cylinder (middle, narrowest)
    cyl2 = (
        cq.Workplane("XY")
        .workplane(offset=cyl3_height)
        .cylinder(cyl2_height, cyl2_diameter / 2.0, centered=(True, True, False))
    )

    # First cylinder (top, medium diameter)
    cyl1 = (
        cq.Workplane("XY")
        .workplane(offset=cyl3_height + cyl2_height)
        .cylinder(cyl1_height, cyl1_diameter / 2.0, centered=(True, True, False))
    )

    # --- Union all three cylinders ---
    combined = cyl3.union(cyl2).union(cyl1)

    # --- Central cut-out through all three cylinders ---
    cutout = (
        cq.Workplane("XY")
        .cylinder(total_height, cutout_diameter / 2.0, centered=(True, True, False))
    )

    final_result = combined.cut(cutout)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00003763/gpt_generated.stl")