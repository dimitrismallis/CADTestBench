
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    # First (bottom) rectangle dimensions
    length1 = 100.0
    width1  = 60.0
    height1 = 20.0

    # Second (top) rectangle dimensions — same length, slightly smaller width
    length2 = 100.0
    width2  = 40.0
    height2 = 20.0

    # --- Bottom tier ---
    bottom = (
        cq.Workplane("XY")
        .rect(length1, width1)
        .extrude(height1)
    )

    # --- Top tier ---
    # Start a new workplane on the top face of the bottom tier,
    # then sketch the smaller rectangle and extrude upward.
    top = (
        bottom
        .faces(">Z")
        .workplane()
        .rect(length2, width2)
        .extrude(height2)
    )

    final_result = top
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00984833/gpt_generated.stl")