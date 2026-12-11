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
        # Triangle parameters
        base = 0.150756
        height = 1.5
        extrusion_height = 0.188445
    
        # Base endpoints (centered at origin)
        p1 = (-base/2, 0)
        p2 = (base/2, 0)
        apex = (0, height)
    
        # Sketch the triangle and extrude
        result = (
            cq.Workplane("XY")
            .polyline([p1, p2, apex])
            .close()
            .extrude(extrusion_height)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00670466/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00670466/gpt_generated.step')
