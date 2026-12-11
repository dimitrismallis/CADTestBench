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
        # Define parameters
        W = 20  # Width of the base rectangle
        rect_height = W / 20  # Height of rectangle (1 unit)
        square1_side = W / 2  # Side of first square (10 units)
        square2_side = square1_side - W / 20  # Side of second square (9 units)
    
        # Calculate key points
        # Rectangle
        rect_bottom_left = (0, 0)
        rect_bottom_right = (W, 0)
        rect_top_right = (W, rect_height)
        rect_top_left = (0, rect_height)
    
        # First square
        sq1_bottom_right = (W, rect_height)
        sq1_bottom_left = (W - square1_side, rect_height)
        sq1_top_left = (W - square1_side, rect_height + square1_side)
        sq1_top_right = (W, rect_height + square1_side)
    
        # Second square
        sq2_bottom_right = (W, rect_height + square1_side)
        sq2_bottom_left = (W - square2_side, rect_height + square1_side)
        sq2_top_left = (W - square2_side, rect_height + square1_side + square2_side)
        sq2_top_right = (W, rect_height + square1_side + square2_side)
    
        # Create the side profile as a closed path
        profile = cq.Workplane("XY")
        profile = profile.moveTo(rect_bottom_left[0], rect_bottom_left[1]) \
            .lineTo(rect_bottom_right[0], rect_bottom_right[1]) \
            .lineTo(sq1_bottom_right[0], sq1_bottom_right[1]) \
            .lineTo(sq1_top_right[0], sq1_top_right[1]) \
            .lineTo(sq2_top_right[0], sq2_top_right[1]) \
            .lineTo(sq2_top_left[0], sq2_top_left[1]) \
            .lineTo(sq2_bottom_left[0], sq2_bottom_left[1]) \
            .lineTo(sq1_top_left[0], sq1_top_left[1]) \
            .lineTo(sq1_bottom_left[0], sq1_bottom_left[1]) \
            .lineTo(rect_top_left[0], rect_top_left[1]) \
            .close()
    
        # Extrude the profile
        extrusion_depth = 20 * W  # 20 times the width
        result = profile.extrude(extrusion_depth)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00997040/gpt_generated.stl')
