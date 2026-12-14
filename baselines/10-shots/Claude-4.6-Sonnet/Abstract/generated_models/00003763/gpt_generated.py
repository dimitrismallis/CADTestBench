
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    # Cylinder 1 (middle)
    r1 = 20.0
    h1 = 60.0

    # Cylinder 2 (smaller diameter, same height, connects to bottom of cyl1)
    r2 = 10.0
    h2 = h1  # same height

    # Cylinder 3 (larger diameter, shorter height, connects to bottom of cyl2)
    r3 = 30.0
    h3 = 20.0

    # Small circular cut-out radius (through all three)
    r_cut = 4.0

    # Layout (stacking downward from z=0):
    # Cylinder 1: z = 0 to h1
    # Cylinder 2: z = -h2 to 0  (connects to base of cyl1)
    # Cylinder 3: z = -h2 - h3 to -h2  (connects to base of cyl2)

    total_height = h1 + h2 + h3  # total span for the cut

    # Build cylinder 1
    cyl1 = (
        cq.Workplane("XY")
        .workplane(offset=0)
        .circle(r1)
        .extrude(h1)
    )

    # Build cylinder 2 (below cyl1)
    cyl2 = (
        cq.Workplane("XY")
        .workplane(offset=-h2)
        .circle(r2)
        .extrude(h2)
    )

    # Build cylinder 3 (below cyl2)
    cyl3 = (
        cq.Workplane("XY")
        .workplane(offset=-(h2 + h3))
        .circle(r3)
        .extrude(h3)
    )

    # Union all three cylinders
    combined = cyl1.union(cyl2).union(cyl3)

    # Create the central cut-out through all three cylinders
    # It spans from z = -(h2 + h3) to z = h1, centered at x=0, y=0
    cut_bottom = -(h2 + h3)
    cut_height = total_height

    cut = (
        cq.Workplane("XY")
        .workplane(offset=cut_bottom)
        .circle(r_cut)
        .extrude(cut_height)
    )

    result = combined.cut(cut)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00003763/gpt_generated.stl")