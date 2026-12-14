
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    length = 80.0      # X dimension
    width  = 50.0      # Y dimension
    height = 5.0       # Extrusion height (marginal)
    
    hole_diameter = 6.0    # Diameter of the circular hole
    margin        = 10.0   # Distance from edges to hole center

    # --- Base rectangular solid ---
    base = (
        cq.Workplane("XY")
        .rect(length, width)
        .extrude(height)
    )

    # --- Hole in the top-right corner ---
    # The rectangle is centered at origin, so:
    #   top-right corner is at (+length/2, +width/2)
    #   hole center offset inward by 'margin' from each edge
    hole_x =  length / 2 - margin
    hole_y =  width  / 2 - margin

    final_result = (
        base
        .faces(">Z")          # Select the top face
        .workplane()          # Set workplane on top face
        .center(hole_x, hole_y)   # Move to top-right corner region
        .hole(hole_diameter)      # Drill a through-hole
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00672352/gpt_generated.stl")