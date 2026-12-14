
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Define dimensions for each step
    # Step 1 (base): widest and shortest
    base_width = 90
    base_height = 10

    # Step 2 (middle): medium width and height
    mid_width = 60
    mid_height = 10

    # Step 3 (top): narrowest and tallest
    top_width = 30
    top_height = 10

    # Build the side profile as a closed 2D polygon
    # The profile is symmetric about the Y-axis (centered at X=0)
    # We trace the outline starting from bottom-left, going clockwise

    half_base = base_width / 2
    half_mid = mid_width / 2
    half_top = top_width / 2

    # Define the points of the staircase profile (2D, in XY plane)
    # Starting at bottom-left corner, going counter-clockwise
    points = [
        (-half_base, 0),                            # bottom-left of base
        ( half_base, 0),                            # bottom-right of base
        ( half_base, base_height),                  # top-right of base step
        ( half_mid,  base_height),                  # step in to mid level
        ( half_mid,  base_height + mid_height),     # top-right of mid step
        ( half_top,  base_height + mid_height),     # step in to top level
        ( half_top,  base_height + mid_height + top_height),  # top-right of top
        (-half_top,  base_height + mid_height + top_height),  # top-left of top
        (-half_top,  base_height + mid_height),     # step out from top level
        (-half_mid,  base_height + mid_height),     # top-left of mid step
        (-half_mid,  base_height),                  # step out from mid level
        (-half_base, base_height),                  # top-left of base step
    ]

    # Create the 2D profile using a polyline and close it
    profile = (
        cq.Workplane("XY")
        .polyline(points)
        .close()
    )

    # Extrude the profile to create the 3D pedestal
    depth = 60  # depth of the pedestal (extrusion length)
    result = profile.extrude(depth)

    # Center the result vertically so it sits nicely
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00682075/gpt_generated.stl")