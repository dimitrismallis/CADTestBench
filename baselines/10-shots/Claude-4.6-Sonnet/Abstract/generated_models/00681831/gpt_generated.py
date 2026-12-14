
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    radius = 20.0          # Circle radius
    extrude_height = 15.0  # Extrusion height

    # Trapezoid cutout parameters (at the top of the circle)
    trap_top_half = 3.0    # Half-width of the top (shorter) edge of trapezoid
    trap_bottom_half = 6.0 # Half-width of the bottom (longer) edge of trapezoid
    trap_top_y = radius    # Top edge sits at the top of the circle
    trap_bottom_y = radius - 8.0  # Bottom edge is inset into the circle

    # Build the profile as a closed wire using a polygon with arc
    # We'll create the shape by:
    # 1. Starting from the full circle
    # 2. Subtracting the trapezoid cutout

    # Create the full circle
    circle = cq.Workplane("XY").circle(radius)

    # Create the isosceles trapezoid cutout
    # The trapezoid has:
    #   - top edge (shorter): from (-trap_top_half, trap_top_y) to (trap_top_half, trap_top_y)
    #   - bottom edge (longer): from (-trap_bottom_half, trap_bottom_y) to (trap_bottom_half, trap_bottom_y)
    trapezoid = (
        cq.Workplane("XY")
        .polyline([
            (-trap_top_half,  trap_top_y),
            ( trap_top_half,  trap_top_y),
            ( trap_bottom_half, trap_bottom_y),
            (-trap_bottom_half, trap_bottom_y),
        ])
        .close()
    )

    # Extrude both shapes
    circle_solid = circle.extrude(extrude_height)
    trap_solid = trapezoid.extrude(extrude_height)

    # Subtract the trapezoid from the cylinder
    result = circle_solid.cut(trap_solid)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00681831/gpt_generated.stl")