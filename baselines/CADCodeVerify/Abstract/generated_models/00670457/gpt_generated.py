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
        rect_length = 80.0
        rect_width = 20.0
        trapezium_base = rect_width
        trapezium_top = 40.0  # longer top edge
        trapezium_height = 20.0
    
        # Create the rectangle sketch (centered at origin)
        s = cq.Sketch()
        s = s.rect(rect_length, rect_width)
    
        # The rectangle runs from -rect_length/2 to +rect_length/2 in X,
        # and -rect_width/2 to +rect_width/2 in Y.
    
        # Attach the trapezium to the right short edge (at x = +rect_length/2)
        # The base of the trapezium is at x = +rect_length/2, from y = -rect_width/2 to +rect_width/2
        # The top of the trapezium is at x = +rect_length/2 + trapezium_height,
        # from y = -trapezium_top/2 to +trapezium_top/2
    
        # Trapezium points (clockwise from lower base left)
        x0 = rect_length / 2
        y0 = -rect_width / 2
        x1 = rect_length / 2
        y1 = rect_width / 2
        x2 = rect_length / 2 + trapezium_height
        y2 = trapezium_top / 2
        x3 = rect_length / 2 + trapezium_height
        y3 = -trapezium_top / 2
    
        trapezium_pts = [
            (x0, y0),
            (x1, y1),
            (x2, y2),
            (x3, y3)
        ]
    
        s = s.polygon(trapezium_pts)
    
        # Extrude the combined sketch
        result = cq.Workplane("XY").placeSketch(s).extrude(10)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00670457/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00670457/gpt_generated.step')
