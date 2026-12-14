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
        base = 1.49593
        top = 0.910569
        height = 0.382114
        width = 0.589754
        x_shift = 0.026423
    
        # Calculate the coordinates of the trapezoid (centered at origin in YZ)
        y0 = -height / 2
        y1 = height / 2
        z0 = -base / 2
        z1 = base / 2
        z2 = -top / 2
        z3 = top / 2
    
        # Trapezoid points (in YZ plane)
        poly_pts = [
            (z0, y0),  # bottom left
            (z1, y0),  # bottom right
            (z3, y1),  # top right
            (z2, y1),  # top left
        ]
    
        # Create the trapezoidal face on the YZ plane, extrude along X, then shift along X
        result = (
            cq.Workplane("YZ")
            .polyline(poly_pts)
            .close()
            .extrude(width)
            .translate((x_shift, 0, 0))
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00675952/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00675952/gpt_generated.step')
