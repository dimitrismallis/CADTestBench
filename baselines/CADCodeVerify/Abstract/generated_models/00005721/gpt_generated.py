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
        # Define three points for an obtuse scalene triangle
        # Let's use points: A(0,0), B(60,0), C(20,30)
        # Angle at C is obtuse (>90°), and all sides are different
        pts = [(0, 0), (60, 0), (20, 30)]
        s = (
            cq.Sketch()
            .segment(pts[0], pts[1])
            .segment(pts[1], pts[2])
            .segment(pts[2], pts[0])
            .assemble()
        )
        result = cq.Workplane("XY").placeSketch(s).extrude(2)
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00005721/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00005721/gpt_generated.step')
