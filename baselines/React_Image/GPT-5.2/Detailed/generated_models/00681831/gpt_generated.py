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
        # Parameters (units as provided)
        diameter = 0.955953
        width = 0.295686
    
        trap_base = 0.163062
        trap_top = trap_base  # specified equal
        offset = 0.698688
        trap_h = diameter - offset  # as requested
    
        r = diameter / 2.0
    
        # Base cylinder (axis along Z)
        part = cq.Workplane("XY").circle(r).extrude(width)
    
        # Cut a "small isosceles trapezium" from the top of the circle.
        # Since top==base, this is a rectangle in 2D sketch terms.
        # Position it so its top edge is tangent to the circle at y=+r.
        notch = (
            cq.Workplane("XY")
            .center(0, r - trap_h / 2.0)
            .rect(trap_base, trap_h)
            .extrude(width)
        )
    
        part = part.cut(notch)
    
        # Translate as specified: (0, width/2, -0.272116)
        part = part.translate((0, width / 2.0, -0.272116))
    
        return part
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00681831/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00681831/gpt_generated.step')
