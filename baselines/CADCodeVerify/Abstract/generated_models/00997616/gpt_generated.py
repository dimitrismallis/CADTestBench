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
        rect_w = 60    # width of rectangle (longer edge, X)
        rect_h = 40    # height of rectangle (Y)
        tri_h = 30     # height of isosceles triangle above rectangle
        cutout = 12    # size of corner cutout triangles
        thickness = 4  # plate thickness
    
        # Rectangle base points
        x0, y0 = -rect_w/2, -rect_h/2
        x1, y1 = rect_w/2, -rect_h/2
        x2, y2 = rect_w/2, rect_h/2
        x3, y3 = -rect_w/2, rect_h/2
    
        # Apex of isosceles triangle (centered above rectangle)
        apex_x = 0
        apex_y = rect_h/2 + tri_h
    
        # Define pentagon with cutout corners as a list of points (in order)
        pts = [
            (x0+cutout, y0),         # bottom left after cutout
            (x1-cutout, y1),         # bottom right after cutout
            (x1, y1+cutout),         # right cutout up
            (x2, y2),                # top right
            (apex_x, apex_y),        # apex
            (x3, y3),                # top left
            (x0, y0+cutout),         # left cutout up
            (x0+cutout, y0)          # back to start to close
        ]
    
        # Sketch the pentagon with cutout corners
        s = cq.Sketch().polygon(pts)
    
        # Extrude the sketch to make the plate
        result = cq.Workplane("XY").placeSketch(s).extrude(thickness)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00997616/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00997616/gpt_generated.step')
