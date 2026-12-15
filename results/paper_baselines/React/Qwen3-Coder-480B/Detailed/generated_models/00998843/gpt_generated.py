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
        base_length = 0.5
        base_width = 0.75
        base_height = 0.15
    
        upper_length = 0.5
        upper_width = 0.35
        upper_height = 0.15
    
        hole_diameter = 0.2
    
        # Create the base rectangle
        base = cq.Workplane("XY").box(base_length, base_width, base_height)
    
        # Create the upper rectangle positioned at one end of the base
        # The base is centered at origin, so it spans from -0.375 to +0.375 in Y
        # To position the upper block at one end (let's say the positive Y end),
        # we need to calculate the Y position for the upper block
        # The upper block should be positioned so that its edge aligns with the edge of the base
    
        # Distance to move the upper block in Y direction:
        # The base extends from -0.375 to +0.375
        # The upper block is 0.35 wide, so to align with +Y end:
        # Upper block center Y = 0.375 - (0.35/2) = 0.375 - 0.175 = 0.2
        upper_y_offset = (base_width/2) - (upper_width/2)
    
        upper_block = (
            cq.Workplane("XY")
            .center(0, upper_y_offset)
            .box(upper_length, upper_width, upper_height)
            .translate((0, 0, base_height/2 + upper_height/2))
        )
    
        # Union the two blocks
        result = base.union(upper_block)
    
        # Create a hole through the center of the upper block
        # Since we know the upper block is at the top and centered appropriately,
        # we can select the top face and drill through
        hole = (
            result.faces(">Z")
            .workplane()
            .circle(hole_diameter/2)
            .cutThruAll()
        )
    
        # Calculate the center of the entire model to align with origin
        bbox = hole.val().BoundingBox()
        center_x = (bbox.xmin + bbox.xmax) / 2
        center_y = (bbox.ymin + bbox.ymax) / 2
        center_z = (bbox.zmin + bbox.zmax) / 2
    
        # Translate to align center with origin
        final_result = hole.translate((-center_x, -center_y, -center_z))
    
        return final_result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00998843/gpt_generated.stl')
