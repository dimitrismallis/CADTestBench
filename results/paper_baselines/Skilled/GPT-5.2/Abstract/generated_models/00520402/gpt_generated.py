
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    outer_d = 40.0          # outer diameter
    wall = 3.0              # wall thickness
    inner_d = outer_d - 2 * wall

    tube_len = 160.0        # "long" cylinder length (along +Z)
    extra_extrude = 20.0    # additional extrusion after making the tube

    # Semi-circular cut in the middle
    cut_r = outer_d * 0.35  # radius of the semi-circular cut profile
    cut_depth = outer_d * 1.2  # how far the cut goes through (along X)

    # --- Build hollow cylinder (tube) and then extrude it further ---
    tube = (
        cq.Workplane("XY")
        .circle(outer_d / 2)
        .circle(inner_d / 2)
        .extrude(tube_len)                 # hollow cylinder
        .faces(">Z").workplane()
        .circle(outer_d / 2)
        .circle(inner_d / 2)
        .extrude(extra_extrude)            # "then extrude it"
    )

    total_len = tube_len + extra_extrude

    # --- Cut off a semi-circular shape in the middle of the cylinder ---
    # Create a D-shaped (semi-circular) profile on the YZ plane at mid-length,
    # then cut it through the tube along X.
    mid_z = total_len / 2.0

    semi_cut = (
        cq.Workplane("YZ", origin=(0, 0, mid_z))
        .moveTo(0, -cut_r)
        .threePointArc((cut_r, 0), (0, cut_r))  # semicircle to the right of x=0 (here: +Y in YZ plane)
        .lineTo(0, -cut_r)
        .close()
        .extrude(cut_depth, both=True)          # make a cutting solid spanning across the tube
    )

    final_result = tube.cut(semi_cut)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00520402/gpt_generated.stl")