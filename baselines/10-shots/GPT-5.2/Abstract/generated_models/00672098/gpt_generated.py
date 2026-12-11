
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Your CAD generation code goes here ---
    # U-shape parameters (mm)
    outer_w = 60.0      # overall width (X)
    outer_h = 50.0      # overall height (Y)
    wall = 10.0         # wall thickness
    depth = 6.0         # extrusion thickness (Z)

    # Build a rectangular "U" by subtracting an inner rectangle that is open at the top
    # Outer rectangle centered at origin
    outer = cq.Workplane("XY").rect(outer_w, outer_h)

    # Inner cutout rectangle: same width reduced by 2*wall, height reduced by wall,
    # shifted upward by wall/2 so it touches the top edge (creating the open top of the U)
    inner_w = outer_w - 2.0 * wall
    inner_h = outer_h - wall
    inner = cq.Workplane("XY").center(0, wall / 2.0).rect(inner_w, inner_h)

    u_profile = outer.cut(inner)

    result = u_profile.extrude(depth)
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00672098/gpt_generated.stl")