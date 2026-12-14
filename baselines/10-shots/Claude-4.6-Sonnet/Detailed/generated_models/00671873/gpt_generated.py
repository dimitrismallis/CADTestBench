
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    base_length = 0.75
    base_height = 0.284211
    width = 0.658737

    step_length = 0.347368
    step_height = 0.135789

    # Create the 2D side profile using a polyline (L-shaped profile)
    # The profile is drawn in the XZ plane (X = length, Z = height)
    # Base rectangle: from (0,0) to (base_length, base_height)
    # Step rectangle: from (0, base_height) to (step_length, base_height + step_height)
    # Connected profile points (closed polygon):
    # Start at bottom-left (0, 0), go clockwise:
    # (0, 0) -> (base_length, 0) -> (base_length, base_height) -> (step_length, base_height) -> (step_length, base_height + step_height) -> (0, base_height + step_height) -> (0, 0)

    pts = [
        (0, 0),
        (base_length, 0),
        (base_length, base_height),
        (step_length, base_height),
        (step_length, base_height + step_height),
        (0, base_height + step_height),
        (0, 0),
    ]

    # Create the profile on the XZ plane and extrude along Y
    result = (
        cq.Workplane("XZ")
        .polyline(pts)
        .close()
        .extrude(width)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00671873/gpt_generated.stl")