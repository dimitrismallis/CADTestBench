
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    # Overall footprint
    total_w = 120.0   # X direction
    total_d = 40.0    # Y direction

    # "h" geometry: two vertical legs + a connecting bar
    leg_w = 18.0      # width of each leg in X
    bar_h = 14.0      # thickness of the connecting bar in Y
    bar_y = 0.0       # centerline of the connecting bar in Y (0 = centered)

    # Extrusion height (bench height)
    height = 35.0

    # Derived
    gap_w = total_w - 2.0 * leg_w
    if gap_w <= 0:
        raise ValueError("Invalid parameters: total_w must be > 2*leg_w")

    # Build an 'h' profile on XY:
    # - left leg rectangle
    # - right leg rectangle
    # - middle connecting bar rectangle
    h_profile = (
        cq.Workplane("XY")
        # left leg
        .rect(leg_w, total_d)
        .translate((-total_w/2 + leg_w/2, 0))
        # right leg
        .union(
            cq.Workplane("XY")
            .rect(leg_w, total_d)
            .translate(( total_w/2 - leg_w/2, 0))
        )
        # connecting bar
        .union(
            cq.Workplane("XY")
            .rect(gap_w, bar_h)
            .translate((0, bar_y))
        )
    )

    # Extrude along +Z to form a bench-like solid
    final_result = h_profile.extrude(height)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00037135/gpt_generated.stl")