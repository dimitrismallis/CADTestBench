
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    h = 0.26068
    outer_d = 1.5
    # "diameter reduced by 0.013033 units from both sides of the outer diameter"
    # -> inner diameter = outer_d - 2*0.013033
    wall_each_side = 0.013033
    inner_d = outer_d - 2.0 * wall_each_side

    outer_r = outer_d / 2.0
    inner_r = inner_d / 2.0

    # --- Build ring as a tube extruded in +Z from the XY plane ---
    ring = (
        cq.Workplane("XY")
        .circle(outer_r)
        .circle(inner_r)
        .extrude(h)
    )

    # --- "Extrude it along the y-axis" ---
    # Re-orient the solid so its extrusion axis is Y instead of Z.
    # (Rotate 90° about X: +Z -> +Y)
    final_result = ring.rotate((0, 0, 0), (1, 0, 0), -90)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00670279/gpt_generated.stl")