
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions for the two-step pedestal
    # Base (bottom step)
    base_width = 100
    base_height = 20  # height of the first step

    # Top step (second level)
    top_width = 60
    top_height = 20  # height of the second step

    # Depth (extrusion depth)
    depth = 80

    # Build the 2D side profile using a polyline
    # The profile is drawn in the XZ plane (X = width, Z = height)
    # Origin is at the bottom-left corner of the base

    half_base = base_width / 2
    half_top = top_width / 2

    # Define the profile points (closed polygon) in XY for the workplane
    # We'll draw in the XY plane and extrude along Z
    profile_pts = [
        (-half_base, 0),                  # bottom-left of base
        ( half_base, 0),                  # bottom-right of base
        ( half_base, base_height),        # top-right of base step
        ( half_top,  base_height),        # step-in on the right
        ( half_top,  base_height + top_height),  # top-right of second step
        (-half_top,  base_height + top_height),  # top-left of second step
        (-half_top,  base_height),        # step-in on the left
        (-half_base, base_height),        # top-left of base step
    ]

    result = (
        cq.Workplane("XY")
        .polyline(profile_pts)
        .close()
        .extrude(depth)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00671873/gpt_generated.stl")