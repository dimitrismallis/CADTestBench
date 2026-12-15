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
        rect_w = 20
        rect_l = 60
        rect_h = 8
    
        sqr_right_side = 12
        sqr_right_area = sqr_right_side ** 2
        sqr_left_area = sqr_right_area * 0.25
        sqr_left_side = math.sqrt(sqr_left_area)
    
        sqr_left_h = rect_h
        sqr_right_h = rect_h * 2
    
        # Base rectangle
        base = cq.Workplane("XY").box(rect_l, rect_w, rect_h, centered=True)
    
        # Left square: flush with left edge, centered vertically
        left_x = -rect_l/2 - sqr_left_side/2
        left_y = 0
        left_z = 0
        left_square = (
            cq.Workplane("XY")
            .transformed(offset=(left_x, left_y, 0))
            .box(sqr_left_side, sqr_left_side, sqr_left_h, centered=True)
        )
    
        # Right square: flush with right edge, centered vertically
        right_x = rect_l/2 + sqr_right_side/2
        right_y = 0
        right_z = 0
        right_square = (
            cq.Workplane("XY")
            .transformed(offset=(right_x, right_y, 0))
            .box(sqr_right_side, sqr_right_side, sqr_right_h, centered=True)
        )
    
        # Union all
        result = base.union(left_square).union(right_square)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00009529/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00009529/gpt_generated.step')
