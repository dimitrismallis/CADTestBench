
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    # Overall "h" footprint
    total_w = 200.0   # X direction
    total_d = 80.0    # Y direction
    height  = 60.0    # Z extrusion (bench height)

    # "h" stroke sizes
    leg_w = 35.0      # width of each vertical leg (X)
    gap_w = 60.0      # gap between legs (X)
    crossbar_d = 30.0 # depth of the crossbar (Y)
    crossbar_y = 0.0  # crossbar centered in Y

    # Derived
    # Ensure total_w matches leg + gap + leg
    total_w = 2 * leg_w + gap_w

    # Build an 'h' shape from three rectangles on the XY plane:
    # left leg, right leg, and a connecting crossbar.
    left_leg = (
        cq.Workplane("XY")
        .center(-(gap_w / 2 + leg_w / 2), 0)
        .rect(leg_w, total_d)
    )

    right_leg = (
        cq.Workplane("XY")
        .center((gap_w / 2 + leg_w / 2), 0)
        .rect(leg_w, total_d)
    )

    crossbar = (
        cq.Workplane("XY")
        .center(0, crossbar_y)
        .rect(total_w, crossbar_d)
    )

    h_profile = left_leg.union(right_leg).union(crossbar)

    # Extrude along Z to form a bench-like solid
    bench = h_profile.extrude(height)

    # Optional: soften edges a bit to look more "bench-like"
    bench = bench.edges("|Z").fillet(3.0)

    final_result = bench
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00037135/gpt_generated.stl")