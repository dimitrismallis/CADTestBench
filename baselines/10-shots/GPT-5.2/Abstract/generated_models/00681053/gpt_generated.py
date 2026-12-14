
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    page_w = 80.0      # width of each "page" measured from the spine outward
    page_h = 110.0     # height of the book (Y direction)
    thickness = 6.0    # extrusion thickness (Z direction)
    open_angle_deg = 140.0  # obtuse angle between the two pages

    # Build two rectangles that share a single edge (the spine) and meet at an obtuse angle.
    # We sketch in the XY plane and extrude in +Z.
    # Left page: rectangle from x in [-page_w, 0], y in [-page_h/2, +page_h/2]
    left = (
        cq.Workplane("XY")
        .rect(page_w, page_h)
        .translate((-page_w / 2.0, 0.0))
    )

    # Right page: same rectangle, rotated about the shared edge (spine) at x=0.
    # Rotation is around Z axis, so the shared edge remains a single line in the sketch.
    right = (
        cq.Workplane("XY")
        .rect(page_w, page_h)
        .translate((page_w / 2.0, 0.0))
        .rotate((0, 0, 0), (0, 0, 1), open_angle_deg)
    )

    sketch = left.union(right)

    # Extrude the combined sketch into a single solid; the pages meet along one edge (the spine).
    final_result = sketch.extrude(thickness)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00681053/gpt_generated.stl")