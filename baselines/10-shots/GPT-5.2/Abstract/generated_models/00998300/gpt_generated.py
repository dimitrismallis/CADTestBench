
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (mm)
    stem_height = 120.0          # long vertical rectangle height
    stem_width = 20.0            # width (also used as the crossbar thickness)
    thickness = 6.0              # extrusion amount (small)
    
    bar_length = stem_height * 0.25   # ~1/4 of the stem height
    bar_attach_z = stem_height * 0.75 # attach closer to the top
    bar_skew_x = 10.0                # skew/offset to make it "skewed"

    # Build the vertical stem (extruded from XY)
    stem = (
        cq.Workplane("XY")
        .rect(stem_width, stem_height)
        .extrude(thickness)
    )

    # Build the horizontal crossbar as a separate sketch on the top face,
    # positioned near the top of the stem and skewed in X.
    crossbar = (
        stem
        .faces(">Z").workplane()
        .center(bar_skew_x, bar_attach_z - stem_height / 2.0)  # convert to face-local coords
        .rect(bar_length, stem_width)
        .extrude(thickness)
    )

    final_result = crossbar
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00998300/gpt_generated.stl")