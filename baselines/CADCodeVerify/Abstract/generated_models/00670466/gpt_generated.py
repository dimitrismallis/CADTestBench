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
        # Parameters for the triangle
        base = 10.0
        height = 100.0  # Much larger than base, so base angles are close to 90°
        thickness = 5.0
    
        # Vertices of the triangle (isosceles, base on X axis)
        p1 = (-base/2, 0)
        p2 = (base/2, 0)
        p3 = (0, height)
    
        # Create the triangle and extrude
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
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00670466/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00670466/gpt_generated.step')
