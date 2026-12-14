
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    outer_size = 1.5
    outer_fillet = 0.157235
    height = 0.655147

    inner_size = 1.44759
    inner_fillet = 0.13103

    # --- Outer shell: rounded square extruded ---
    outer_sketch = (
        cq.Sketch()
        .rect(outer_size, outer_size)
        .vertices()
        .fillet(outer_fillet)
    )

    result = (
        cq.Workplane("XY")
        .placeSketch(outer_sketch)
        .extrude(height)
    )

    # --- Inner cavity: rounded square cut from top ---
    inner_sketch = (
        cq.Sketch()
        .rect(inner_size, inner_size)
        .vertices()
        .fillet(inner_fillet)
    )

    result = (
        result
        .faces(">Z")
        .workplane()
        .placeSketch(inner_sketch)
        .cutBlind(height)
    )

    # --- Center the object vertically by translating half the height ---
    result = result.translate((0, 0, -height / 2))

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00997753/gpt_generated.stl")