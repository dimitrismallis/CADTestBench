
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Crescent moon parameters
    outer_radius = 20.0      # Radius of the outer (larger) circle
    inner_radius = 15.0      # Radius of the inner (cutting) circle
    offset = 10.0            # Horizontal offset of the inner circle to create crescent shape
    extrude_depth = 5.0      # Extrusion depth

    # Create the outer full circle
    outer_circle = cq.Workplane("XY").circle(outer_radius).extrude(extrude_depth)

    # Create the inner circle shifted to one side to cut out the crescent
    inner_circle = (
        cq.Workplane("XY")
        .center(offset, 0)
        .circle(inner_radius)
        .extrude(extrude_depth)
    )

    # Subtract the inner circle from the outer to get the crescent shape
    crescent = outer_circle.cut(inner_circle)

    return crescent

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00673733/gpt_generated.stl")