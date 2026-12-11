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
        square_size = 100.0   # side length of the square
        thickness = 5.0       # slight extrusion
        tri_leg = 60.0        # length of the triangle legs along the square edges
    
        # Base square plate (centered on origin)
        result = cq.Workplane("XY").rect(square_size, square_size).extrude(thickness)
    
        # Cut a right triangle from the bottom-right corner:
        # For a centered square: bottom-right corner is at (square_size/2, -square_size/2)
        x0 = square_size / 2.0
        y0 = -square_size / 2.0
    
        triangle_pts = [
            (x0, y0),                 # right angle corner at square corner
            (x0 - tri_leg, y0),        # left along bottom edge
            (x0, y0 + tri_leg),        # up along right edge
        ]
    
        result = (
            result
            .faces(">Z").workplane()
            .polyline(triangle_pts).close()
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00673788/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00673788/gpt_generated.step')
