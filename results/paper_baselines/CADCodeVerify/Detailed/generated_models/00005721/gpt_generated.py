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
        length = 1.5
        width = 0.73113
        depth = 0.00472
    
        # Define triangle vertices (centered at origin)
        # Place obtuse angle at the top (0, +y)
        # We'll use the following points:
        # A: (0, width/2)
        # B: (-length/2, -width/2)
        # C: (length/2 * 0.7, -width/2 * 0.8)  # Not symmetric, ensures scalene
    
        A = (0, width/2)
        B = (-length/2, -width/2)
        C = (length/2 * 0.7, -width/2 * 0.8)
    
        # Create the triangle profile
        result = (
            cq.Workplane("XY")
            .polyline([A, B, C])
            .close()
            .extrude(depth)
            .translate((0, 0, -depth/2))  # Center the extrusion about the XY plane
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00005721/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00005721/gpt_generated.step')
