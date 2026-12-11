
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    outer_d = 60.0          # bucket outer diameter
    height = 70.0           # bucket height
    wall = 4.0              # wall thickness (controls inner diameter)
    bottom_thk = 6.0        # remaining bottom thickness (hole does NOT go through)

    rod_d = 6.0             # handle/rod diameter
    rod_clear = 6.0         # how much longer than bucket diameter the rod is
    rod_z = height - 12.0   # rod height position (towards top)

    outer_r = outer_d / 2.0
    inner_r = outer_r - wall
    rod_len = outer_d + rod_clear

    # --- 1) Outer cylinder ---
    bucket = (
        cq.Workplane("XY")
        .circle(outer_r)
        .extrude(height)
    )

    # --- 2) Inner pocket (negative extrude) to make it hollow, but not through ---
    # Cut depth is less than height so a bottom remains.
    cut_depth = height - bottom_thk
    bucket = (
        bucket
        .faces(">Z").workplane()
        .circle(inner_r)
        .cutBlind(-cut_depth)
    )

    # --- 3) Horizontal cylindrical rod passing through both sides near the top ---
    rod = (
        cq.Workplane("YZ")                 # sketch circle in YZ, extrude along X
        .circle(rod_d / 2.0)
        .extrude(rod_len)
        .translate((0, 0, rod_z))          # move up near the top
    )

    final_result = bucket.union(rod)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00997428/gpt_generated.stl")