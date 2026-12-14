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
        height = 0.75
        diameter = 0.419231
        r = diameter / 2.0
    
        p1 = (-0.09259, -0.022198)
        p2 = (0.082574, 0.01872)
    
        # Sketch: two overlapping circles on XY, then extrude
        result = (
            cq.Workplane("XY")
            .workplane(offset=-height / 2.0)  # so extrusion ends up centered at z=0
            .pushPoints([p1, p2])
            .circle(r)
            .extrude(height, combine=True)
            .translate((0, 0, height / 2.0))  # final placement: centers at z=height/2
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00671938/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_detailed/generation_20260302_140107/generated_models/00671938/gpt_generated.step')
