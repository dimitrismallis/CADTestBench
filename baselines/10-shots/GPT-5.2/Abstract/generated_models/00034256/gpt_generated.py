
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    u_outer_w = 60.0      # outer width of the U
    u_outer_h = 50.0      # outer height of the U
    wall = 10.0           # wall thickness of the U legs and bottom
    close_bar_h = 12.0    # height of the closing rectangle (top bar)
    close_bar_overhang = 10.0  # how much wider the closing bar is than the U (each side total/2)
    thickness = 20.0      # extrusion thickness (Z)

    # Derived
    u_inner_w = u_outer_w - 2.0 * wall
    u_inner_h = u_outer_h - wall  # inner void height (open at top)

    close_bar_w = u_outer_w + close_bar_overhang

    # Build a U-shaped sketch by subtracting an inner rectangle from an outer rectangle,
    # but only subtracting up to the inner height so the top remains open.
    # Then "fill in the empty space of the U-shape" by making it a solid region (outer - inner_cut).
    u_profile = (
        cq.Workplane("XY")
        .rect(u_outer_w, u_outer_h)  # outer boundary
        .rect(u_inner_w, u_inner_h)  # inner void boundary
        .cutBlind(-u_inner_h)        # cut only the lower portion -> leaves a U (open at top)
    )

    # Close the open part of the U with a rectangle wider than the U's width.
    # Place it centered above the U so it bridges the opening.
    close_bar = (
        cq.Workplane("XY")
        .center(0, (u_outer_h / 2.0) + (close_bar_h / 2.0))
        .rect(close_bar_w, close_bar_h)
    )

    # Combine 2D regions and extrude to form the 3D bracket
    final_result = (
        u_profile
        .union(close_bar)
        .extrude(thickness)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00034256/gpt_generated.stl")