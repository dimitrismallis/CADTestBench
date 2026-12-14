
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as given)
    rect_len = 0.75      # X direction
    rect_wid = 0.75      # Y direction
    semi_d = 0.75
    semi_r = semi_d / 2.0
    height = 0.16071

    hole_d = 0.267857
    hole_r = hole_d / 2.0

    # Build filled "U-shaped" tag outline: rectangle + semicircle attached at bottom
    # Place rectangle centered at origin; attach semicircle centered at (0, -rect_wid/2)
    tag_outline = (
        cq.Workplane("XY")
        .rect(rect_len, rect_wid)
        .union(
            cq.Workplane("XY")
            .center(0, -rect_wid / 2.0)
            .circle(semi_r)
        )
    )

    # Extrude to thickness
    tag_solid = tag_outline.extrude(height)

    # Circular cutout at center of the semicircle, through the full height
    result = (
        tag_solid
        .faces(">Z").workplane()
        .center(0, -rect_wid / 2.0)
        .hole(hole_d)
    )

    final_result = result
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00031303/gpt_generated.stl")