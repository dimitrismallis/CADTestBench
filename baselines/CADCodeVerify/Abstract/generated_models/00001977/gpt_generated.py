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
        # Define triangle vertices (equilateral, side 20mm, centered at origin)
        h = 20 * math.sqrt(3) / 2  # height of equilateral triangle
        pts = [
            (-10, -h/3),
            (10, -h/3),
            (0, 2*h/3)
        ]
        result = (
            cq.Workplane("XY")
            .polyline(pts)
            .close()
            .extrude(5)
        )
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00001977/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00001977/gpt_generated.step')
