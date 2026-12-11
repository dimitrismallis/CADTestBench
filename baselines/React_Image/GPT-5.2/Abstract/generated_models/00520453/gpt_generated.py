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
        # Parameters (mm)
        base_len = 200.0     # "long" base of the isosceles triangle
        tri_height = 40.0    # height from base to apex
        extrude_h = 20.0     # extrusion height
    
        # Define vertices (centered about origin)
        # Base endpoints at y=0, apex centered at x=0, y=tri_height
        p1 = (-base_len / 2.0, 0.0)
        p2 = ( base_len / 2.0, 0.0)
        p3 = (0.0, tri_height)
    
        result = (
            cq.Workplane("XY")
            .moveTo(*p1)
            .lineTo(*p2)
            .lineTo(*p3)
            .close()
            .extrude(extrude_h)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00520453/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00520453/gpt_generated.step')
