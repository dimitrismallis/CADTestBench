
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    length = 1.5
    width = 0.017559
    height = 0.546823
    hole_diameter = 0.301003
    hole_radius = hole_diameter / 2

    # Hole positioning
    # Distance from left edge to first hole center
    dist_from_left = 0.446488
    # Distance from top edge to hole center
    dist_from_top = 0.050167
    # Spacing between holes = diameter + 0.050167
    hole_spacing = hole_diameter + 0.050167

    # The plate is centered at origin in XY plane
    # Left edge is at x = -length/2
    # Top edge (in Z) is at z = height/2

    # First hole center x position (from left edge)
    x1 = -length / 2 + dist_from_left
    x2 = x1 + hole_spacing
    x3 = x2 + hole_spacing

    # Hole center z position from top edge
    z_hole = height / 2 - dist_from_top

    # Hole centers
    hole_positions = [(x1, z_hole), (x2, z_hole), (x3, z_hole)]

    # Create the base plate (box centered at origin)
    result = cq.Workplane("XY").box(length, width, height)

    # Cut holes through the plate (along Y axis, i.e., through the width)
    # We work on the XZ plane (face perpendicular to Y)
    # Use the front face (>Y) as workplane
    result = result.faces(">Y").workplane()

    for (x, z) in hole_positions:
        result = result.center(x, z).circle(hole_radius).cutThruAll()
        result = result.center(-x, -z)  # reset center

    # Rotate 180 degrees around Z-axis
    result = result.rotate((0, 0, 0), (0, 0, 1), 180)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00984033/gpt_generated.stl")