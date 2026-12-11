
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    height = 0.00656
    outer_diameter = 1.5
    outer_radius = outer_diameter / 2.0

    # Inner diameter: subtract 0.203459 twice from outer diameter
    inner_diameter = outer_diameter - 2 * 0.203459
    inner_radius = inner_diameter / 2.0

    # The ring is extruded along the X-axis.
    # We create the annular profile on the YZ plane, then extrude along X.
    # The center of the ring should align with the midpoint of its height (height/2).

    # Create the ring profile on the YZ plane (which extrudes along X)
    # The profile is an annulus (outer circle minus inner circle)
    ring = (
        cq.Workplane("YZ")
        .circle(outer_radius)       # outer circle
        .circle(inner_radius)       # inner circle (creates hole)
        .extrude(height)            # extrude along X-axis
    )

    # After extrusion along X, the solid spans from x=0 to x=height.
    # We need to translate it so the center aligns with x = height/2.
    # Currently it's centered at x = height/2 already if we check...
    # Actually, extrude from YZ plane goes in +X from x=0 to x=height.
    # Midpoint is at x = height/2, so translate by -height/2 to center at x=0,
    # or keep as is since the midpoint is already at height/2.
    # The prompt says "center of the ring aligns with the midpoint of its height"
    # meaning the ring center (in X) should be at height/2 from origin.
    # The extrusion already places it from 0 to height, so center is at height/2.
    # To explicitly center it at x=0 (midpoint centered at origin):
    ring = ring.translate((-height / 2.0, 0, 0))

    final_result = ring
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00680715/gpt_generated.stl")