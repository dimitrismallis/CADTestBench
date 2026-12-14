
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    base = 0.75
    height = 0.75
    thickness = 0.03

    # Define the right triangle vertices in the ZX plane
    # Right angle at origin, base along X, height along Z
    # Triangle vertices: (0,0), (base,0), (0,height) in the ZX plane
    # In CadQuery's ZX plane: X maps to Z, Y maps to X (of the ZX plane)

    # We'll build the triangle profile in the ZX plane (normal = Y axis)
    # Vertices in ZX plane coordinates:
    #   (x=0, z=0), (x=base, z=0), (x=0, z=height)
    # which correspond to 3D points:
    #   (0, 0, 0), (base, 0, 0), (0, 0, height)

    # Create the triangular prism using the ZX plane
    # The ZX plane has normal along Y, so extrusion goes along Y
    triangle = (
        cq.Workplane("ZX")
        .moveTo(0, 0)
        .lineTo(height, 0)
        .lineTo(0, base)
        .close()
        .extrude(thickness)
    )

    # The extrusion goes from Y=0 to Y=thickness
    # Translate to center along Y-axis: shift by -thickness/2
    triangle = triangle.translate((0, -thickness / 2, 0))

    return triangle

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00675092/gpt_generated.stl")