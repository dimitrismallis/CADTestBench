
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (mm)
    base_size = 100.0      # side length of the main square
    height = 30.0          # extrusion height
    cut_ratio = 1.0 / 5.0  # small square is ~1/5 the size of the base
    cut_size = base_size * cut_ratio

    # Build the main extruded square (centered on origin)
    base = cq.Workplane("XY").rect(base_size, base_size).extrude(height)

    # Place the smaller square so its top-right corner touches the base's top-right corner.
    # For a centered base square, top-right corner is at (base_size/2, base_size/2).
    # For the small square, its top-right corner is at (cx + cut_size/2, cy + cut_size/2).
    # Solve: cx = base_size/2 - cut_size/2, cy = base_size/2 - cut_size/2
    cx = base_size / 2.0 - cut_size / 2.0
    cy = base_size / 2.0 - cut_size / 2.0

    # Cut (negative extrude) the small square down from the top face
    result = (
        base
        .faces(">Z").workplane()
        .center(cx, cy)
        .rect(cut_size, cut_size)
        .cutBlind(-height)  # remove material downward through the full height
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00520976/gpt_generated.stl")