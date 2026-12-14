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
        base = 1.04094
        height = 0.465517
        extrusion = 0.75
    
        # Define the right triangle in the XY plane
        triangle_pts = [
            (0, 0),
            (base, 0),
            (0, height),
            (0, 0)  # Close the triangle
        ]
    
        result = (
            cq.Workplane("XY")
            .polyline(triangle_pts)
            .close()
            .extrude(extrusion)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00006136/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00006136/gpt_generated.step')
