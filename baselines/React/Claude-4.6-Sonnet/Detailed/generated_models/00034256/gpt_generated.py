import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # U-shaped clamping bracket parameters
        base_length = 0.75      # outer width of U
        u_depth = 0.3           # depth of U (wall height in profile)
        base_height = 0.15      # extrusion height of base
        total_height = 0.45     # total extrusion height (walls)
    
        # The closing rectangle is wider than U's width (0.75) by 0.45
        # So closing plate width = 0.75 + 0.45 = 1.2
        # It extends 0.225 on each side beyond the U
        closing_extra = 0.45
        closing_width = base_length + closing_extra  # 1.2
    
        # Wall thickness - let's use a reasonable value
        wall_thickness = 0.075  # walls of the U
    
        # Inner width of U
        inner_width = base_length - 2 * wall_thickness  # 0.6
        inner_depth = u_depth - wall_thickness           # 0.225 (inner depth)
    
        # Build the U-shaped bracket as separate components:
        # 1. Bottom base plate: full width x full depth x base_height
        # 2. Left wall: wall_thickness x u_depth x (total_height - base_height) on top of base
        # 3. Right wall: same
        # 4. Closing plate at top: closing_width x wall_thickness x (total_height - base_height)
    
        # Actually, let me re-read: "base length of 0.75 and width of 0.3"
        # The U-shape sketch: base=0.75, width=0.3 (this is the depth of the U channel)
        # "Fill in the empty space" = solid U profile
        # "close the open part with rectangle wider by 0.45" = top flange
        # Extrude: base height 0.15, additional elements up to 0.45
    
        # Let me create this as a 2D profile extruded:
        # The bracket cross-section (viewed from front):
        # - Bottom: full 0.75 wide, 0.15 tall (base)
        # - Two side walls going up from base to 0.45 total height
        # - Top closing plate: 1.2 wide (0.75 + 0.45), thin
    
        # Wall thickness for the U sides
        wall_t = 0.075
    
        # Create the base (bottom of U)
        base = (
            cq.Workplane("XY")
            .box(base_length, u_depth, base_height, centered=(True, True, False))
        )
    
        # Create left wall (extends from base_height to total_height)
        wall_height = total_height - base_height  # 0.30
    
        left_wall = (
            cq.Workplane("XY")
            .box(wall_t, u_depth, wall_height, centered=(True, True, False))
            .translate((-(base_length/2 - wall_t/2), 0, base_height))
        )
    
        right_wall = (
            cq.Workplane("XY")
            .box(wall_t, u_depth, wall_height, centered=(True, True, False))
            .translate((base_length/2 - wall_t/2, 0, base_height))
        )
    
        # Create closing plate at the top (wider than U by 0.45)
        closing_plate_height = wall_t  # thin plate
        closing_plate = (
            cq.Workplane("XY")
            .box(closing_width, u_depth, closing_plate_height, centered=(True, True, False))
            .translate((0, 0, total_height - closing_plate_height))
        )
    
        # Combine all parts
        result = (
            base
            .union(left_wall)
            .union(right_wall)
            .union(closing_plate)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00034256/gpt_generated.stl')
