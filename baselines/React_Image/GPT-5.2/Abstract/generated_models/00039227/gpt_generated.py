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
        cyl_radius = 20
        cyl_height = 30
    
        # Rectangle cutout (empty rectangle) dimensions
        rect_w = 12
        rect_h = 8
    
        result = (
            cq.Workplane("XY")
            .cylinder(cyl_height, cyl_radius)
            .faces(">Z").workplane()
            .rect(rect_w, rect_h)
            .cutThruAll()
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00039227/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00039227/gpt_generated.step')
