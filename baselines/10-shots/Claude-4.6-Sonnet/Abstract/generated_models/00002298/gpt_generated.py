
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Main rectangle dimensions
    length = 100.0
    width = 60.0
    extrude_depth = 5.0

    # Cut-out dimensions
    cut_length = 40.0
    cut_width = 20.0
    cut_depth = extrude_depth  # full through cut

    # The main rectangle is centered at origin, so it spans:
    # X: -50 to +50, Y: -30 to +30, Z: 0 to 5

    # Cut-out is centered at midpoint of length (X=0)
    # and slightly above midpoint of height (Y slightly above 0)
    cut_offset_y = 8.0  # slightly above the Y midpoint

    # Create the main extruded rectangle
    base = (
        cq.Workplane("XY")
        .rect(length, width)
        .extrude(extrude_depth)
    )

    # Create the cut-out: positioned at X=0 (midpoint of length),
    # slightly above Y midpoint
    result = (
        base
        .faces(">Z").workplane()
        .center(0, cut_offset_y)          # shift to slightly above Y midpoint
        .rect(cut_length, cut_width)
        .cutBlind(-cut_depth)             # cut through the full extrusion
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00002298/gpt_generated.stl")