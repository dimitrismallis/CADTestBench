
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Define the two overlapping circles
    radius1 = 15.0
    radius2 = 12.0
    offset = 10.0       # horizontal offset between circle centers
    extrude_height = 20.0

    # Create a sketch with two overlapping circles
    sketch = (
        cq.Sketch()
        .circle(radius1)                        # first circle centered at origin
        .reset()
        .push([(offset, 0)])                    # move to offset position
        .circle(radius2)                        # second circle offset along X
        .reset()
    )

    # Extrude the sketch to create the 3D solid
    final_result = (
        cq.Workplane("XY")
        .placeSketch(sketch)
        .extrude(extrude_height)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00671938/gpt_generated.stl")