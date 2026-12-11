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
        width = 50.0
        height = 30.0
        triangle_height = 15.0
        corner_cut_size = 8.0
    
        # Create base rectangle with triangle on top
        # First create the main shape (rectangle + triangle)
        half_width = width / 2
    
        # Points for the main shape (rectangle with triangle on top)
        main_points = [
            (-half_width, -height/2),  # Bottom left
            (half_width, -height/2),   # Bottom right
            (half_width, height/2),    # Top right of rectangle
            (0, height/2 + triangle_height),  # Top of triangle
            (-half_width, height/2)    # Top left of rectangle
        ]
    
        s = cq.Sketch().polygon(main_points)
    
        # Now cut out small triangles from bottom corners
        # Bottom left corner cutout
        left_cutout = cq.Sketch().polygon([
            (-half_width, -height/2),
            (-half_width + corner_cut_size, -height/2),
            (-half_width, -height/2 + corner_cut_size)
        ])
        s = s.face(left_cutout, mode="s")
    
        # Bottom right corner cutout
        right_cutout = cq.Sketch().polygon([
            (half_width, -height/2),
            (half_width - corner_cut_size, -height/2),
            (half_width, -height/2 + corner_cut_size)
        ])
        s = s.face(right_cutout, mode="s")
    
        # Extrude the sketch
        result = cq.Workplane("XY").placeSketch(s).extrude(5.0)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/qwen_react_cad_abstract/generation_20260305_110021/generated_models/00997616/gpt_generated.stl')
