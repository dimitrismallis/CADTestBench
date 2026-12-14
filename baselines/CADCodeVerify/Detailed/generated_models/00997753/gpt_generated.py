import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    outer_len = 1.5
    outer_rad = 0.157235
    height = 0.655147
    inner_len = 1.44759
    inner_rad = 0.13103

    # Outer square with rounded corners
    outer_sketch = (
        cq.Sketch()
        .rect(outer_len, outer_len)
        .vertices().fillet(outer_rad)
    )

    # Extrude outer profile
    mold = (
        cq.Workplane("XY")
        .placeSketch(outer_sketch)
        .extrude(height)
    )

    # Inner square with rounded corners (for the cavity)
    inner_sketch = (
        cq.Sketch()
        .rect(inner_len, inner_len)
        .vertices().fillet(inner_rad)
    )

    # Cut the inner cavity from the top face, through the entire height
    mold = (
        mold
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .placeSketch(inner_sketch)
        .extrude(-height, combine="cut")
    )

    # Center the object vertically
    mold = mold.translate((0, 0, height / 2))

    return mold

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00997753/gpt_generated.stl')