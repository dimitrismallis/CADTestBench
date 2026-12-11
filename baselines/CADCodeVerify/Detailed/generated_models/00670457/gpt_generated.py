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
        rect_length = 0.120604
        rect_width = 0.051687
        trapezium_base = rect_width
        trapezium_top = 0.025  # arbitrary, must be < base for isosceles
        trapezium_height = 0.03  # arbitrary
        extrusion_height = 0.75
    
        # Rectangle lower left at (0,0)
        # Rectangle corners: (0,0), (rect_length,0), (rect_length,rect_width), (0,rect_width)
        # Trapezium base attached to (0,rect_width)-(rect_length,rect_width)
        # Trapezium top centered above rectangle
    
        # Trapezium top Y = rect_width + trapezium_height
        # Trapezium top X range: center on rectangle
        trapezium_top_x0 = (rect_length - trapezium_top) / 2
        trapezium_top_x1 = trapezium_top_x0 + trapezium_top
    
        # Build the combined wire
        pts = [
            (0, 0),  # bottom left of rectangle
            (rect_length, 0),  # bottom right
            (rect_length, rect_width),  # top right of rectangle (and base right of trapezium)
            (trapezium_top_x1, rect_width + trapezium_height),  # top right of trapezium
            (trapezium_top_x0, rect_width + trapezium_height),  # top left of trapezium
            (0, rect_width),  # top left of rectangle (and base left of trapezium)
        ]
    
        # Create the 2D profile
        profile = (
            cq.Workplane("XY")
            .polyline(pts)
            .close()
            .extrude(extrusion_height)
        )
    
        return profile
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00670457/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00670457/gpt_generated.step')
