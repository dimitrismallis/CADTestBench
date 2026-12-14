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
        # Parameters (units as given)
        length = 0.668421   # along X
        width  = 0.334211   # along Y
        height = 0.668421   # along Z
    
        circle_d = 0.2625
        circle_r = circle_d / 2.0
    
        # Build: rectangle centered at origin, then cut a circle whose center is at the
        # rectangle's top-right corner (x=+L/2, y=+W/2), yielding a quadrant cutout.
        result = (
            cq.Workplane("XY")
            .rect(length, width)
            .extrude(height)
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .center(length / 2.0, width / 2.0)
            .circle(circle_r)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00685823/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00685823/gpt_generated.step')
