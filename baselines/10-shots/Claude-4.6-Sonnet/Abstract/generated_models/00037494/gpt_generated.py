
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Outer dimensions
    outer_size = 40  # mm
    inner_size = 30  # mm
    length = 100     # mm

    # Create the outer square extrusion in the XZ plane, extruded along Y-axis
    outer = (
        cq.Workplane("XZ")
        .rect(outer_size, outer_size)
        .extrude(length)
    )

    # Create the inner square extrusion (hole) - extrude negatively to cut through
    inner = (
        cq.Workplane("XZ")
        .rect(inner_size, inner_size)
        .extrude(length)
    )

    # Subtract the inner from the outer to create the hollow rectangular pipe
    result = outer.cut(inner)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00037494/gpt_generated.stl")