import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Dimensions
        rect_height = 20
        rect_width = 60   # 3 * height
    
        # Cutout heights (centered vertically)
        cutout_h = rect_height / 4   # 5mm tall cutouts
        cutout_y_bot = (rect_height - cutout_h) / 2   # 7.5
        cutout_y_top = cutout_y_bot + cutout_h          # 12.5
    
        # Cutout lengths
        right_cutout_len = 5
        left_cutout_len = 15   # 3 * right_cutout_len
    
        extrude_depth = 5
    
        # Draw the profile as a closed wire using lineTo
        # Starting at bottom-left corner (0, 0), going clockwise
        result = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(rect_width, 0)                          # bottom edge
            .lineTo(rect_width, cutout_y_bot)               # right side, lower portion
            .lineTo(rect_width - right_cutout_len, cutout_y_bot)  # right cutout bottom
            .lineTo(rect_width - right_cutout_len, cutout_y_top)  # right cutout inner wall
            .lineTo(rect_width, cutout_y_top)               # right cutout top
            .lineTo(rect_width, rect_height)                # right side, upper portion
            .lineTo(0, rect_height)                         # top edge
            .lineTo(0, cutout_y_top)                        # left side, upper portion
            .lineTo(left_cutout_len, cutout_y_top)          # left cutout top
            .lineTo(left_cutout_len, cutout_y_bot)          # left cutout inner wall
            .lineTo(0, cutout_y_bot)                        # left cutout bottom
            .close()
            .extrude(extrude_depth)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00999126/gpt_generated.stl')
