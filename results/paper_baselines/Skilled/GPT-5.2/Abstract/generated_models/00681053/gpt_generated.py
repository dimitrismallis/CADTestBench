
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    page_w = 80.0          # width of each "page" measured away from the spine
    page_h = 110.0         # height of the book (Y direction)
    thickness = 6.0        # extrusion thickness (Z)
    open_angle = 140.0     # obtuse angle between the two pages (degrees)

    # --- Build a single planar sketch: two rectangles sharing one edge (the spine) ---
    # Left page: rectangle from x in [-page_w, 0], y in [-page_h/2, +page_h/2]
    left = (
        cq.Workplane("XY")
        .rect(page_w, page_h)
        .translate((-page_w / 2.0, 0.0, 0.0))
    )

    # Right page: same rectangle, rotated about the shared edge at x=0 (the spine)
    # Rotation is around Z axis, so the pages open in the XY plane.
    right = (
        cq.Workplane("XY")
        .rect(page_w, page_h)
        .translate((page_w / 2.0, 0.0, 0.0))
        .rotate((0, 0, 0), (0, 0, 1), open_angle)
    )

    # Union the two coplanar faces into one profile (they share exactly one edge)
    profile = left.union(right)

    # --- Extrude into a solid ---
    final_result = profile.extrude(thickness)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00681053/gpt_generated.stl")