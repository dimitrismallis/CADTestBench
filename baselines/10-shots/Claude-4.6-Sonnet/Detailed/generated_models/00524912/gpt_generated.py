
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Larger rectangle (door panel) dimensions
    large_length = 0.416808
    large_width = 0.033235
    large_height = 0.75

    # Smaller rectangle (hinge) dimensions
    small_length = 0.211685
    small_width = 0.065736
    small_height = 0.411987

    # Padding from base of larger rectangle
    padding = 0.0065309

    # Create the larger rectangle (door) in XY plane, centered at origin
    door = (
        cq.Workplane("XY")
        .box(large_length, large_width, large_height, centered=True)
    )

    # The hinge is rotated 90 degrees around Z-axis (so its length runs along X originally -> now along Y)
    # The hinge should be connected at one edge to the larger rectangle
    # The larger rectangle extends from -large_width/2 to +large_width/2 in Y
    # After rotating 90 degrees, the hinge's width (small_width) runs along Y
    # The hinge should connect at the edge of the larger rectangle in Y direction
    
    # Hinge center Y position: connect at edge of door
    # Door edge in Y: large_width/2
    # Hinge half-width after rotation (small_width along Y): small_width/2
    # So hinge center Y = large_width/2 + small_width/2
    hinge_y = large_width / 2 + small_width / 2

    # Hinge Z position: centered vertically with padding from base
    # Door base is at -large_height/2
    # Hinge base should be at -large_height/2 + padding
    # Hinge center Z = -large_height/2 + padding + small_height/2
    hinge_z = -large_height / 2 + padding + small_height / 2

    # Create the hinge - rotated 90 degrees around Z, so:
    # original length (small_length) was along X -> now along Y
    # original width (small_width) was along Y -> now along -X (or X)
    # We swap length and width for the box since it's rotated 90 degrees
    hinge = (
        cq.Workplane("XY")
        .box(small_width, small_length, small_height, centered=True)
        .translate((0, hinge_y, hinge_z))
    )

    # Combine door and hinge
    result = door.union(hinge)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00524912/gpt_generated.stl")