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
        rect_length = 0.75
        rect_height = 0.0018
        square1_size = 0.021
        square2_size = 0.0192
        extrusion_depth = 0.84
    
        # Create the side profile as a single continuous wire
        profile = (
            cq.Workplane("XY")
            # Start at bottom left of rectangle
            .moveTo(-rect_length/2, -rect_height/2)
            # Draw rectangle
            .hLine(rect_length)  # to right
            .vLine(rect_height)  # up
            .hLine(-rect_length) # back left
            .vLine(-rect_height) # back down
            # Move to top right of rectangle
            .moveTo(rect_length/2, rect_height/2)
            # Draw first square (aligned with rectangle's right side)
            .vLine(square1_size)  # up
            .hLine(-square1_size) # left
            .vLine(-square1_size) # down
            # Move to center line for second square
            .moveTo(0, rect_height/2 + square1_size)
            # Draw second square (aligned with center line)
            .hLine(square2_size)  # right
            .vLine(square2_size)  # up
            .hLine(-square2_size) # left
            .vLine(-square2_size) # down
            # Close the profile
            .close()
        )
    
        # Extrude the profile
        result = profile.extrude(extrusion_depth)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/deepseek_react_cad_detailed/generation_20260305_140007/generated_models/00997040/gpt_generated.stl')
