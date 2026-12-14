
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    # Bulb (circle) parameters
    bulb_radius = 5.0
    bulb_extrude = 3.0

    # Stem (rectangle) parameters
    stem_width = 4.0        # slightly less than bulb diameter
    stem_height = 60.0      # very long
    stem_extrude = 2.0      # slightly less than bulb extrusion

    # --- Bulb: small circle extruded ---
    bulb = (
        cq.Workplane("XY")
        .circle(bulb_radius)
        .extrude(bulb_extrude)
    )

    # --- Stem: long rectangle placed at the top edge of the circle ---
    # The circle is centered at origin, so the top edge is at y = bulb_radius
    # We want the rectangle to sit on top of the circle, extending upward
    stem_origin_y = bulb_radius + stem_height / 2.0

    stem = (
        cq.Workplane("XY")
        .center(0, stem_origin_y)
        .rect(stem_width, stem_height)
        .extrude(stem_extrude)
    )

    # --- Combine bulb and stem ---
    final_result = bulb.union(stem)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00520699/gpt_generated.stl")