
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    base = 0.75
    height = 0.75
    thickness = 0.03

    # Define the right triangle vertices in the ZX plane
    # Right angle at origin, base along X, height along Z
    # We'll create the triangle in the XY plane first, then rotate
    
    # Triangle vertices (in 2D for the profile):
    # (0, 0), (base, 0), (0, height) - right triangle with right angle at origin
    triangle_pts = [
        (0, 0),
        (base, 0),
        (0, height),
    ]

    # Create the prism by extruding in the ZX plane
    # We work in the ZX plane (which is the "XZ" plane in CadQuery terms)
    # Use the "XZ" plane so the triangle lies in ZX and extrudes along Y
    result = (
        cq.Workplane("XZ")
        .polyline(triangle_pts)
        .close()
        .extrude(thickness)
    )

    # The extrusion goes along Y from 0 to thickness.
    # To center along Y-axis, translate by -thickness/2
    result = result.translate((0, -thickness / 2, 0))

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00675092/gpt_generated.stl")