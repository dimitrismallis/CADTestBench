
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    height = 0.103604
    length = 0.725228

    # --- Vertex coordinates ---
    v0 = (0, 0)
    v1 = (0.725228, 0)
    v2 = (0.932436, 0.725228 / 4 + 0.0155)
    v3 = (1.05676, 0.725228 / 2)
    v4 = (0.932436, 0.725228 - (0.725228 / 4 + 0.0155))
    v5 = (0.725228, 0.725228)
    v6 = (0, 0.725228)

    # Build the pentagon-like profile using lineTo calls
    profile = (
        cq.Workplane("XY")
        .moveTo(v0[0], v0[1])
        .lineTo(v1[0], v1[1])
        .lineTo(v2[0], v2[1])
        .lineTo(v3[0], v3[1])
        .lineTo(v4[0], v4[1])
        .lineTo(v5[0], v5[1])
        .lineTo(v6[0], v6[1])
        .close()
    )

    # Extrude the profile to the specified height
    extruded = profile.extrude(height)

    # Translate so the shape is centered / properly oriented:
    # Move it so the base sits at z=0 and center it in XY
    cx = (0 + 1.05676) / 2
    cy = 0.725228 / 2

    extruded = extruded.translate((-cx, -cy, 0))

    # Rotate 90 degrees about X axis so the extruded direction aligns with +Z
    # (the profile was in XY, extruded in Z — rotate so the flat face faces forward)
    final_result = extruded.rotate((0, 0, 0), (1, 0, 0), -90)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00039777/gpt_generated.stl")