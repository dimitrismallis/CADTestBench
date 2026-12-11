
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    outer_radius = 30.0
    wall_thickness = 3.0
    height = 60.0

    bottom_thickness = 3.0

    tiny_outer_radius = 4.0
    tiny_wall_thickness = 1.0
    tiny_height = bottom_thickness  # make it match the bottom cap thickness

    inner_radius = outer_radius - wall_thickness
    tiny_inner_radius = tiny_outer_radius - tiny_wall_thickness

    # --- Large hollow cylinder (tube) ---
    tube = (
        cq.Workplane("XY")
        .circle(outer_radius)
        .circle(inner_radius)
        .extrude(height)
    )

    # --- Bottom circle to close the cylinder (a cap disk) ---
    bottom_cap = (
        cq.Workplane("XY")
        .circle(inner_radius)          # cap fits inside the tube
        .extrude(bottom_thickness)
    )

    # --- Tiny hollow circle (small tube) centered in the bottom cap ---
    tiny_tube = (
        cq.Workplane("XY")
        .circle(tiny_outer_radius)
        .circle(tiny_inner_radius)
        .extrude(tiny_height)
    )

    final_result = tube.union(bottom_cap).union(tiny_tube)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00522355/gpt_generated.stl")