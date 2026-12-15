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
        # Dimensions
        rect_w = 0.75
        rect_h = 0.664347
    
        trap_h = 0.374227
        trap_base1 = 0.280836   # shorter base (top)
        trap_base2 = 0.562673   # longer base (bottom, attaches to rectangle)
    
        # Rectangle: centered at (0,0)
        rect_sk = cq.Sketch().rect(rect_w, rect_h)
    
        # Trapezoid: right trapezoid, longer base attaches to rectangle's bottom
        # We'll define the four points of the trapezoid explicitly for clarity
        # Place the longer base at y = -rect_h/2, centered horizontally
        # The trapezoid extends downward (negative y)
    
        # Coordinates for the trapezoid (starting from left to right, bottom to top)
        # Bottom left
        x0 = -trap_base2 / 2
        y0 = -rect_h / 2
        # Bottom right
        x1 = trap_base2 / 2
        y1 = -rect_h / 2
        # Top right
        x2 = trap_base1 / 2
        y2 = -rect_h / 2 - trap_h
        # Top left
        x3 = -trap_base1 / 2
        y3 = -rect_h / 2 - trap_h
    
        # Create the trapezoid as a wire
        trap_wire = cq.Sketch().polygon([
            (x0, y0),
            (x1, y1),
            (x2, y2),
            (x3, y3)
        ])
    
        # Combine rectangle and trapezoid
        combined_sk = rect_sk.face(trap_wire, mode="a")
    
        # Extrude to specified depth (same as rectangle height)
        result = cq.Workplane("XY").placeSketch(combined_sk).extrude(rect_h)
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00675498/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00675498/gpt_generated.step')
