
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Main cylinder dimensions
    cylinder_radius = 50  # mm
    cylinder_height = 20  # mm

    # Central hole: 1/8th the diameter of the cylinder
    central_hole_diameter = (cylinder_radius * 2) / 8  # = 12.5 mm

    # Three smaller holes around the center
    small_hole_diameter = central_hole_diameter / 2  # = 6.25 mm

    # Radius at which the three small holes are placed (triangular formation)
    triangle_radius = cylinder_radius * 0.4  # 40% of cylinder radius

    # Create the main cylinder
    result = (
        cq.Workplane("XY")
        .cylinder(cylinder_height, cylinder_radius)
    )

    # Add the central hole (1/8th diameter of cylinder)
    result = (
        result
        .faces(">Z").workplane()
        .hole(central_hole_diameter)
    )

    # Add three smaller holes in a triangular formation around the center
    # Angles: 90°, 210°, 330° for an equilateral triangle
    angles = [90, 210, 330]
    hole_positions = [
        (
            triangle_radius * math.cos(math.radians(a)),
            triangle_radius * math.sin(math.radians(a))
        )
        for a in angles
    ]

    result = (
        result
        .faces(">Z").workplane()
        .pushPoints(hole_positions)
        .hole(small_hole_diameter)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00997300/gpt_generated.stl")