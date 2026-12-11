
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Base square (interpreting "length" as X and "width" as Y)
    base_x = 1.1056
    base_y = 1.22951

    # Side rectangles
    rect_len = 1.76342     # along X
    rect_w = 0.368852      # along Y (in the top profile)
    # Note: "height of each rectangle is twice its width" is a 2D statement here;
    # it would imply rect_len == 2*rect_w, which doesn't match given numbers.
    # We follow the explicit provided length/width for the top profile.
    extrude_depth = 0.122951

    # Compute centers for left and right rectangles so they sit on the left/right edges of the base
    left_cx = -base_x / 2 - rect_len / 2
    right_cx = base_x / 2 + rect_len / 2

    # Create a closed sketch by unioning the base square with the two side rectangles, then extrude
    sketch = (
        cq.Workplane("XY")
        .rect(base_x, base_y)
        .rect(rect_len, rect_w, centered=True).translate((left_cx, 0, 0))
        .rect(rect_len, rect_w, centered=True).translate((right_cx, 0, 0))
        .combine()
    )

    final_result = sketch.extrude(extrude_depth)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00997065/gpt_generated.stl")