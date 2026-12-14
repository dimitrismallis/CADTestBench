
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    length = 0.75       # X dimension
    width  = 0.50       # Y dimension
    height = 0.375      # Z dimension

    semi_diameter = 0.5357
    semi_radius   = semi_diameter / 2.0

    # --- Base rectangular solid ---
    base = cq.Workplane("XY").rect(length, width).extrude(height)

    # --- Semi-circular cutout on one of the longer (length) sides ---
    # The longer sides are parallel to X, located at y = ±width/2.
    # We'll cut from the +Y face (y = +width/2).
    # The flat edge of the semi-circle sits flush with that face.
    # The semi-circle extends inward (toward -Y).

    # Select the +Y face and create a workplane on it.
    # On that face the local X axis runs along the global X axis,
    # and the local Y axis points inward (into the solid, i.e. global -Y).
    result = (
        base
        .faces("+Y")          # face whose normal points in +Y
        .workplane()          # workplane on that face
        # Draw the semi-circle profile:
        #   - flat edge along local X (flush with the face)
        #   - arc bulges in local +Y (into the solid)
        .moveTo(-semi_radius, 0)
        .lineTo( semi_radius, 0)
        .threePointArc((0, semi_radius), (-semi_radius, 0))
        .close()
        .cutBlind(width)      # cut all the way through the width
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00995759/gpt_generated.stl")