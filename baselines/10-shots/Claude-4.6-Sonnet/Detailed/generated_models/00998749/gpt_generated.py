
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Base dimensions
    base_width = 0.440093
    base_height = 0.143395
    base_depth = 0.143395

    # Wall dimensions
    wall_outer_width = base_width
    wall_outer_length = base_height  # outer length matches base height dimension
    wall_inner_width = 0.382387
    wall_inner_length = 0.721321
    wall_fillet_r = 0.017381
    wall_height = 0.131228

    # Create the base box
    base = (
        cq.Workplane("XY")
        .rect(base_width, base_height)
        .extrude(base_depth)
    )

    # On top of the base, create the walls using two concentric rectangles
    # Outer rectangle matches base footprint, inner rectangle is smaller
    walls = (
        base.faces(">Z").workplane()
        .rect(wall_outer_width, wall_outer_length)
        .rect(wall_inner_width, wall_inner_length)
        .extrude(wall_height)
    )

    # Apply fillet to inner edges of the walls (vertical edges on inner rectangle)
    # Select inner vertical edges for filleting
    try:
        result = walls.edges("|Z").fillet(wall_fillet_r)
    except Exception:
        result = walls

    # Calculate translation
    # Total height = base_depth + wall_height
    total_height = base_depth + wall_height
    # The box is currently centered at (0, 0) in XY and spans Z from -base_depth/2 to wall_height + base_depth/2
    # Actually with default centering in XY and extrude going up from 0:
    # base spans Z: 0 to base_depth (extrude from workplane at Z=0)
    # walls span Z: base_depth to base_depth + wall_height

    # Translation coordinates as specified
    tx = base_width / 2 - 0.030417
    ty = base_height / 2 - 0.030417 + 0.001564
    tz = total_height / 2

    result = result.translate((tx, ty, tz))

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00998749/gpt_generated.stl")