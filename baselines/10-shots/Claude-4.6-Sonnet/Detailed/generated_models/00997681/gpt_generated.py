
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    length = 0.058594
    width = 0.75
    height = 0.216797
    fillet_radius = height - 0.1875  # = 0.029297

    # Create the 2D profile with two filleted corners on one of the longer edges
    # The rectangle has length x width in 2D, extruded to height
    # "longer edges" are along the width (0.75) direction
    # We'll fillet two corners on one of the longer edges (the width edges)
    
    # Build the profile as a wire with two filleted corners
    # Rectangle corners (centered at origin in XY):
    # We'll work with a non-centered rectangle for easier corner identification
    # Corners: (0,0), (length,0), (length,width), (0,width)
    # The longer edges are along the width direction (vertical edges of length 'width')
    # Two corners on one longer edge: e.g., (0,0) and (0,width) on the left edge
    
    r = fillet_radius
    L = length
    W = width

    # Build profile using lineTo and tangentArcPoint for filleted corners
    # Fillet two corners on the left edge (x=0): (0,0) and (0,W)
    # Starting from bottom-left corner going clockwise:
    # (0, r) -> arc to (r, 0) [bottom-left fillet]
    # (L, 0) -> (L, W) -> (0, W-r) -> arc to (r, W) [top-left fillet] -> back
    
    result = (
        cq.Workplane("XY")
        .moveTo(0, r)
        .threePointArc((r * (1 - math.cos(math.pi/4)), r * (1 - math.sin(math.pi/4))), (r, 0))
        .lineTo(L, 0)
        .lineTo(L, W)
        .lineTo(r, W)
        .threePointArc((r * (1 - math.cos(math.pi/4)), W - r * (1 - math.sin(math.pi/4))), (0, W - r))
        .close()
        .extrude(height)
    )
    
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00997681/gpt_generated.stl")