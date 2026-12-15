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
        # Define dimensions
        length = 0.47368
        width = 0.31579
        height = 0.75
    
        # Cylinder dimensions
        cyl_diameter = 0.196206
        cyl_radius = cyl_diameter / 2
        cyl_top_below_surface = 0.146132
    
        # Slit dimensions
        slit_width = 0.007895
        slit_depth = 0.196132  # Depth from top surface
    
        # Create the rectangular block
        block = cq.Workplane("XY").box(length, width, height)
    
        # Create cylinder for the hole
        # Position it so its top is 0.146132 units below the top of the block
        # Top of block is at Z = height/2
        # Top of cylinder is at Z = height/2 - 0.146132
        # We need to extrude the cylinder through the entire block
        cylinder = (
            cq.Workplane("XY")
            .center(0, 0)
            .circle(cyl_radius)
            .extrude(height + 0.1)  # Extrude through the entire block
            .translate((0, 0, -0.146132))  # Move down so top is 0.146132 below surface
        )
    
        # Cut the cylinder through the block
        block_with_hole = block.cut(cylinder)
    
        # Create the slit
        # The slit extends from the top of the circular hole to the shorter edge of the rectangle
        # Top of hole is at Z = height/2 - 0.146132
        # But the slit extends from the top surface (Z = height/2) down to depth 0.196132
        # So the slit is positioned at the edge of the hole at the top surface
    
        # Position slit at the edge of the hole in the Y direction (toward shorter edge)
        # The shorter edge is along the width direction
        slit_x_pos = 0
        slit_y_pos = cyl_radius  # At the edge of the hole
    
        # Slit extends from top surface downward for 0.196132 units
        # Center of slit in Z is at height/2 - slit_depth/2
        slit_z_center = height/2 - slit_depth/2
    
        slit = (
            cq.Workplane("XZ")
            .center(slit_x_pos, slit_z_center)
            .rect(slit_width, slit_depth)
            .extrude(width/2 + 0.01, both=True)  # Extrude in Y direction
        )
    
        # Cut the slit through the block
        final_result = block_with_hole.cut(slit)
    
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00034100/gpt_generated.stl')
