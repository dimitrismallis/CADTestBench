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
        disk_radius = 25.0
        disk_height = 8.0
    
        hole_d = 4.0
        hole_square = 30.0  # center-to-center distance in X and Y between opposite holes
    
        result = (
            cq.Workplane("XY")
            .circle(disk_radius)
            .extrude(disk_height)
            .faces(">Z").workplane()
            .rect(hole_square, hole_square, forConstruction=True)
            .vertices()
            .hole(hole_d)
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00034243/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/reactimage_run_abstract/generation_20260302_140047/generated_models/00034243/gpt_generated.step')
