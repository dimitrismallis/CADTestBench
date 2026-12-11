
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (mm)
    outer_d = 40.0
    inner_d = 30.0
    length = 120.0

    # Semi-circular cut in the middle
    # We'll cut a half-cylinder (semi-circular profile extruded through the tube)
    cut_radius = outer_d * 0.35   # size of the semi-circular notch
    cut_through = outer_d * 2.0   # ensure it fully passes through the part

    # --- Base: long hollow cylinder (tube) extruded along +Z ---
    tube = (
        cq.Workplane("XY")
        .circle(outer_d / 2.0)
        .circle(inner_d / 2.0)
        .extrude(length)
    )

    # --- Cut: semi-circular shape centered at mid-length ---
    # Create a semicircle on the XZ plane (so it cuts across Y), then extrude along Y.
    # Place it at Z = length/2 (middle of the tube).
    semi_cut = (
        cq.Workplane("XZ")
        .workplane(offset=length / 2.0)  # move along +Y? (on XZ plane, offset is along its normal = +Y)
        .center(0, 0)
        .moveTo(-cut_radius, 0)
        .threePointArc((0, cut_radius), (cut_radius, 0))
        .close()
        .extrude(cut_through, both=True)
    )

    final_result = tube.cut(semi_cut)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00520402/gpt_generated.stl")