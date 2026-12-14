import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        rect_length = 60.0   # long dimension of rectangle
        rect_width  = 20.0   # short dimension of rectangle (= trapezoid base)
        trap_height = 20.0   # length of trapezoid (how far it extends)
        trap_top    = 8.0    # top width of trapezoid (shorter parallel side)
    
        half_w = rect_width / 2.0       # 10
        half_t = trap_top / 2.0         # 4
    
        # Draw the combined profile as a closed 2D wire in the XY plane
        # Starting at bottom-left of rectangle, going clockwise:
        # Rectangle occupies x: 0 -> rect_length, y: -half_w -> +half_w
        # Trapezoid extends from x=rect_length to x=rect_length+trap_height
        #   base: y from -half_w to +half_w  (at x=rect_length)
        #   top:  y from -half_t to +half_t  (at x=rect_length+trap_height)
    
        result = (
            cq.Workplane("XY")
            .moveTo(0, -half_w)                                      # bottom-left of rect
            .lineTo(rect_length, -half_w)                            # bottom edge of rect
            .lineTo(rect_length + trap_height, -half_t)              # bottom-right of trapezoid
            .lineTo(rect_length + trap_height,  half_t)              # top-right of trapezoid
            .lineTo(rect_length,  half_w)                            # top edge of rect (right)
            .lineTo(0,  half_w)                                      # top edge of rect (left)
            .close()                                                  # back to start
            .extrude(10)                                             # extrude 10mm in Z
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_abstract/generation_20260228_170758/generated_models/00670457/gpt_generated.stl')
