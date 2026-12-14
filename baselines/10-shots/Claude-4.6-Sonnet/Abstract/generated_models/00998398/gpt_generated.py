
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Define an irregular pentagon with the bottom flat edge as the shortest edge.
    # The pentagon vertices are chosen so that:
    #   - The bottom edge (shortest) spans from (-15, 0) to (15, 0) → length 30
    #   - Other edges are noticeably longer and the shape is irregular

    # Vertices of the irregular pentagon (in order, counter-clockwise):
    # Bottom edge (shortest): from A to B
    A = (-15,  0)
    B = ( 15,  0)
    # Right side, going up and outward
    C = ( 35, 28)
    # Top, offset to the left to make it irregular
    D = (  5, 52)
    # Left side, different angle than right
    E = (-28, 35)

    # Approximate height of the pentagon (max Y extent)
    pentagon_height = 52  # from y=0 to y=52

    # Extrude by almost 2x the height of the pentagon
    extrude_depth = pentagon_height * 1.9  # ≈ 98.8 mm

    # Build the pentagon sketch and extrude
    result = (
        cq.Workplane("XY")
        .moveTo(*A)
        .lineTo(*B)
        .lineTo(*C)
        .lineTo(*D)
        .lineTo(*E)
        .close()
        .extrude(extrude_depth)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00998398/gpt_generated.stl")