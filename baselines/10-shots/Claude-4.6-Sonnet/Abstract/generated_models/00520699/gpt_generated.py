
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Thermometer dimensions
    bulb_radius = 6.0      # Radius of the circular bulb at the bottom
    bulb_height = 4.0      # Extrusion thickness of the bulb
    stem_width  = 3.0      # Width of the rectangular stem
    stem_length = 80.0     # Length of the stem (tall rectangle)
    stem_height = 3.0      # Extrusion thickness of the stem (slightly less than bulb)

    # --- Bulb: a small circle extruded slightly ---
    bulb = (
        cq.Workplane("XY")
        .circle(bulb_radius)
        .extrude(bulb_height)
    )

    # --- Stem: a long thin rectangle extruded slightly less than the bulb ---
    # Position the stem so its bottom center aligns with the top of the bulb circle
    # The stem runs upward (along +Y) from the top of the bulb
    stem = (
        cq.Workplane("XY")
        # Draw a rectangle centered at origin: width=stem_width, height=stem_length
        .rect(stem_width, stem_length)
        .extrude(stem_height)
        # Shift up in Y so the bottom of the rect starts at Y = bulb_radius
        .translate((0, bulb_radius + stem_length / 2.0, 0))
    )

    # Combine the two shapes
    result = bulb.union(stem)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00520699/gpt_generated.stl")