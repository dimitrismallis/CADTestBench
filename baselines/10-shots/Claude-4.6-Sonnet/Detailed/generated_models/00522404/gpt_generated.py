
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Base: square 0.307377 x 0.307377 extruded 0.012295 along Y-axis
    # Using XZ plane so extrusion goes along Y-axis
    base = (
        cq.Workplane("XZ")
        .rect(0.307377, 0.307377)
        .extrude(0.012295)
    )

    # Main body: smaller rectangle 0.307377 x 0.184426 extruded 0.737705 along Y-axis
    # Start from the top of the base (Y = 0.012295)
    body = (
        cq.Workplane("XZ")
        .workplane(offset=0.012295)
        .rect(0.307377, 0.184426)
        .extrude(0.737705)
    )

    result = base.union(body)
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00522404/gpt_generated.stl")