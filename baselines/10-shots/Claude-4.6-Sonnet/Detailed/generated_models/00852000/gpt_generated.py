
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Main square box
    outer_size = 0.830095
    outer_height = 0.1703531
    
    # Create the outer box
    main_box = (
        cq.Workplane("XY")
        .box(outer_size, outer_size, outer_height, centered=(True, True, False))
    )
    
    # Hollow out the inside by cutting a smaller square pocket from the bottom
    # The pocket has dimensions 0.676879 x 0.676879 and depth 0.105467
    inner_size = 0.676879
    pocket_depth = 0.105467
    
    main_box = (
        main_box
        .faces("<Z").workplane()
        .rect(inner_size, inner_size)
        .cutBlind(pocket_depth)
    )
    
    # Create a small circle centered at the bottom of the square
    # Diameter 0.327945, extruded to height 0.105467
    circle_diameter = 0.327945
    circle_height = 0.105467
    
    center_circle = (
        cq.Workplane("XY")
        .circle(circle_diameter / 2)
        .extrude(circle_height)
    )
    
    main_box = main_box.union(center_circle)
    
    # Create four smaller circles near the corners on top of the square
    # Diameter 0.25606, height 0.094448
    small_circle_diameter = 0.25606
    small_circle_height = 0.094448
    
    # Position the circles near the corners on top of the square
    # The square goes from -outer_size/2 to outer_size/2 in X and Y
    # Place circles near corners with some offset from the edge
    corner_offset = outer_size / 2 - small_circle_diameter / 2 * 1.2
    
    corner_positions = [
        (corner_offset, corner_offset),
        (-corner_offset, corner_offset),
        (corner_offset, -corner_offset),
        (-corner_offset, -corner_offset),
    ]
    
    for (cx, cy) in corner_positions:
        small_circle = (
            cq.Workplane("XY")
            .workplane(offset=outer_height)
            .center(cx, cy)
            .circle(small_circle_diameter / 2)
            .extrude(small_circle_height)
        )
        main_box = main_box.union(small_circle)
    
    return main_box

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00852000/gpt_generated.stl")