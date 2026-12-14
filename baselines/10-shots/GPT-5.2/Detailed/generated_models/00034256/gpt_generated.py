
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Units are arbitrary "units" as given in the prompt

    # --- Parameters from prompt ---
    base_len = 0.75          # overall U base length (X)
    u_width = 0.30           # U width (Y)
    close_extra = 0.45       # rectangle wider than U by this amount (in Y)
    base_height = 0.15       # base extrusion height
    total_height = 0.45      # max height for the raised/clamping elements

    # A reasonable wall thickness for the U "walls"
    wall = 0.06
    if wall * 2 >= u_width:
        wall = u_width * 0.25

    # Derived sizes
    inner_len = base_len - 2 * wall
    inner_wid = u_width - 2 * wall
    close_wid = u_width + close_extra  # wider than U by 0.45
    close_len = wall                   # "cap" thickness along X (at the open end)

    # --- Build the filled U-shape region (a U-wall ring) + closure rectangle on the open end ---
    # U walls: outer rectangle minus inner rectangle, with inner shifted +X so the "open" end is at -X.
    # This makes a U opening at the left side (negative X).
    u_walls = (
        cq.Workplane("XY")
        .rect(base_len, u_width)
        .rect(inner_len, inner_wid)
        .extrude(0)  # keep as planar wires/face builder; we'll turn into face below
    )

    # Convert to a face explicitly by doing the subtraction in 2D via solids at zero height:
    # (CadQuery handles this better if we just do it as a 2D face with .extrude later.)
    outer = cq.Workplane("XY").rect(base_len, u_width)
    inner = cq.Workplane("XY").center(wall, 0).rect(inner_len, inner_wid)
    u_face = outer.cut(inner)

    # Close the open side with a rectangle "cap" placed at the open end (-X side),
    # and made wider than the U's width by 0.45 (centered in Y).
    cap = (
        cq.Workplane("XY")
        .center(-base_len / 2 + close_len / 2, 0)
        .rect(close_len, close_wid)
    )

    # Combined 2D sketch
    sketch = u_face.union(cap)

    # --- Extrusions ---
    # 1) Base extrusion: entire sketch to base_height
    base_solid = sketch.extrude(base_height)

    # 2) Additional raised elements up to total_height:
    #    Raise just the U-walls portion (not the cap) to create a "clamping" bracket feel.
    extra_height = max(0.0, total_height - base_height)
    raised = u_face.extrude(total_height).cut(u_face.extrude(base_height))  # only the portion above base

    final_result = base_solid.union(raised)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00034256/gpt_generated.stl")