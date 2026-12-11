
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    base_size = 50.0          # side length of the main square (mm)
    height = 20.0             # extrusion height (mm)
    cut_ratio = 1.0 / 5.0     # smaller square is ~1/5th the base
    cut_size = base_size * cut_ratio

    # --- Base solid: square extruded along +Z ---
    base = cq.Workplane("XY").rect(base_size, base_size).extrude(height)

    # --- Cut: small square at the top-right corner, corners touching ---
    # Base square spans from -base_size/2 .. +base_size/2 in X and Y.
    # To make top-right corners touch, center the cut square at:
    # (base_size/2 - cut_size/2, base_size/2 - cut_size/2)
    cut_center = (base_size / 2.0 - cut_size / 2.0, base_size / 2.0 - cut_size / 2.0)

    final_result = (
        base
        .faces(">Z").workplane()
        .center(cut_center[0], cut_center[1])
        .rect(cut_size, cut_size)
        .cutBlind(height)  # negative extrude (downward) to remove a chunk
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00520976/gpt_generated.stl")