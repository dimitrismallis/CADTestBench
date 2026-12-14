import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters
    R = 15      # Large circle radius
    r = 7       # Small circle radius
    d = 18      # Center-to-center distance (must be < 2*R for overlap)
    thickness = 6

    # Centers of the two large circles
    c1 = (-d/2, 0)
    c2 = (d/2, 0)

    # Centers for the two smaller overlapping holes (centered at origin, offset along x)
    hole_offset = 3  # Small offset for overlap at center
    h1 = (-hole_offset, 0)
    h2 = (hole_offset, 0)

    # Create the sketch
    s = (
        cq.Sketch()
        # Add two large overlapping circles
        .circle(R).vertices([c2]).circle(R)
        # Subtract two smaller overlapping circles at the center (overlapping each other)
        .vertices([h1]).circle(r, mode="s")
        .vertices([h2]).circle(r, mode="s")
    )

    # Extrude the sketch to make it 3D
    result = cq.Workplane("XY").placeSketch(s).extrude(thickness)
    return result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00996457/gpt_generated.stl')