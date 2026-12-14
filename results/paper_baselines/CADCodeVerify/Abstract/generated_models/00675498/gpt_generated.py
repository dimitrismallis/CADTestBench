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
        rect_long = 40
        rect_short = 20  # half of rect_long
        trap_height = 20
        trap_base_long = rect_long
        trap_base_short = 15  # shorter base of trapezoid
    
        # Define the points for the combined profile (start at (0,0), CCW)
        # Rectangle: (0,0) -> (rect_long,0) -> (rect_long,rect_short) -> (0,rect_short)
        # Trapezoid: attached to right side of rectangle, with longer base at (rect_long,0)
        # The top of the rectangle is at y=rect_short, so the trapezoid sits above that
        pts = [
            (0, 0),  # bottom left of rectangle
            (rect_long, 0),  # bottom right of rectangle (and trapezoid start)
            (rect_long, rect_short),  # top right of rectangle (bottom left of trapezoid)
            (rect_long + trap_base_short, rect_short + trap_height),  # top right of trapezoid
            (rect_long, rect_short + trap_height),  # top left of trapezoid
            (0, rect_short + trap_height),  # top left of rectangle/trapezoid
        ]
    
        # Create the 2D profile and extrude
        thickness = 10
        result = (
            cq.Workplane("XY")
            .polyline(pts)
            .close()
            .extrude(thickness)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00675498/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00675498/gpt_generated.step')
