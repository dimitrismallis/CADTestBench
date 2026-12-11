
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (mm)
    pipe_height = 60.0
    inner_d = 20.0          # inner diameter of the hollow pipe
    wall_thickness = 3.0    # pipe wall thickness
    outer_d = inner_d + 2.0 * wall_thickness

    flange_thickness = 1.5  # "very thin" flange thickness
    flange_od = outer_d + 20.0  # flange outer diameter (bigger than pipe OD)

    r_i = inner_d / 2.0
    r_o = outer_d / 2.0
    r_f = flange_od / 2.0

    # Build the pipe as a solid outer cylinder, then cut the inner cylinder (hollow)
    pipe = (
        cq.Workplane("XY")
        .circle(r_o)
        .extrude(pipe_height)
        .faces(">Z").workplane()
        .circle(r_i)
        .cutThruAll()
    )

    # Build a thin flange at the bottom end as a ring (outer circle minus pipe OD)
    flange = (
        cq.Workplane("XY")
        .circle(r_f)     # outer circle of flange
        .circle(r_o)     # inner circle of flange (matches pipe OD)
        .extrude(flange_thickness)
    )

    final_result = pipe.union(flange)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00039012/gpt_generated.stl")