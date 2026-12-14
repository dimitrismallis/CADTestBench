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
        height = 0.75
        diameter = 0.419231
        radius = diameter / 2
    
        # Circle centers
        c1 = (-0.09259, -0.022198)
        c2 = (0.082574, 0.01872)
    
        # Start on XY at Z=0, sketch both circles, extrude up
        result = (
            cq.Workplane("XY")
            .moveTo(*c1).circle(radius)
            .moveTo(*c2).circle(radius)
            .extrude(height)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00671938/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00671938/gpt_generated.step')
