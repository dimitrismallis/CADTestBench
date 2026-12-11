
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Define an irregular pentagon with the bottom edge being the shortest.
    # Points are defined in 2D (x, y) going counter-clockwise.
    # The bottom edge (from p0 to p1) will be the shortest edge.

    # Pentagon vertices (irregular):
    # Bottom edge (shortest): from (0, 0) to (20, 0)  → length = 20
    # Right side going up and outward
    # Top area with varying heights
    # Left side coming back down

    p0 = (0,   0)    # bottom-left
    p1 = (20,  0)    # bottom-right  → bottom edge length = 20 (shortest)
    p2 = (34, 28)    # right         → right edge length ≈ 31.3
    p3 = (10, 42)    # top           → top-right edge ≈ 25.5
    p4 = (-8, 22)    # left          → top-left edge ≈ 20.9, left edge ≈ 24.1

    # Compute the bounding height of the pentagon (max y - min y)
    all_y = [p0[1], p1[1], p2[1], p3[1], p4[1]]
    pentagon_height = max(all_y) - min(all_y)  # = 42

    # Extrude depth: almost 2× the pentagon height
    extrude_depth = pentagon_height * 1.85  # ≈ 77.7

    # Build the irregular pentagon profile using the Fluent API
    result = (
        cq.Workplane("XY")
        .moveTo(p0[0], p0[1])
        .lineTo(p1[0], p1[1])
        .lineTo(p2[0], p2[1])
        .lineTo(p3[0], p3[1])
        .lineTo(p4[0], p4[1])
        .close()
        .extrude(extrude_depth)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00998398/gpt_generated.stl")