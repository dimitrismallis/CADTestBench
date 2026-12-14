
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    length = 0.058594   # X dimension
    width  = 0.75       # Y dimension
    height = 0.216797   # Z dimension (extrusion depth)
    
    fillet_radius = height - 0.1875  # = 0.029297
    
    # --- Build the 2D profile ---
    # We draw the rectangle manually so we can fillet only two specific corners.
    # The rectangle is centered at the origin in XY plane.
    # Corners (half-dimensions):
    hx = length / 2   # half-length in X
    hy = width  / 2   # half-width  in Y
    
    # We want to fillet two corners on one of the longer edges (the edge along Y).
    # The longer edges run along Y (since width > length).
    # We'll fillet the two corners on the +X side (right side).
    #
    # Corner order (CCW from bottom-left):
    #   BL = (-hx, -hy)
    #   BR = (+hx, -hy)  <- fillet
    #   TR = (+hx, +hy)  <- fillet
    #   TL = (-hx, +hy)
    
    r = fillet_radius
    
    # Draw the profile with two filleted corners on the +X side
    profile = (
        cq.Workplane("XY")
        .moveTo(-hx, -hy)                          # BL corner (sharp)
        .lineTo(-hx,  hy)                          # left edge up
        .lineTo( hx - r,  hy)                      # top edge to fillet start
        .threePointArc(( hx,  hy - r), ( hx,  hy - r * 2 + r))  # top-right fillet
        # Use radiusArc for cleaner fillet arcs
    )
    
    # Rebuild using a cleaner approach with explicit arc segments
    profile = (
        cq.Workplane("XY")
        .moveTo(-hx, -hy)                    # BL (sharp)
        .lineTo(-hx,  hy)                    # left edge (up)
        .lineTo( hx - r,  hy)               # top edge
        .radiusArc(( hx,  hy - r), r)       # top-right fillet arc
        .lineTo( hx, -hy + r)               # right edge down
        .radiusArc(( hx - r, -hy), r)       # bottom-right fillet arc
        .lineTo(-hx, -hy)                    # bottom edge back to start
        .close()
    )
    
    # --- Extrude to 3D ---
    final_result = profile.extrude(height)
    
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00997681/gpt_generated.stl")