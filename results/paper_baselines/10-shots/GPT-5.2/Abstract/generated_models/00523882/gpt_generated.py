
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    # First (main) right trapezoid profile (in XY), extruded along +Z
    h1 = 40.0                 # trapezoid height (Y direction)
    base_bottom_1 = 70.0      # bottom base length (X direction)
    base_top_1 = 40.0         # top base length (X direction)
    extrude1 = 30.0           # substantial extrusion

    # Second trapezoid: slightly larger in profile, but much thinner extrusion
    scale2 = 1.12             # slightly larger
    extrude2 = 6.0            # substantially less extruded

    # --- Build first right trapezoid ---
    # Right trapezoid: left side vertical, top and bottom horizontal, right side slanted
    # Points are defined CCW in XY plane.
    pts1 = [
        (0.0, 0.0),                          # bottom-left
        (base_bottom_1, 0.0),                # bottom-right
        (base_top_1, h1),                    # top-right (slanted side connects here)
        (0.0, h1),                           # top-left
    ]

    trap1 = (
        cq.Workplane("XY")
        .polyline(pts1)
        .close()
        .extrude(extrude1)
    )

    # --- Build second right trapezoid (slightly larger), attach to one side of first ---
    h2 = h1 * scale2
    base_bottom_2 = base_bottom_1 * scale2
    base_top_2 = base_top_1 * scale2

    # Attach to the RIGHT side of the first shape:
    # Place the second trapezoid so its left vertical edge coincides with x = base_bottom_1
    # and align bottoms at y=0. Extrude it less, and center it in Z on the mid-plane of trap1.
    z_center_of_trap1 = extrude1 / 2.0
    z0_for_trap2 = z_center_of_trap1 - extrude2 / 2.0

    pts2 = [
        (base_bottom_1, 0.0),                        # bottom-left (touching trap1 side)
        (base_bottom_1 + base_bottom_2, 0.0),        # bottom-right
        (base_bottom_1 + base_top_2, h2),            # top-right
        (base_bottom_1, h2),                         # top-left
    ]

    trap2 = (
        cq.Workplane("XY")
        .workplane(offset=z0_for_trap2)
        .polyline(pts2)
        .close()
        .extrude(extrude2)
    )

    final_result = trap1.union(trap2)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00523882/gpt_generated.stl")