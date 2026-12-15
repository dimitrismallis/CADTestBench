
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    outer_d = 100.0
    inner_d = 80.0
    height = 60.0

    bottom_thickness = 5.0  # thickness of the bottom "cap" disk

    tiny_outer_d = 10.0     # tiny hollow circle (ring) in the center of the bottom
    tiny_inner_d = 6.0
    tiny_height = 3.0

    # --- Large hollow cylinder (tube) ---
    tube = (
        cq.Workplane("XY")
        .circle(outer_d / 2)
        .circle(inner_d / 2)
        .extrude(height)
    )

    # --- Bottom disk to close the cylinder (fills the inner opening at the bottom) ---
    bottom_cap = (
        cq.Workplane("XY")
        .circle(inner_d / 2)          # disk matches the tube's inner diameter
        .extrude(bottom_thickness)    # extrude upward from Z=0
    )

    # --- Tiny hollow circle (small ring) centered on the bottom cap ---
    tiny_ring = (
        cq.Workplane("XY")
        .circle(tiny_outer_d / 2)
        .circle(tiny_inner_d / 2)
        .extrude(tiny_height)
    )

    final_result = tube.union(bottom_cap).union(tiny_ring)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00522355/gpt_generated.stl")