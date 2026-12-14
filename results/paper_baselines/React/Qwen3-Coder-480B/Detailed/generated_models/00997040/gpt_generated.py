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
        rect_width = 0.042
        square1_side = 0.021
        square2_side = 0.0192
        extrude_depth = 0.84
    
        # Create a workplane for the side profile
        wp = cq.Workplane("XY")
    
        # Define points for the closed shape
        # Start at (0,0) - bottom left of rectangle
        # (rect_length, 0) - bottom right of rectangle
        # (rect_length, rect_height) - top right of rectangle
        # Now we need to figure out where square1 goes
    
        # Top right of rectangle is at (rect_length, rect_height)
        # Center of rectangle is at (rect_length/2, rect_height/2)
        # Square1 bottom right corner at (rect_length, rect_height)
        # Square1 bottom left corner at (rect_length/2, rect_height)  [aligned with center line]
        # So square1 goes from (rect_length/2, rect_height) to (rect_length, rect_height + square1_side)
    
        # Square2 bottom right corner at (rect_length, rect_height + square1_side)
        # Square2 goes from (rect_length - square2_side, rect_height + square1_side) to (rect_length, rect_height + square1_side + square2_side)
    
        points = [
            (0, 0),  # Start of rectangle
            (rect_length, 0),  # Bottom right of rectangle
            (rect_length, rect_height),  # Top right of rectangle
            (rect_length, rect_height + square1_side),  # Top right of square1
            (rect_length, rect_height + square1_side + square2_side),  # Top right of square2
            (rect_length - square2_side, rect_height + square1_side + square2_side),  # Top left of square2
            (rect_length/2, rect_height + square1_side),  # Top left of square1
            (rect_length/2, rect_height),  # Bottom left of square1
            (0, rect_height),  # Top left of rectangle
        ]
    
        # Create the profile using polyline and close it
        result = wp.polyline(points).close().extrude(extrude_depth)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_detailed/generation_20260305_105847/generated_models/00997040/gpt_generated.stl')
