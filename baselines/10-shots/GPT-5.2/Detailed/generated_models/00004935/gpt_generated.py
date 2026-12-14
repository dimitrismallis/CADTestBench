
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions
    base_d = 1.5
    base_h = 0.114796

    top_d = 1.17857
    top_h = 0.306123

    # Base cylinder (extruded circle)
    base = (
        cq.Workplane("XY")
        .circle(base_d / 2.0)
        .extrude(base_h)
    )

    # Top cylinder, translated up by the base height so it sits on top
    top = (
        cq.Workplane("XY")
        .circle(top_d / 2.0)
        .extrude(top_h)
        .translate((0, 0, base_h))
    )

    final_result = base.union(top)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00004935/gpt_generated.stl")