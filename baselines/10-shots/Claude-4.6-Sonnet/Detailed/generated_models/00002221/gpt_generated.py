
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    length = 0.0625
    width = 0.75
    height = 0.0034

    # First rectangle: lies flat on the XY plane (floor)
    floor_rect = (
        cq.Workplane("XY")
        .box(width, length, height, centered=[True, True, False])
    )

    # Second rectangle: stands vertically (wall), connected along the elongated edge
    # The wall rises from the edge of the floor rectangle
    # Floor rect occupies y from -length/2 to +length/2, z from 0 to height
    # Wall should be perpendicular, standing up from the far edge of the floor
    # Place wall so its bottom edge aligns with the top edge of the floor at y = length/2
    # Wall extends in Z direction (height becomes the thickness in Y, length becomes height in Z)
    
    wall_rect = (
        cq.Workplane("XY")
        .transformed(offset=cq.Vector(0, length / 2 + height / 2, height + width / 2))
        .box(width, height, width, centered=[True, True, True])
    )

    # Actually, let's reconsider the geometry:
    # Floor: width(0.75) x length(0.0625) x height(0.0034), flat on XY
    # Wall: same dimensions but standing vertically, sharing the elongated edge
    # 
    # Floor box: 0.75 (X) x 0.0625 (Y) x 0.0034 (Z), centered in X and Y, base at Z=0
    # Wall box: 0.75 (X) x 0.0034 (Y) x 0.0625 (Z), 
    #   positioned so its bottom edge meets the top-back edge of the floor
    
    # Floor: centered at (0, 0, height/2)
    # Floor back edge (elongated): at y = length/2, z = 0 to height
    # Wall should start at y = length/2, z = height, and go up by 'length' in Z
    # Wall: 0.75(X) x 0.0034(thickness in Y) x 0.0625(height in Z)
    # Wall center: x=0, y = length/2 + height/2, z = height + length/2

    floor_rect = (
        cq.Workplane("XY")
        .box(width, length, height, centered=[True, True, False])
    )

    wall_rect = (
        cq.Workplane("XY")
        .transformed(offset=cq.Vector(0, length / 2 + height / 2, height + length / 2))
        .box(width, height, length, centered=[True, True, True])
    )

    result = floor_rect.union(wall_rect)
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00002221/gpt_generated.stl")