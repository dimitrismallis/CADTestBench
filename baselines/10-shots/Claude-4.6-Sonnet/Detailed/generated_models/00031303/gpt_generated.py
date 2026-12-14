
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Tag dimensions
    rect_length = 0.75   # width of rectangle (X direction)
    rect_width = 0.75    # height of rectangle (Y direction)
    semi_circle_diameter = 0.75
    semi_circle_radius = semi_circle_diameter / 2  # 0.375
    extrude_height = 0.16071
    
    # Hole diameter = 1/4 of semi-circle diameter
    hole_diameter = 0.267857  # ~semi_circle_diameter / 4 * ... actually given directly
    hole_radius = hole_diameter / 2
    
    # The tag shape:
    # - Rectangle from y=0 to y=rect_width (0.75), centered in X (-0.375 to 0.375)
    # - Semi-circle at the bottom (y=0), radius=0.375, extending downward (negative Y)
    # The semi-circle center is at (0, 0)
    
    # Build the profile using a wire/path
    # Rectangle top corners: (-0.375, 0.75) and (0.375, 0.75)
    # Rectangle bottom corners: (-0.375, 0) and (0.375, 0)
    # Semi-circle from (-0.375, 0) around bottom to (0.375, 0)
    
    # Create the tag profile as a closed wire
    # Points for the outline:
    # Start at top-left, go clockwise:
    # Top-left: (-0.375, 0.75)
    # Top-right: (0.375, 0.75)
    # Bottom-right: (0.375, 0)
    # Arc through (0, -0.375) to bottom-left: (-0.375, 0)
    # Back to top-left
    
    tag = (
        cq.Workplane("XY")
        .moveTo(-semi_circle_radius, rect_width)
        .lineTo(semi_circle_radius, rect_width)
        .lineTo(semi_circle_radius, 0)
        .threePointArc((0, -semi_circle_radius), (-semi_circle_radius, 0))
        .lineTo(-semi_circle_radius, rect_width)
        .close()
        .extrude(extrude_height)
    )
    
    # The center of the semi-circle is at (0, 0) in XY plane
    # Make circular cutout at center of semi-circle
    tag = (
        tag
        .faces(">Z")
        .workplane()
        .moveTo(0, 0)
        .circle(hole_radius)
        .cutBlind(-extrude_height)
    )
    
    return tag

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00031303/gpt_generated.stl")