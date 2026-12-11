
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Create cylinder with height 0.6 and diameter 1.5 (radius 0.75)
    radius = 1.5 / 2
    height = 0.6
    shell_thickness = 0.075

    # Create the cylinder
    result = (
        cq.Workplane("XY")
        .circle(radius)
        .extrude(height)
    )

    # Shell the top face inward by 0.075 units
    # Select the top face for shelling (open face)
    result = result.faces(">Z").shell(-shell_thickness)

    # The cylinder is already built with base on XY plane (Z=0),
    # so the base is centered at the origin by default.
    # CadQuery centers the box/extrude on XY but starts Z from 0,
    # so no translation needed — base is already at Z=0.

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00520675/gpt_generated.stl")