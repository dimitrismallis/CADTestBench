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
        length = 0.00875
        width = 0.74801
        height = 0.03125
    
        # Cutout dimensions
        cutout_width = 0.1625
        cutout_height = 0.0125
        cutout_offset_from_left = 0.01875
    
        # Create the main rectangular box
        result = cq.Workplane("XY").box(length, width, height)
    
        # Create the cutout - it should be on the bottom (front) face
        # Position it 0.01875 from the left edge
        # The left edge in the XY plane would be in the -X direction
        # For a box centered at origin, the left edge is at -length/2
        # So the cutout center should be at -length/2 + cutout_offset_from_left + cutout_width/2
    
        cutout_x_pos = -length/2 + cutout_offset_from_left + cutout_width/2
        cutout_y_pos = -width/2 + cutout_height/2  # Bottom edge
        cutout_z_pos = 0  # Centered in Z
    
        # Create a smaller box for the cutout and position it
        cutout = cq.Workplane("XY", origin=(cutout_x_pos, cutout_y_pos, cutout_z_pos)).box(cutout_width, cutout_height, height + 0.001)
    
        # Subtract the cutout from the main body
        result = result.cut(cutout)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00997068/gpt_generated.stl')
