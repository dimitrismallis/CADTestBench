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
        base = 0.95149
        height = 0.15482
        thickness = 0.11183
    
        # Triangle vertices (isosceles, base on X axis, apex up)
        p1 = (-base/2, 0)
        p2 = (base/2, 0)
        p3 = (0, height)
    
        # Create triangle and extrude
        result = (
            cq.Workplane("XY")
            .polyline([p1, p2, p3])
            .close()
            .extrude(thickness)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00520453/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00520453/gpt_generated.step')
