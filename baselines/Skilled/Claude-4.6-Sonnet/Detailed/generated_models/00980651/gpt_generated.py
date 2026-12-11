
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    side_length = 1.47802       # Hexagon side length
    hex_height = 0.5            # Hexagon extrusion height
    cyl_diameter = 1.2          # Cylinder diameter
    cyl_height = hex_height / 2  # Cylinder height = half of hexagon height = 0.25

    # The polygon() method in CadQuery takes nSides and diameter (circumradius * 2)
    # For a regular hexagon, the circumradius equals the side length
    hex_diameter = side_length * 2  # diameter of circumscribed circle

    # Create the hexagonal base
    hex_base = (
        cq.Workplane("XY")
        .polygon(6, hex_diameter)
        .extrude(hex_height)
    )

    # Create the cylinder on top of the hexagon
    # The top face is at Z = hex_height
    result = (
        hex_base
        .faces(">Z")
        .workplane()
        .circle(cyl_diameter / 2)
        .extrude(cyl_height)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00980651/gpt_generated.stl")