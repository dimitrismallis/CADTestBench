
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    outer_size = 100.0      # Outer square side length (mm)
    inner_size = 90.0       # Inner square side length (mm)
    height = 40.0           # Extrusion height (mm)
    outer_radius = 10.0     # Outer corner fillet radius (mm)
    inner_radius = 8.0      # Inner corner fillet radius (mm)

    # Create the outer rounded square and extrude it
    outer = (
        cq.Workplane("XY")
        .rect(outer_size, outer_size)
        .extrude(height)
    )

    # Fillet the vertical edges of the outer box
    outer = outer.edges("|Z").fillet(outer_radius)

    # On the top face, draw the inner rounded square and cut downward
    result = (
        outer
        .faces(">Z")
        .workplane()
        .rect(inner_size, inner_size)
        .cutBlind(-height)
    )

    # Fillet the inner vertical edges (the walls of the mold cavity)
    # Select inner vertical edges by filtering edges that are inside
    result = result.edges("|Z and not >X and not <X and not >Y and not <Y").fillet(inner_radius)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00997753/gpt_generated.stl")