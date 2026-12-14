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
        # Parameters for the U-bracket
        u_outer_width = 40
        u_inner_width = 24
        u_height = 30
        u_thickness = 8
        close_bar_height = 8
        close_bar_extra = 8  # how much wider the closing bar is than the U
        depth = 10
    
        # Calculate coordinates for the U-shape
        half_outer = u_outer_width / 2
        half_inner = u_inner_width / 2
        base_y = -u_height / 2
        top_y = u_height / 2
    
        # Points for the U-shape (counter-clockwise)
        pts = [
            (-half_outer, base_y),  # bottom left outer
            (-half_outer, top_y),   # top left outer
            (half_outer, top_y),    # top right outer
            (half_outer, base_y),   # bottom right outer
            (half_inner, base_y),   # bottom right inner
            (half_inner, top_y - u_thickness),  # top right inner
            (-half_inner, top_y - u_thickness), # top left inner
            (-half_inner, base_y),  # bottom left inner
            (-half_outer, base_y)   # close the loop
        ]
    
        # Closing bar rectangle (centered at top, wider than U)
        close_bar_half_width = (u_outer_width + close_bar_extra) / 2
        close_bar_y0 = top_y - close_bar_height
        close_bar_y1 = top_y
        close_bar_pts = [
            (-close_bar_half_width, close_bar_y0),
            (-close_bar_half_width, close_bar_y1),
            (close_bar_half_width, close_bar_y1),
            (close_bar_half_width, close_bar_y0)
        ]
    
        # Build the sketch
        s = (
            cq.Sketch()
            .polygon(pts)
            .polygon(close_bar_pts)
        )
    
        # Extrude the sketch to make the 3D bracket
        result = cq.Workplane("XY").placeSketch(s).extrude(depth)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00034256/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00034256/gpt_generated.step')
