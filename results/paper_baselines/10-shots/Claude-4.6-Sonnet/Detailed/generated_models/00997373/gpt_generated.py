
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    length = 1.5
    width = 0.016304
    height = 1.22283
    
    # Hole parameters
    hole_diameter = 0.130435
    hole_radius = hole_diameter / 2
    
    # Hole spacing
    hole_spacing = 0.195652
    
    # First hole center from left edge
    first_hole_from_left = 0.433378
    
    # Create the base rectangular box
    # Box is centered at origin by default
    result = cq.Workplane("XY").box(length, width, height)
    
    # The holes are aligned along the height (Z axis) of the rectangle
    # and positioned towards one side (along length/X axis)
    # Holes are centered through the width (Y axis)
    
    # Box is centered at origin, so left edge is at x = -length/2
    # First hole center x position:
    first_hole_x = -length / 2 + first_hole_from_left
    
    # Three hole centers along X axis
    hole_x_positions = [
        first_hole_x,
        first_hole_x + hole_spacing,
        first_hole_x + 2 * hole_spacing
    ]
    
    # Holes go through the width (Y direction)
    # We work on the face perpendicular to Y axis
    # Use the XZ plane to drill holes through Y
    
    for x_pos in hole_x_positions:
        result = (
            result
            .faces(">Y")
            .workplane()
            .center(x_pos, 0)  # x_pos along X, 0 along Z (centered in height)
            .circle(hole_radius)
            .cutThruAll()
        )
    
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00997373/gpt_generated.stl")