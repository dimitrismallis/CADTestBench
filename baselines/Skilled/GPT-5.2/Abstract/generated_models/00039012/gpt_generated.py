
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    pipe_len = 60.0

    # Inner "positive" extrusion (this will be the solid core we later hollow out)
    inner_d = 20.0

    # Outer "negative" extrusion (this will be cut away to create the hollow)
    wall_thickness = 2.0
    outer_d = inner_d + 2.0 * wall_thickness

    # Thin flange at one end (outer diameter only slightly larger than pipe OD)
    flange_thickness = 1.0
    flange_overhang = 3.0
    flange_outer_d = outer_d + 2.0 * flange_overhang

    # --- Build ---
    # 1) Positive extrusion: inner circle -> solid cylinder
    solid_core = cq.Workplane("XY").circle(inner_d / 2.0).extrude(pipe_len)

    # 2) Negative extrusion: outer circle -> cut to create hollow pipe (annulus wall)
    #    Cut a larger cylinder out of the solid core, leaving a tube wall.
    tube = solid_core.cut(
        cq.Workplane("XY").circle(outer_d / 2.0).extrude(pipe_len)
    )

    # 3) Add a very thin flange at one end (at Z=0 end on XY plane)
    flange = cq.Workplane("XY").circle(flange_outer_d / 2.0).extrude(flange_thickness)

    # Union flange with tube (flange is solid; tube is already hollow)
    final_result = tube.union(flange)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00039012/gpt_generated.stl")