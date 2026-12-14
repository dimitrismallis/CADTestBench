
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    outer_size = 1.5
    outer_fillet = 0.157235
    height = 0.655147
    inner_size = 1.44759
    inner_fillet = 0.13103

    # Create outer shell with rounded corners
    outer = (
        cq.Workplane("XY")
        .rect(outer_size, outer_size)
        .extrude(height)
    )

    # Fillet the vertical edges of the outer box
    outer = outer.edges("|Z").fillet(outer_fillet)

    # Create inner cutout with rounded corners
    inner = (
        cq.Workplane("XY")
        .workplane(offset=0)
        .rect(inner_size, inner_size)
        .extrude(height)
    )
    inner = inner.edges("|Z").fillet(inner_fillet)

    # Subtract inner from outer to create hollow mold
    result = outer.cut(inner)

    # Translate vertically by half the height to center it
    result = result.translate((0, 0, -height / 2))

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00997753/gpt_generated.stl")