
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    bulb_radius = 6.0
    bulb_height = 4.0          # slightly extrude the circle (bulb)
    stem_width = 4.0
    stem_length = 80.0         # very long rectangle
    stem_height = 3.2          # slightly less than the circle extrusion

    # Bulb: small circle extruded a bit
    bulb = (
        cq.Workplane("XY")
        .circle(bulb_radius)
        .extrude(bulb_height)
    )

    # Stem: long rectangle attached at the top edge of the circle (tangent at y=+bulb_radius)
    # Place rectangle so its bottom edge touches the circle's topmost point.
    stem = (
        cq.Workplane("XY")
        .center(0, bulb_radius + stem_length / 2.0)
        .rect(stem_width, stem_length)
        .extrude(stem_height)
    )

    final_result = bulb.union(stem)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00520699/gpt_generated.stl")