
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # U-shaped clamping bracket
    # Base length: 0.75, width: 0.3
    # Wall thickness implied by the U-shape
    # The U-shape has:
    #   - outer width: 0.75
    #   - outer depth: 0.3
    #   - The "closing rectangle" is wider than U's width by 0.45 units
    #     so closing rect width = 0.75 + 0.45 = 1.2? 
    #     Or it means the closing piece extends 0.45/2 on each side
    # Base height: 0.15, total height: 0.45

    # Let's define the U-bracket:
    # Outer dimensions: length=0.75, width=0.3
    # Wall thickness: let's use 0.075 (10% of length)
    # Inner cutout: length=0.75 - 2*wall_t, width=0.3 - wall_t (open top)
    
    outer_length = 0.75
    outer_width = 0.3
    wall_t = 0.075  # wall thickness
    base_height = 0.15
    total_height = 0.45
    
    # The closing rectangle is wider than U's width by 0.45
    # closing_width = outer_length + 0.45 = 1.2
    closing_extra = 0.45
    closing_length = outer_length + closing_extra  # 1.2
    closing_width = wall_t  # same thickness as walls
    
    # Create the U-shape base (solid box for the base of U)
    # U-shape: base plate + two side walls
    # Base plate: full outer_length x outer_width x base_height
    # But the U is open on one side (along the length direction)
    
    # Let's build it as:
    # 1. Full base: outer_length x wall_t x base_height (bottom of U)
    # 2. Left wall: wall_t x outer_width x total_height
    # 3. Right wall: wall_t x outer_width x total_height
    # 4. Closing bar: closing_length x wall_t x base_height (across the open top)
    
    # Position everything centered at origin
    # U opens in the +Y direction
    # Bottom of U at y = -outer_width/2 + wall_t/2... 
    
    # Let me use a simpler approach:
    # Place U with bottom at y=0, opening at y=outer_width
    # Centered in X
    
    # Bottom bar of U
    bottom_bar = (
        cq.Workplane("XY")
        .box(outer_length, wall_t, base_height, centered=[True, False, False])
        .translate((0, 0, 0))
    )
    
    # Left wall (at x = -outer_length/2)
    left_wall = (
        cq.Workplane("XY")
        .box(wall_t, outer_width, total_height, centered=[False, False, False])
        .translate((-outer_length/2, 0, 0))
    )
    
    # Right wall (at x = outer_length/2 - wall_t)
    right_wall = (
        cq.Workplane("XY")
        .box(wall_t, outer_width, total_height, centered=[False, False, False])
        .translate((outer_length/2 - wall_t, 0, 0))
    )
    
    # Closing bar across the open end of U (at y = outer_width - wall_t)
    # wider than U by 0.45, so total closing_length = outer_length + 0.45
    closing_bar = (
        cq.Workplane("XY")
        .box(closing_length, wall_t, base_height, centered=[True, False, False])
        .translate((0, outer_width

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00034256/gpt_generated.stl")