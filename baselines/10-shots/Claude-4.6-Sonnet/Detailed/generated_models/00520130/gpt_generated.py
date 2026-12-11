
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Main rectangle: 1.05 x 0.375 x 0.9
    main = (
        cq.Workplane("XY")
        .rect(1.05, 0.375)
        .extrude(0.9)
    )

    # Left side protrusion
    # The left face of the main rectangle is at x = -1.05/2 = -0.525
    # The smaller rectangle is 0.6 long (in Y) and 0.15 wide (in X)
    # It protrudes outward (in -X direction) from the left face
    left = (
        cq.Workplane("XY")
        .workplane(offset=0)
        .transformed(offset=cq.Vector(-0.525 - 0.15/2, 0, 0.9/2))
        .rect(0.15, 0.6)
        .extrude(0.9)
    )

    # Right side protrusion
    # The right face of the main rectangle is at x = +1.05/2 = +0.525
    # It protrudes outward (in +X direction) from the right face
    right = (
        cq.Workplane("XY")
        .workplane(offset=0)
        .transformed(offset=cq.Vector(0.525 + 0.15/2, 0, 0.9/2))
        .rect(0.15, 0.6)
        .extrude(0.9)
    )

    # Union all parts
    result = main.union(left).union(right)
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00520130/gpt_generated.stl")