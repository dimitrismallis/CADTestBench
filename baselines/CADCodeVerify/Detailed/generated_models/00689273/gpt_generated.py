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
        # Parameters
        cyl_diam = 0.651607
        cyl_width = 0.325804
    
        block_width = 0.201998   # along X
        block_height = 0.065161  # along Z
        block_length = 0.839006  # along Y
    
        # Cylinder (centered at origin)
        base = cq.Workplane("XY").cylinder(cyl_width, cyl_diam / 2, centered=(True, True, True))
    
        # Calculate block position:
        # - Centered on X
        # - Y: block should start at the outer surface of the cylinder (cyl_diam/2), and extend outwards
        # - Z: block should be slightly above the top of the cylinder (top at +cyl_width/2), so raise by a small margin
    
        # Margin above cylinder top
        z_margin = 0.01  # small margin to visually separate block from cylinder
    
        # The block's bottom face will be at (cyl_width/2 + z_margin)
        block_z = (cyl_width / 2) + (block_height / 2) + z_margin
    
        # The block's Y position: block should start at the cylinder's outer surface and extend outwards
        # So, block center Y = (cyl_diam/2) + (block_length/2)
        block_y = (cyl_diam / 2) + (block_length / 2)
    
        # Create the block
        block = (
            cq.Workplane("XY")
            .box(block_width, block_length, block_height, centered=(True, True, True))
            .translate((0, block_y, block_z))
        )
    
        # Combine
        result = base.union(block)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00689273/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00689273/gpt_generated.step')
