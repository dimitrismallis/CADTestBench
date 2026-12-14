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
        # Cylinder parameters
        cyl_height = 0.325804  # width of cylinder (its height/depth)
        cyl_diameter = 0.651607
        cyl_radius = cyl_diameter / 2.0  # 0.325804
    
        # Rectangular block parameters
        block_width = 0.201998   # narrow dimension (Y direction)
        block_height = 0.065161  # very short (Z direction)
        block_length = 0.839006  # longer than diameter (X direction)
    
        # Create the cylinder lying along Z axis (height = cyl_height)
        # Centered at origin: top face at z = cyl_height/2
        cylinder = cq.Workplane("XY").cylinder(cyl_height, cyl_radius)
    
        # The top of the cylinder is at z = cyl_height / 2 = 0.162902
        cyl_top_z = cyl_height / 2.0
    
        # The rectangular block is centered in X and Y, placed on top of cylinder
        # slightly raised - place bottom of block at cyl_top_z
        # Block center Z = cyl_top_z + block_height/2
        block_center_z = cyl_top_z + block_height / 2.0
    
        # Create the rectangular block centered at (0, 0, block_center_z)
        block = (
            cq.Workplane("XY")
            .box(block_length, block_width, block_height, centered=True)
            .translate((0, 0, block_center_z))
        )
    
        # Union the cylinder and the block
        result = cylinder.union(block)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cad_detailed/generation_20260225_160828/generated_models/00689273/gpt_generated.stl')
