
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    length = 1.5
    width  = 0.83721
    height = 0.07849

    # Create a rectangular prism centered on the XY plane at the origin.
    # By default, cq.Workplane("XY").box() centers the box at the origin,
    # meaning the base is at z = -height/2. To place the base at z = 0,
    # we use centered=(True, True, False) so the box extends from z=0 to z=height.
    final_result = (
        cq.Workplane("XY")
        .box(length, width, height, centered=(True, True, False))
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00009863/gpt_generated.stl")