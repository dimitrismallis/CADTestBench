
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # First cylinder: base diameter 0.38527, height 0.256849
    r1 = 0.38527 / 2
    h1 = 0.256849

    # Second cylinder: diameter 0.256849, height 0.493151
    r2 = 0.256849 / 2
    h2 = 0.493151

    # Create the first (larger diameter, shorter) cylinder
    cyl1 = (
        cq.Workplane("XY")
        .circle(r1)
        .extrude(h1)
    )

    # Create the second cylinder connected to the center of the first cylinder's base
    # The base of cyl1 is at Z=0, so the second cylinder extends downward (negative Z)
    cyl2 = (
        cq.Workplane("XY")
        .workplane(offset=-h2)
        .circle(r2)
        .extrude(h2)
    )

    # Union both cylinders
    result = cyl1.union(cyl2)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00005161/gpt_generated.stl")