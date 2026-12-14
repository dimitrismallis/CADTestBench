
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Given dimensions
    hex_side = 0.61859
    head_height = 0.214286

    bolt_diam = 0.321427
    bolt_len = 0.75025

    # Regular hexagon from side length:
    # For a regular hexagon, circumradius R == side length s
    # CadQuery polygon() uses the circumradius.
    hex_circumradius = hex_side

    head = (
        cq.Workplane("XY")
        .polygon(6, 2 * hex_circumradius)  # polygon expects "diameter" across circumcircle
        .extrude(head_height)
    )

    bolt = (
        cq.Workplane("XY")
        .circle(bolt_diam / 2.0)
        .extrude(head_height + bolt_len)
    )

    # Union: bolt runs from Z=0 up through the head and extends beyond it
    final_result = head.union(bolt)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00689964/gpt_generated.stl")