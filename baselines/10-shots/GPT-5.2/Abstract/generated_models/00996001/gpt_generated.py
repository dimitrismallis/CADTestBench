
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    # Overall "U" dimensions in the sketch (XY plane), then extruded in +Z
    outer_w = 120.0          # overall width of the U (X direction)
    outer_h = 70.0           # overall height of the U (Y direction)

    horiz_thk = 10.0         # thickness of the horizontal section (top bar) in the sketch
    col_w = 2.0 * horiz_thk  # upright columns are twice the width of the horizontal section

    depth = 30.0             # extrusion depth (Z direction)

    hole_d = 8.0             # small circular through-hole diameter

    # --- Build a U-shaped sketch by subtracting an inner rectangle from an outer rectangle ---
    # Inner rectangle dimensions chosen so that:
    # - side walls (columns) thickness = col_w
    # - top bar thickness = horiz_thk
    inner_w = outer_w - 2.0 * col_w
    inner_h = outer_h - horiz_thk

    u_solid = (
        cq.Workplane("XY")
        .rect(outer_w, outer_h)
        .rect(inner_w, inner_h)
        .extrude(depth)
    )

    # --- Hole at the center of the horizontal surface (top bar) ---
    # The top bar occupies Y from (outer_h/2 - horiz_thk) to (outer_h/2).
    # Place the hole at the center of that bar: y = outer_h/2 - horiz_thk/2, x = 0.
    hole_y = outer_h / 2.0 - horiz_thk / 2.0

    result = (
        u_solid
        .faces(">Z").workplane()
        .pushPoints([(0.0, hole_y)])
        .hole(hole_d)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00996001/gpt_generated.stl")