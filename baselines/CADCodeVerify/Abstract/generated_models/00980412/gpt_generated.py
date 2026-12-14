import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        base = 80.0
        height = 170.0
        wall = 12.0
        thickness = 22.0  # extrusion thickness
    
        # Outer right triangle points (right angle at (0,0))
        p0 = (0, 0)
        p1 = (base, 0)
        p2 = (0, height)
    
        # Inner triangle offset inwards by wall thickness
        i0 = (p0[0] + wall, p0[1] + wall)
        i1 = (p1[0] - wall, p1[1] + wall)
        i2 = (p2[0] + wall, p2[1] - wall)
    
        # Create a face with a hole (the hollow right-angled triangle)
        result = (
            cq.Workplane("XY")
            .polyline([p0, p1, p2, p0]).close()
            .polyline([i0, i1, i2, i0]).close()
            .extrude(thickness)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00980412/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00980412/gpt_generated.step')
