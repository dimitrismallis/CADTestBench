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
        # Scalene triangle vertices (in XY). Chosen so angle at A is obtuse:
        # A = (0,0), B = (60,0), C = (-15,20)
        # Vectors AB=(60,0), AC=(-15,20) => dot = -900 < 0 => obtuse at A.
        pts = [(0, 0), (60, 0), (-15, 20)]
    
        tri = (
            cq.Workplane("XY")
            .polyline(pts)
            .close()
            .extrude(5)  # give it thickness so it's a 3D model
        )
    
        return tri
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00005721/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00005721/gpt_generated.step')
