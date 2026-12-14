
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    diameter = 0.955953
    radius = diameter / 2
    width = 0.295686
    
    base_length = 0.163062
    top_length = base_length  # isosceles trapezium with equal base and top
    trap_height = diameter - 0.698688  # height of the trapezoid cutout
    
    # The trapezoid is cut from the top of the circle
    # The trapezoid is centered at the top of the circle
    # Base of trapezoid sits at y = radius - trap_height (inner edge)
    # Top of trapezoid sits at y = radius (outer edge, at the circle boundary)
    
    # Trapezoid vertices (centered on Y axis, cut from top):
    # Bottom edge (inner, closer to center): y = radius - trap_height, width = base_length
    # Top edge (outer, at circle top): y = radius, width = top_length
    
    y_top = radius
    y_bottom = radius - trap_height
    
    half_top = top_length / 2
    half_base = base_length / 2
    
    # Build the profile using Sketch API
    # Start with a full circle, then subtract the trapezoid
    
    sketch = (
        cq.Sketch()
        .circle(radius)
        .polygon(
            [
                (-half_base, y_bottom),
                ( half_base, y_bottom),
                ( half_top,  y_top),
                (-half_top,  y_top),
            ],
            mode="s"
        )
    )
    
    # Extrude the sketch along Z (width direction)
    result = (
        cq.Workplane("XY")
        .placeSketch(sketch)
        .extrude(width)
    )
    
    # Translate: (0, width/2, -0.272116)
    # The extrusion goes from Z=0 to Z=width, center it by translating
    tx = 0
    ty = width / 2
    tz = -0.272116
    
    result = result.translate((tx, ty, tz))
    
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00681831/gpt_generated.stl")